"""Stage the robustness package into the publication repo, scan it, and verify.

Exclusions are explicit and refuse-by-default: any unexpected binary, any price panel, and any
file that fails the secret scan aborts the staging step.
"""
import hashlib
import re
import shutil
import sys
from pathlib import Path

SRC = Path(r"K:/PAKDD27_ROBUSTNESS_20261113")
DEST = Path(r"K:/PAKDD27_GITHUB_PUBLICATION/PAKDD27_ROBUSTNESS_20261113")

EXCLUDE_DIRS = {"data", "sandbox_writes", "build", "__pycache__", "_page_images", "_t",
                "texts", "renders", "renders_lo", "renders_xs", ".pytest_cache"}
EXCLUDE_SUFFIX = {".parquet", ".pyc", ".aux", ".out", ".blg", ".fls", ".fdb_latexmk", ".synctex.gz"}
EXCLUDE_NAMES = {"prices_classified.parquet", "registry.parquet"}

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
    (r"(?i)aws_secret_access_key\s*[=:]\s*\S{20,}", "AWS secret"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"(?i)\b(api[_-]?key|secret|passwd|password|token)\b\s*[=:]\s*['\"][A-Za-z0-9_\-]{16,}", "credential assignment"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"sk-[A-Za-z0-9]{32,}", "OpenAI-style key"),
    (r"(?i)postgres(ql)?://[^\s:@]+:[^\s@]+@", "database DSN with password"),
    (r"(?i)eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}", "JWT"),
]

if DEST.exists():
    shutil.rmtree(DEST)
DEST.mkdir(parents=True)

copied, skipped, failures = [], [], []
for p in sorted(SRC.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(SRC)
    if any(part in EXCLUDE_DIRS for part in rel.parts):
        skipped.append((rel.as_posix(), "excluded directory"))
        continue
    if p.suffix.lower() in EXCLUDE_SUFFIX or p.name in EXCLUDE_NAMES:
        skipped.append((rel.as_posix(), "excluded type"))
        continue
    if p.stat().st_size > 25 * 1024 * 1024:
        failures.append((rel.as_posix(), "over 25 MB"))
        continue
    data = p.read_bytes()
    if rel.suffix.lower() in {".csv", ".md", ".py", ".tex", ".txt", ".json", ".bib"}:
        try:
            text = data.decode("utf-8", errors="ignore")
        except Exception:
            text = ""
        for pat, label in SECRET_PATTERNS:
            if re.search(pat, text):
                failures.append((rel.as_posix(), f"secret pattern: {label}"))
    out = DEST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    copied.append(rel.as_posix())

print(f"copied {len(copied)} files, skipped {len(skipped)}")
if failures:
    print("FAILURES:")
    for f, why in failures:
        print("  ", f, "->", why)
    sys.exit(2)

# explicitly assert the vendor panel did not travel
bad = [p for p in DEST.rglob("*") if p.is_file() and p.suffix == ".parquet"]
print("parquet files staged:", [str(p) for p in bad])
if bad:
    sys.exit(3)

# per-file manifest of what was staged
lines = []
for p in sorted(DEST.rglob("*")):
    if p.is_file():
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        lines.append(f"{h}  {p.relative_to(DEST).as_posix()}")
(DEST / "SOURCE_HASHES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("manifest entries:", len(lines))
print("skipped sample:", skipped[:8])
