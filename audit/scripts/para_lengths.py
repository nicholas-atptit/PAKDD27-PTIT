"""Report long prose paragraphs in the revised manuscript."""
import re

t = open(r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\manuscript_revision\main.tex",
         encoding="utf-8").read()

CLEAN = re.compile(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^{}]*\})?|[{}~]")
paras = re.split(r"\n[ \t]*\n", t)
rows = []
for p in paras:
    s = p.strip()
    if not s or s.startswith(("\\section", "\\begin", "\\end", "\\label",
                              "\\caption", "\\includegraphics", "\\centering")):
        continue
    words = len(CLEAN.sub(" ", s).split())
    if words < 90:
        continue
    rows.append((words, s[:90].replace("\n", " ")))

rows.sort(reverse=True)
print(f"{'words':>6}  paragraph start")
print("-" * 92)
for w, h in rows:
    print(f"{w:6d}  {h}")
print("-" * 92)
print("total prose words:", sum(w for w, _ in rows))
