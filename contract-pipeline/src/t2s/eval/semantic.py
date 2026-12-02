"""Semantic pass (T54): a schema metric that checks what the schema can store, not its layout.

Strict pass asks for the gold design. The T50 and T53 audits show that most strict failures
are valid other designs or gold elements that the text does not name. Semantic pass turns the
gold schema into design-free checks, and keeps only the checks that the text supports:

  entity each gold entity (a table with no foreign key) whose text names one or more of its
         data columns has its own generated table
  field  each gold data column that the text names is stored somewhere in the schema
  link   each pair of gold entities that the text names has as many generated links as gold
         (a foreign key either way, a table that joins both, or a two-step key chain)
  ref    a gold reference column that names its target, and that the generated schema keeps,
         is in a generated foreign key (rule R3 of the audit rubric)
  target a generated foreign key whose column ends with a gold entity name points to it
  limit  a key made only of foreign keys does not forbid rows that gold allows, unless the
         table is a line item with a quantity or amount, or one sentence of the text says
         "each A ... each B" for the referenced tables (rule R2)

An item passes when no check fails. Text support is lexical (5-letter word prefixes): a field
is supported when all its words occur in one sentence; a link when both entity names occur in
the text.
"""

import re
from dataclasses import dataclass

from t2s.align import Embed, align, match_names, normalize, role_name
from t2s.model import Schema, Table

_LINE = {"quantity", "amount", "count", "qty"}
_SKIP = {"id", "the", "of", "and", "a"}


@dataclass(frozen=True)
class Finding:
    """One failed check: the check name and what failed."""

    check: str
    detail: str


def _stem(w: str) -> str:
    return w[:5]


def sentences(text: str) -> list[set[str]]:
    """Return the word stems of each sentence of the text.

    Args:
        text: The requirements text.

    Returns:
        One set of 5-letter word prefixes per sentence.
    """
    parts = re.split(r"[.;:!?\n]+", text)
    return [{_stem(w) for w in normalize(p).split(" ") if w} for p in parts if p.strip()]


def words(name: str) -> list[str]:
    """Return the content words of a name: normal form, without id and filler words."""
    return [w for w in normalize(name).split(" ") if w not in _SKIP]


def head(table: str) -> str:
    """Return the head noun of a table name: its last content word."""
    ws = words(table) or normalize(table).split(" ")
    return ws[-1]


def supported(groups: list[list[str]], sents: list[set[str]]) -> bool:
    """Return True when one sentence holds a stem of every word of every group."""
    need = {_stem(w) for g in groups for w in g}
    return bool(need) and any(need <= s for s in sents)


def _fk_cols(t: Table) -> set[str]:
    return {a for i in t.inclusions for a in i.from_attrs}


def _is_link(t: Table) -> bool:
    """Return True for a table that relates two or more tables and has no own identity."""
    pk = {a for k in t.keys if k.primary for a in k.attrs}
    targets = {i.to_table for i in t.inclusions}
    return len(targets) >= 2 and bool(pk) and pk <= _fk_cols(t)


def _relations(s: Schema) -> list[tuple[str, str, str]]:
    """Return (table a, table b, via) for each link: a direct foreign key or a link table."""
    out = []
    for t in s.tables:
        targets = sorted({i.to_table for i in t.inclusions} - {t.name})
        if _is_link(t):
            out += [(a, b, t.name) for i, a in enumerate(targets) for b in targets[i + 1 :]]
        else:
            out += [(t.name, u, "fk") for u in targets]
    return out


def _gen_links(s: Schema, a: str, b: str) -> int:
    """Count generated links between a and b: direct keys, joining tables, and key chains."""
    to = {t.name: {i.to_table for i in t.inclusions} for t in s.tables}
    n = (b in to.get(a, set())) + (a in to.get(b, set()))
    for x, targets in to.items():
        if x not in (a, b):
            n += {a, b} <= targets
            via_a, via_b = x in to.get(a, set()), x in to.get(b, set())
            n += (via_a and b in targets) or (via_b and a in targets)
    return n


def each_pair(text: str, a: str, b: str) -> bool:
    """Return True when one sentence says "each" up to 3 words before both table heads."""
    for part in re.split(r"[.;:!?\n]+", text):
        ws = [_stem(w) for w in normalize(part).split(" ") if w]
        hit = {ws[j] for i, w in enumerate(ws) if w == "each" for j in range(i + 1, i + 4)
               if j < len(ws)}  # fmt: skip
        if {_stem(head(a)), _stem(head(b))} <= hit:
            return True
    return False


@dataclass
class _Ctx:
    gen: Schema
    gold: Schema
    sents: list[set[str]]
    pairs: dict[str, str]  # gold qname -> generated qname
    tmap: dict[str, str]  # gold table -> generated table
    embed: Embed | None
    text: str = ""


def _context(gen: Schema, gold: Schema, text: str, embed: Embed | None) -> _Ctx:
    al = align(gen, gold, embed, content=True, v2=True)
    pairs = {h: g for g, h in al.pairs}
    tmap = {h.split(".")[0]: g.split(".")[0] for h, g in pairs.items()}
    return _Ctx(gen, gold, sentences(text), pairs, tmap, embed, text)


def _data(t: Table, sents: list[set[str]]) -> list[str]:
    """Return the data columns of t (no foreign keys, no IDs) that the text names."""
    fk = _fk_cols(t)
    return [a.name for a in t.attributes if a.name not in fk and words(a.name)
            and not normalize(a.name).endswith("id")
            and supported([words(a.name)], sents)]  # fmt: skip


def check_entities(c: _Ctx) -> list[Finding]:
    """Fail each gold entity that the text describes and that has no generated table."""
    return [Finding("entity", t.name) for t in c.gold.tables if not t.inclusions
            and t.name not in c.tmap and _data(t, c.sents)]  # fmt: skip


def check_fields(c: _Ctx) -> list[Finding]:
    """Fail each gold data column that the text names and the schema stores nowhere."""
    roles = [role_name(a.name, a.table) for a in c.gen.attributes()]
    out = []
    for t in c.gold.tables:
        for name in _data(t, c.sents):
            a = next(x for x in t.attributes if x.name == name)
            if f"{t.name}.{a.name}" in c.pairs:
                continue
            if not match_names(roles, [role_name(a.name, t.name)], c.embed):
                out.append(Finding("field", f"{t.name}.{a.name}"))
    return out


def check_links(c: _Ctx) -> list[Finding]:
    """Fail each related pair of gold entities with fewer generated links than gold links."""
    need: dict[tuple[str, str], int] = {}
    for a, b, _ in _relations(c.gold):
        doc = [set().union(*c.sents)] if c.sents else []
        if supported([[head(a)], [head(b)]], doc) and a in c.tmap and b in c.tmap:
            key = (min(a, b), max(a, b))
            need[key] = need.get(key, 0) + 1
    out = []
    for (a, b), n in sorted(need.items()):
        if c.tmap[a] != c.tmap[b] and _gen_links(c.gen, c.tmap[a], c.tmap[b]) < n:
            out.append(Finding("link", f"{a}-{b}: gold {n}"))
    return out


def check_refs(c: _Ctx) -> list[Finding]:
    """Fail a kept gold reference column that names its target but has no generated key."""
    out = []
    for t in c.gold.tables:
        for i in t.inclusions:
            if len(i.from_attrs) != 1 or i.to_table not in c.tmap:
                continue
            q = c.pairs.get(f"{t.name}.{i.from_attrs[0]}")
            if q is None:
                continue
            g_table, g_col = q.split(".", 1)
            names = head(i.to_table) in words(i.from_attrs[0])
            said = supported([words(i.from_attrs[0]) or ["_"], [head(i.to_table)]], c.sents)
            same = set(words(g_col)) & (set(words(i.from_attrs[0])) | {head(i.to_table)})
            gt = next(x for x in c.gen.tables if x.name == g_table)
            if (names or said) and same and g_col not in _fk_cols(gt):
                out.append(Finding("ref", f"{q} -> {c.tmap[i.to_table]}"))
    return out


def check_targets(c: _Ctx) -> list[Finding]:
    """Fail a foreign key whose column ends with the name of a gold entity but points elsewhere."""
    heads = {head(t.name) for t in c.gold.tables if not t.inclusions}
    out = []
    for t in c.gen.tables:
        for i in t.inclusions:
            ws = words(i.from_attrs[0]) if len(i.from_attrs) == 1 else []
            if ws and ws[-1] in heads and ws[-1] not in words(i.to_table):
                out.append(Finding("target", f"{t.name}.{i.from_attrs[0]} -> {i.to_table}"))
    return out


def check_limits(c: _Ctx) -> list[Finding]:
    """Fail a key of foreign keys only that forbids rows gold allows, except on line items."""
    back = {g: h for h, g in c.pairs.items()}
    gold_t = {t.name: t for t in c.gold.tables}
    out = []
    for t in c.gen.tables:
        line = any(set(normalize(a.name).split(" ")) & _LINE for a in t.attributes)
        for k in t.keys:
            if line or len(k.attrs) < 2 or not set(k.attrs) <= _fk_cols(t):
                continue
            refs = sorted({i.to_table for i in t.inclusions if set(i.from_attrs) <= set(k.attrs)})
            if len(refs) == 2 and each_pair(c.text, refs[0], refs[1]):
                continue
            mapped = {back.get(f"{t.name}.{a}", "").split(".")[-1] for a in k.attrs}
            h = gold_t.get(next((g for g, x in c.tmap.items() if x == t.name), ""))
            if h is not None and not any(set(g.attrs) <= mapped for g in h.keys):
                out.append(Finding("limit", f"{t.name}({','.join(k.attrs)})"))
    return out


CHECKS = (check_entities, check_fields, check_links, check_refs, check_targets, check_limits)


def semantic_check(gen: Schema, gold: Schema, text: str, embed: Embed | None) -> list[Finding]:
    """Run all semantic checks of a generated schema against gold and the text.

    Args:
        gen: The generated schema.
        gold: The gold schema.
        text: The requirements text.
        embed: The embedding function for name matching. None uses lexical stages only.

    Returns:
        The failed checks. An empty list is a semantic pass.
    """
    c = _context(gen, gold, text, embed)
    return [f for check in CHECKS for f in check(c)]
