"""Attribute alignment between a generated schema and the gold schema (brief section 4.4).

Adapted from the Text2Schema matcher (Wang et al., 2025, evaluate.py). Tables match first,
then attributes inside matched table pairs. Each level runs three stages on the names that
are still unmatched: (1) equal normalized names, (2) longest common substring over the
shorter name at or above a threshold, (3) cosine similarity of bge-m3 embeddings at or
above a threshold. Each stage assigns pairs one to one, best score first. The original
WordNet and MiniLM stages are replaced by stage 3 (decision Q6, 2026-11-03).
"""

import math
import re
from collections.abc import Callable
from difflib import SequenceMatcher
from functools import partial

from t2s import log
from t2s.model import (
    FD,
    Alignment,
    Attribute,
    Constraint,
    Contract,
    Inclusion,
    Key,
    NotNull,
    Schema,
    Table,
    constraint_refs,
)

Embed = Callable[[list[str]], list[list[float]]]
_log = log.get("align")
_SYNONYMS = {"number": "id", "no": "id", "num": "id", "identifier": "id"}
_DROP_WORDS = {"record", "records", "table", "info", "information"}


def normalize(name: str) -> str:
    """Return a normal form of a name: lower case words, singular, with common synonyms mapped.

    Args:
        name: A table or attribute name.

    Returns:
        The words joined by one space.
    """
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", name)
    words = [w for w in re.split(r"[^a-z0-9]+", spaced.lower()) if w]
    out = []
    for w in words:
        if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-3] + "y" if w.endswith("ies") else w[:-1]
        out.append(_SYNONYMS.get(w, w))
    kept = [w for w in out if w not in _DROP_WORDS]
    return " ".join(kept or out)


_V2_WORDS = {"created": "creation", "create": "creation", "updated": "update",
             "modified": "update", "modification": "update", "at": "time"}  # fmt: skip


def role_name(col: str, table: str) -> str:
    """Return the scorer v2 name of a column: normal form, table words out, time words unified.

    Args:
        col: The column name.
        table: The name of its table.

    Returns:
        The words joined by one space. A name that would keep only "id" keeps the table words.
    """
    words = [_V2_WORDS.get(w, w) for w in normalize(col).split(" ")]
    rest = [w for w in words if w not in set(normalize(table).split(" "))]
    return " ".join(rest if rest and rest != ["id"] else words)


def lcs_score(a: str, b: str) -> float:
    """Return the longest common substring length divided by the shorter length."""
    a, b = a.replace(" ", ""), b.replace(" ", "")
    if not a or not b:
        return 0.0
    m = SequenceMatcher(None, a, b, autojunk=False).find_longest_match()
    return m.size / min(len(a), len(b))


def _cos(u: list[float], v: list[float]) -> float:
    nu = math.sqrt(sum(x * x for x in u))
    nv = math.sqrt(sum(y * y for y in v))
    return sum(x * y for x, y in zip(u, v, strict=True)) / (nu * nv) if nu and nv else 0.0


def _assign(
    gen: list[str], gold: list[str], score: Callable[[str, str], float], threshold: float
) -> list[tuple[str, str]]:
    cands = [(score(g, h), g, h) for g in gen for h in gold]
    cands = sorted((c for c in cands if c[0] >= threshold), key=lambda c: (-c[0], c[1], c[2]))
    used_g: set[str] = set()
    used_h: set[str] = set()
    pairs = []
    for _, g, h in cands:
        if g not in used_g and h not in used_h:
            pairs.append((g, h))
            used_g.add(g)
            used_h.add(h)
    return pairs


def match_names(
    gen: list[str],
    gold: list[str],
    embed: Embed | None = None,
    lcs_threshold: float = 0.75,
    embed_threshold: float = 0.7,
) -> list[tuple[str, str]]:
    """Match two lists of names one to one in three stages.

    Args:
        gen: The generated names.
        gold: The gold names.
        embed: A function that returns embeddings. None skips stage 3.
        lcs_threshold: The minimum stage-2 score.
        embed_threshold: The minimum stage-3 cosine similarity.

    Returns:
        Pairs of (generated name, gold name).
    """
    stages: list[tuple[Callable[[str, str], float], float]] = [
        (lambda a, b: float(normalize(a) == normalize(b)), 1.0),
        (lambda a, b: lcs_score(normalize(a), normalize(b)), lcs_threshold),
    ]
    if embed is not None:
        vecs: dict[str, list[float]] = {}

        def emb_score(a: str, b: str) -> float:
            missing = [n for n in (a, b) if normalize(n) not in vecs]
            for n, v in zip(missing, embed([normalize(n) for n in missing]), strict=True):
                vecs[normalize(n)] = v
            return _cos(vecs[normalize(a)], vecs[normalize(b)])

        stages.append((emb_score, embed_threshold))
    pairs: list[tuple[str, str]] = []
    for score, threshold in stages:
        rest_g = [g for g in gen if g not in {p[0] for p in pairs}]
        rest_h = [h for h in gold if h not in {p[1] for p in pairs}]
        if rest_g and rest_h:
            pairs += _assign(rest_g, rest_h, score, threshold)
    return pairs


def align(
    generated: Schema,
    gold: Schema,
    embed: Embed | None = None,
    lcs_threshold: float = 0.75,
    embed_threshold: float = 0.7,
    content: bool = False,
    v2: bool = False,
) -> Alignment:
    """Map generated attributes to gold attributes: tables first, then attributes in each pair.

    Args:
        generated: The generated schema.
        gold: The gold schema.
        embed: A function that returns embeddings. None uses the lexical stages only.
        lcs_threshold: The minimum stage-2 score.
        embed_threshold: The minimum stage-3 cosine similarity.
        content: Match tables by their columns before the fuzzy name stages (T34). Without
            it, two tables pair only when their names are similar.
        v2: Scorer v2 (T51): match columns by role_name, and pair identifiers and foreign
            keys by their role before the fuzzy stages. Rules are checked as in v1.

    Returns:
        The attribute pairs as (generated qname, gold qname), the extra generated attributes,
        and the missing gold attributes.
    """
    gen_t = {t.name: t for t in generated.tables}
    gold_t = {t.name: t for t in gold.tables}
    pairs: list[tuple[str, str]] = []
    names = partial(match_names, embed=embed, lcs_threshold=lcs_threshold,
                    embed_threshold=embed_threshold)  # fmt: skip
    tables = _match_tables(gen_t, gold_t, names) if content else names(list(gen_t), list(gold_t))
    tmap = dict(tables)
    for g, h in tables:
        ga, ha = _names(gen_t[g]), _names(gold_t[h])
        found = _match_v2(gen_t[g], gold_t[h], tmap, names, lcs_threshold) if v2 else names(ga, ha)
        for a, b in found:
            pairs.append((f"{g}.{a}", f"{h}.{b}"))
    gen_matched = {p[0] for p in pairs}
    gold_matched = {p[1] for p in pairs}
    return Alignment(
        pairs=sorted(pairs),
        extra=[a.qname for a in generated.attributes() if a.qname not in gen_matched],
        missing=[a.qname for a in gold.attributes() if a.qname not in gold_matched],
    )


Matcher = Callable[[list[str], list[str]], list[tuple[str, str]]]


def _match_tables(
    gen_t: dict[str, Table], gold_t: dict[str, Table], names: Matcher
) -> list[tuple[str, str]]:
    """Match tables: equal names, then column overlap of at least one half, then fuzzy names."""
    pairs = _assign(list(gen_t), list(gold_t), lambda a, b: float(normalize(a) == normalize(b)), 1)

    def overlap(g: str, h: str) -> float:
        ga, ha = _names(gen_t[g]), _names(gold_t[h])
        return len(names(ga, ha)) / max(len(ga), len(ha), 1)

    stages: list[Matcher] = [lambda g, h: _assign(g, h, overlap, 0.5), names]
    for stage in stages:
        rest_g = [g for g in gen_t if g not in {p[0] for p in pairs}]
        rest_h = [h for h in gold_t if h not in {p[1] for p in pairs}]
        if rest_g and rest_h:
            pairs += stage(rest_g, rest_h)
    return pairs


def _names(t: Table) -> list[str]:
    return [a.name for a in t.attributes]


def _roles(t: Table) -> dict[str, str]:
    """Map each column to its role name, or to itself when two columns share a role name."""
    r = {a: role_name(a, t.name) for a in _names(t)}
    seen = list(r.values())
    return {a: n if seen.count(n) == 1 else a for a, n in r.items()}


def _fk_targets(t: Table) -> dict[str, str]:
    return {i.from_attrs[0]: i.to_table for i in t.inclusions if len(i.from_attrs) == 1}


def _role_pairs(
    gt: Table, ht: Table, tmap: dict[str, str], ga: list[str], ha: list[str]
) -> list[tuple[str, str]]:
    """Pair the one-column primary keys, then foreign keys whose target tables are matched.

    Only columns in ga and ha (still unmatched) take part. A foreign key pairs only when
    exactly one candidate is left.
    """
    pk = [[k.attrs[0] for k in t.keys if k.primary and len(k.attrs) == 1] for t in (gt, ht)]
    out = [(pk[0][0], pk[1][0])] if all(pk) and pk[0][0] in ga and pk[1][0] in ha else []
    hfk = _fk_targets(ht)
    for c, target in _fk_targets(gt).items():
        used_h = {b for _, b in out}
        cands = [d for d, u in hfk.items() if tmap.get(target) == u and d in ha
                 and d not in used_h]  # fmt: skip
        if c in ga and c not in {a for a, _ in out} and len(cands) == 1:
            out.append((c, cands[0]))
    return out


def _match_v2(
    gt: Table, ht: Table, tmap: dict[str, str], names: Matcher, lcs: float
) -> list[tuple[str, str]]:
    """Match the columns of one table pair for scorer v2.

    Stages: equal role names, primary and foreign key roles, longest common substring of role
    names, then all stages of names on the full names (the embedding stage needs the table words).
    """
    rg, rh = _roles(gt), _roles(ht)
    back_g, back_h = {v: k for k, v in rg.items()}, {v: k for k, v in rh.items()}
    eq = _assign(list(rg.values()), list(rh.values()),
                 lambda a, b: float(normalize(a) == normalize(b)), 1)  # fmt: skip
    pairs = [(back_g[a], back_h[b]) for a, b in eq]
    left_g = [a for a in _names(gt) if a not in {p[0] for p in pairs}]
    left_h = [b for b in _names(ht) if b not in {p[1] for p in pairs}]
    pairs += _role_pairs(gt, ht, tmap, left_g, left_h)
    rest_g = [rg[a] for a in _names(gt) if a not in {p[0] for p in pairs}]
    rest_h = [rh[b] for b in _names(ht) if b not in {p[1] for p in pairs}]
    pairs += [(back_g[a], back_h[b]) for a, b in match_names(rest_g, rest_h, lcs_threshold=lcs)]
    rest_g = [a for a in _names(gt) if a not in {p[0] for p in pairs}]
    rest_h = [b for b in _names(ht) if b not in {p[1] for p in pairs}]
    return pairs + names(rest_g, rest_h)  # embeddings see the full names


def _one_table(parts: list[list[str]]) -> tuple[str, list[str]] | None:
    tables = {t for t, _ in parts}
    return (parts[0][0], [a for _, a in parts]) if len(tables) == 1 else None


def _rename_one(c: Constraint, mapping: dict[str, str]) -> Constraint | None:
    refs = constraint_refs(c)
    if any(r not in mapping for r in refs):
        return None
    new = [mapping[r].split(".", 1) for r in refs]
    if isinstance(c, Inclusion):
        n = len(c.from_attrs)
        src, dst = _one_table(new[:n]), _one_table(new[n:])
        if src is None or dst is None:
            return None
        return Inclusion(from_table=src[0], from_attrs=src[1], to_table=dst[0], to_attrs=dst[1])
    one = _one_table(new)
    if one is None:
        return None
    table, names = one
    match c:
        case Key():
            return Key(table=table, attrs=names, primary=c.primary)
        case FD():
            k = len(c.lhs)
            return FD(table=table, lhs=names[:k], rhs=names[k:])
        case NotNull():
            return NotNull(table=table, attr=names[0])


def _map_contract(
    contract: Contract, mapping: dict[str, str], attributes: list[Attribute], why: str
) -> tuple[Contract, list[str]]:
    kept: list[Constraint] = []
    drops: list[str] = []
    for c in contract.constraints():
        new = _rename_one(c, mapping)
        if new is None:
            drops.append(f"{why}: {type(c).__name__} {constraint_refs(c)}")
        else:
            kept.append(new)
    out = Contract(
        attributes=attributes,
        keys=[c for c in kept if isinstance(c, Key)],
        fds=[c for c in kept if isinstance(c, FD)],
        inclusions=[c for c in kept if isinstance(c, Inclusion)],
        not_nulls=[c for c in kept if isinstance(c, NotNull)],
        source=contract.source,
    )
    return out, drops


def project_with_drops(
    contract: Contract, alignment: Alignment, generated: Schema
) -> tuple[Contract, list[str]]:
    """Rename a gold contract to generated names. Drop constraints on unmatched attributes.

    A constraint is also dropped when its attributes map to more than one generated table.

    Args:
        contract: The gold contract.
        alignment: The alignment from align.
        generated: The generated schema, for the attribute types.

    Returns:
        The projected contract over the matched generated attributes, and one line per drop.
    """
    to_gen = {gold: gen for gen, gold in alignment.pairs}
    matched = set(to_gen.values())
    attrs = [a for a in generated.attributes() if a.qname in matched]
    out, drops = _map_contract(contract, to_gen, attrs, "missing in generated schema")
    for d in drops:
        _log.info("constraint_dropped", side="contract", detail=d)
    return out, drops


def project(contract: Contract, alignment: Alignment, generated: Schema) -> Contract:
    """Rename a gold contract to generated names. See project_with_drops.

    Args:
        contract: The gold contract.
        alignment: The alignment.
        generated: The generated schema.

    Returns:
        The projected contract.
    """
    return project_with_drops(contract, alignment, generated)[0]


def restrict(contract: Contract, keep: set[str]) -> tuple[Contract, list[str]]:
    """Keep only the attributes in keep and the constraints on them.

    Args:
        contract: A contract, usually Schema.as_contract() of the generated schema.
        keep: The qualified names to keep.

    Returns:
        The restricted contract, and one line per dropped constraint.
    """
    attrs = [a for a in contract.attributes if a.qname in keep]
    return _map_contract(contract, {q: q for q in keep}, attrs, "unmatched attribute")
