"""RSchema paper metric (T56): a reimplementation of Wang et al. 2025 (arXiv:2503.23886, 5.3).

Per item, against the gold schema:
  table F1    tables matched one to one by name; P = matched / predicted, R = matched / gold
  table acc   1 when table F1 is 1
  attr F1     mean over gold tables of the attribute F1 inside the matched table (0 when the
              gold table has no match)
  attr acc    1 when attr F1 is 1
  PK acc      1 when the set of primary keys, mapped to gold names, equals the gold set
  FK acc      1 when the set of foreign keys, mapped to gold names, equals the gold set
  DT acc      share of matched attributes whose data type equals the gold type
  pk_tab, fk_tab (T60, not in METRICS): the per-table reading of PK and FK accuracy, the
              share of gold tables that have a match and the same primary key / the same set
              of foreign keys
  pk_any      (T60) the share of gold tables whose primary key is a key of the matched table,
              PRIMARY KEY or UNIQUE (which of the keys is primary does not change the data)
Two names match when any of three tests passes: a WordNet synonym, embedding cosine >= 0.6
(all-MiniLM-L6-v2), or longest common substring >= 0.75 of the longer name. Matching is
greedy one to one: exact names first, then by cosine. Choices that the paper does not state:
the LCS length is divided by the longer name; DT counts matched attributes only; an item
with no schema scores 0 on every metric.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass

from t2s.model import Schema, Table

SIM, LCS = 0.6, 0.75
METRICS = ("table_f1", "table_acc", "attr_f1", "attr_acc", "pk_acc", "fk_acc", "dt_acc")


@dataclass(frozen=True)
class Names:
    """The name tests: WordNet synonyms of a name, and the cosine of two names."""

    synonyms: Callable[[str], set[str]]
    cosine: Callable[[str, str], float]


def plain(name: str) -> str:
    """Return a name in lower case, with words joined by "_" (camel case split)."""
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    return "_".join(w for w in re.split(r"[^a-z0-9]+", spaced.lower()) if w)


def lcs(a: str, b: str) -> int:
    """Return the length of the longest common substring of a and b."""
    best, row = 0, [0] * (len(b) + 1)
    for ca in a:
        new = [0] * (len(b) + 1)
        for j, cb in enumerate(b, 1):
            if ca == cb:
                new[j] = row[j - 1] + 1
                best = max(best, new[j])
        row = new
    return best


def matches(pred: str, gold: str, n: Names) -> tuple[bool, float]:
    """Return (match, rank) for two names; rank orders the greedy choice."""
    a, b = plain(pred), plain(gold)
    cos = n.cosine(a.replace("_", " "), b.replace("_", " "))
    sa, sb = a.replace("_", ""), b.replace("_", "")
    ok = a == b or b in n.synonyms(a) or cos >= SIM or lcs(sa, sb) >= LCS * max(len(sa), len(sb), 1)
    return ok, (a == b) + cos


def pair(pred: list[str], gold: list[str], n: Names) -> dict[str, str]:
    """Return a one-to-one map gold name -> predicted name, greedy by rank."""
    cands = []
    for p in pred:
        for g in gold:
            ok, rank = matches(p, g, n)
            if ok:
                cands.append((rank, p, g))
    out: dict[str, str] = {}
    for _, p, g in sorted(cands, key=lambda c: -c[0]):
        if g not in out and p not in out.values():
            out[g] = p
    return out


def _f1(hit: int, n_pred: int, n_gold: int) -> float:
    return 2 * hit / (n_pred + n_gold) if n_pred + n_gold else 1.0


def _keys(s: Schema, tname: dict[str, str], cols: dict[str, dict[str, str]],
          unique: bool = False) -> set[object]:  # fmt: skip
    """Return primary keys (with unique: all keys) as (table, attrs), mapped by tname and cols."""
    out: set[object] = set()
    for t in s.tables:
        for k in t.keys:
            if k.primary or unique:
                c = cols.get(t.name, {})
                out.add((tname.get(t.name, t.name), frozenset(c.get(a, a) for a in k.attrs)))
    return out


def _fks(s: Schema, tname: dict[str, str], cols: dict[str, dict[str, str]]) -> set[object]:
    """Return foreign keys as (from, column pairs, to), mapped through tname and cols."""
    out: set[object] = set()
    for t in s.tables:
        for i in t.inclusions:
            fc, tc = cols.get(t.name, {}), cols.get(i.to_table, {})
            ps = frozenset((fc.get(a, a), tc.get(b, b))
                           for a, b in zip(i.from_attrs, i.to_attrs, strict=False))  # fmt: skip
            out.add((tname.get(t.name, t.name), ps, tname.get(i.to_table, i.to_table)))
    return out


def _tab(pred: set[object], gold: set[object], tables: list[str]) -> float:
    """Return the share of the gold tables whose entries in pred and gold are equal."""
    same = [{x for x in pred if x[0] == t} == {x for x in gold if x[0] == t}  # type: ignore[index]
            for t in tables]  # fmt: skip
    return sum(same) / len(tables) if tables else 1.0


def _attrs(gt: Table, pt: Table, n: Names) -> tuple[dict[str, str], float, int, int]:
    """Return (pred -> gold column map, attribute F1, matched, same type) for one table pair."""
    m = pair([a.name for a in pt.attributes], [a.name for a in gt.attributes], n)
    gtype = {a.name: a.dtype for a in gt.attributes}
    ptype = {a.name: a.dtype for a in pt.attributes}
    same = sum(gtype[g] == ptype[p] for g, p in m.items())
    return {p: g for g, p in m.items()}, _f1(len(m), len(pt.attributes), len(gt.attributes)), \
        len(m), same  # fmt: skip


def rschema_scores(pred: Schema | None, gold: Schema, n: Names) -> dict[str, float]:
    """Return the seven paper metrics of one item, each in [0, 1].

    Args:
        pred: The generated schema. None (no schema) scores 0 on every metric.
        gold: The gold schema.
        n: The name tests.

    Returns:
        A map from each name in METRICS to its score.
    """
    if pred is None or not pred.tables:
        return dict.fromkeys((*METRICS, "pk_tab", "fk_tab", "pk_any"), 0.0)
    pt = {t.name: t for t in pred.tables}
    tm = pair(list(pt), [t.name for t in gold.tables], n)
    tf1 = _f1(len(tm), len(pred.tables), len(gold.tables))
    cols: dict[str, dict[str, str]] = {}
    f1s, hit, same = [], 0, 0
    for gt in gold.tables:
        if gt.name not in tm:
            f1s.append(0.0)
            continue
        cols[tm[gt.name]], f, h, s = _attrs(gt, pt[tm[gt.name]], n)
        f1s, hit, same = [*f1s, f], hit + h, same + s
    af1 = sum(f1s) / len(f1s) if f1s else 1.0
    back = {p: g for g, p in tm.items()}
    ident = {t.name: {a.name: a.name for a in t.attributes} for t in gold.tables}
    pk, gpk = _keys(pred, back, cols), _keys(gold, {}, ident)
    fk, gfk = _fks(pred, back, cols), _fks(gold, {}, ident)
    n_gold = len(gold.tables) or 1
    return {
        "pk_tab": _tab(pk, gpk, list(tm)) * len(tm) / n_gold,
        "fk_tab": _tab(fk, gfk, list(tm)) * len(tm) / n_gold,
        "pk_any": len(gpk & _keys(pred, back, cols, unique=True)) / n_gold,
        "table_f1": tf1, "table_acc": float(tf1 == 1.0), "attr_f1": af1,
        "attr_acc": float(af1 == 1.0),
        "pk_acc": float(pk == gpk), "fk_acc": float(fk == gfk),
        "dt_acc": same / hit if hit else 0.0,
    }  # fmt: skip
