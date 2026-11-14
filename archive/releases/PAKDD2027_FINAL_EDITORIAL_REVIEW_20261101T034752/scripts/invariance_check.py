"""Confirm the language pass left numbers, equations, citations, and table cells unchanged."""
import collections, json, re
from pathlib import Path
WS = Path(__file__).resolve().parents[1]
a = (WS.parent / "CLAUDE_FULL_AUDIT_20261101T030101" / "MANUSCRIPT_REVISED_CLEAN.md").read_text(encoding="utf-8")
b = (WS / "work" / "GRAMMAR_CORRECTED_MANUSCRIPT.md").read_text(encoding="utf-8")
BS = chr(92)
num = lambda s: collections.Counter(re.findall(r"[−-]?\d+(?:\.\d+)?%?", s))
eqs = lambda s: re.findall(r"\$\$.*?\$\$", s, re.S)
cits = lambda s: re.findall(re.escape(BS + "[") + r"\d+" + re.escape(BS + "]"), s)
rows = lambda s: [l for l in s.splitlines() if l.startswith("|")]
out = {
    "numeric_token_differences": dict((num(a) - num(b)) + (num(b) - num(a))),
    "display_equations": [len(eqs(a)), eqs(a) == eqs(b)],
    "citation_markers": [len(cits(a)), cits(a) == cits(b)],
    "table_rows": [len(rows(a)), sum(x != y for x, y in zip(rows(a), rows(b)))],
    "references_section_identical": a.split("# References")[1] == b.split("# References")[1],
}
(WS / "work" / "INVARIANCE_CHECK.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
