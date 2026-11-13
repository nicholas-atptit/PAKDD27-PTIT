"""Report abstract length and page-fit status of the revised manuscript."""
import re
import subprocess
from pathlib import Path

TEX = Path(r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112\manuscript_revision\main.tex")
t = TEX.read_text(encoding="utf-8")

m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", t, re.S)
body = m.group(1)
words = len(re.sub(r"\\[a-zA-Z]+\*?|[{}~$]", " ", body).split())
print("abstract words:", words)

# count prose words overall
clean = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^{}]*\})?|[{}~]", " ", t)
print("source prose words (rough):", len(clean.split()))
print("chars:", len(t))
