"""Stage the final-experiments package into the publication repository, with a secret scan.

Refuses on: vendor price tables, parquet/binary data, oversized files, or any credential pattern.
Writes a per-file SHA-256 manifest of what was staged.
"""
import hashlib
import re
import shutil
import sys
from pathlib import Path

SRC = Path(r"K:/PAKDD27_FINAL_EXPERIMENTS_20261114")
DEST = Path(r"K:/PAKDD27_GITHUB_PUBLICATION/PAKDD27_FINAL_EXPERIMENTS_20261114")

EXCLUDE_DIRS = {"__pycache__", "build", "sandbox_writes", "intercepted_writes", ".pytest_cache"}
EXCLUDE_SUFFIX = {".parquet", ".pyc", ".aux", ".out", ".blg", ".fls", ".fdb_latexmk", ".synctex.gz", ".zip"}
SECRETS = [
    (r"AKIA[0-9A-Z]{16}", "AWS key id"),
    (r"(?i)aws_secret_access_key\s*[=:]\s*\S{20,}", "AWS secret"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key"),
    (r"(?i)\b(api[_-]?key|secret|passwd|password|token)\b\s*[=:]\s*['\"][A-Za-z0-9_\-]{16,}", "credential"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"sk-[A-Za-z0-9]{32,}", "API key"),
    (r"(?i)postgres(ql)?://[^\s:@]+:[^\s@]+@", "DSN with password"),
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
    if p.suffix.lower() in EXCLUDE_SUFFIX:
        skipped.append((rel.as_posix(), "excluded type"))
        continue
    if p.stat().st_size > 25 * 1024 * 1024:
        failures.append((rel.as_posix(), "over 25 MB"))
        continue
    if p.suffix.lower() in {".csv", ".md", ".py", ".tex", ".txt", ".json", ".bib"}:
        text = p.read_bytes().decode("utf-8", errors="ignore")
        for pat, label in SECRETS:
            if re.search(pat, text):
                failures.append((rel.as_posix(), f"secret pattern: {label}"))
        # redistribution guard: a long table carrying per-observation prices is vendor-derived
        # data and must never enter the repository, whatever it is called.
        if p.suffix.lower() == ".csv" and rel.parts[:1] == ("ABLATIONS",) and rel.parts[-2:-1] == ("logs",):
            skipped.append((rel.as_posix(), "per-observation price table"))
            continue
        if p.suffix.lower() == ".csv":
            head = text.splitlines()[:1]
            nrows = text.count("\n")
            if head and nrows > 1000 and re.search(r"close|price", head[0], re.I):
                skipped.append((rel.as_posix(), f"price table with {nrows} rows"))
                continue
    out = DEST / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(p.read_bytes())
    copied.append(rel.as_posix())

print(f"copied {len(copied)}, skipped {len(skipped)}")
if failures:
    print("FAILURES:")
    for f, why in failures:
        print("  ", f, "->", why)
    sys.exit(2)

bad = [p for p in DEST.rglob("*") if p.is_file() and p.suffix == ".parquet"]
if bad:
    print("parquet staged:", bad)
    sys.exit(3)

# the supervisor archive is staged separately as an explicit exception
pkg = SRC / "READY_FOR_SUPERVISOR/PAKDD2027_final_evidence_package.zip"
if pkg.exists():
    (DEST / "READY_FOR_SUPERVISOR").mkdir(parents=True, exist_ok=True)
    shutil.copy2(pkg, DEST / "READY_FOR_SUPERVISOR" / pkg.name)
    copied.append("READY_FOR_SUPERVISOR/" + pkg.name)

lines = []
for p in sorted(DEST.rglob("*")):
    if p.is_file():
        lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(DEST).as_posix()}")
(DEST / "SOURCE_HASHES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("staged files:", len(lines))
