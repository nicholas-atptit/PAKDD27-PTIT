"""Validate LaTeX cross-references in the revised manuscript."""
import re
import sys

TEX = (r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\manuscript_revision\main.tex")
t = open(TEX, encoding="utf-8").read()

refs = set(re.findall(r"\\ref\{([^}]*)\}", t))
labels = set(re.findall(r"\\label\{([^}]*)\}", t))
cites = set(re.findall(r"\\cite\{([^}]*)\}", t))
citekeys = set()
for c in cites:
    for k in c.split(","):
        citekeys.add(k.strip())

bib = open(TEX.replace("main.tex", "references.bib"), encoding="utf-8").read()
bibkeys = set(re.findall(r"@\w+\{([^,]*),", bib))

print("refs:", len(refs), "| labels:", len(labels))
missing = sorted(refs - labels)
print("UNRESOLVED \\ref:", missing if missing else "none")
print("unused labels:", sorted(labels - refs))

print("\ncitation keys used:", len(citekeys), "| bib entries:", len(bibkeys))
undeclared = sorted(citekeys - bibkeys)
print("CITED BUT NOT IN BIB:", undeclared if undeclared else "none")
uncited = sorted(bibkeys - citekeys)
print("in bib but never cited:", uncited if uncited else "none")

# structural sanity
print("\n\\begin/\\end balance:")
for env in ("itemize", "table", "figure", "tabularx", "equation", "minipage"):
    b = len(re.findall(r"\\begin\{" + env + r"\}", t))
    e = len(re.findall(r"\\end\{" + env + r"\}", t))
    print(f"  {env:10s} begin={b:2d} end={e:2d} {'OK' if b == e else 'MISMATCH'}")

# brace balance
print("\nbrace balance:", t.count("{") - t.count("}"), "(0 = balanced)")

sys.exit(0 if not missing and not undeclared else 1)
