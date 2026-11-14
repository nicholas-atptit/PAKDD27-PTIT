"""Pre-publication secret / PII / licence scan for the PAKDD27-PTIT repository.

Scans the candidate file set (text files only) for credential patterns and for
private-correspondence markers. Reports file:line for every hit so each can be
inspected before anything is committed.

Exit code 1 if any HIGH-severity hit is found.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
OUT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "secret_scan.json"

# Directories to scan (the candidate publication set)
TARGETS = [
    ROOT / "paper_outputs" / "PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z",
    ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112",
    ROOT / "PAKDD2027_AUDIT_20261112",
]

TEXT_EXT = {".py", ".md", ".txt", ".json", ".jsonl", ".csv", ".yml", ".yaml", ".toml",
            ".cfg", ".ini", ".tex", ".bib", ".cff", ".sh", ".ps1", ".bat", ".gitignore",
            ".gitattributes", ".html", ".htm", ".xml", ".log", ""}

PATTERNS = [
    ("HIGH", "aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("HIGH", "aws_secret", re.compile(r"(?i)aws.{0,20}secret.{0,20}['\"][0-9a-zA-Z/+=]{40}['\"]")),
    ("HIGH", "github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("HIGH", "github_pat_fine", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("HIGH", "openai_key", re.compile(r"\bsk-[A-Za-z0-9]{20,}T3BlbkFJ[A-Za-z0-9]{20,}\b")),
    ("HIGH", "openai_key_generic", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("HIGH", "anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{30,}\b")),
    ("HIGH", "slack_token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("HIGH", "google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("HIGH", "private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("HIGH", "jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("HIGH", "password_assignment", re.compile(r"(?i)\b(password|passwd|pwd)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]")),
    ("HIGH", "dsn_with_password", re.compile(r"(?i)\b(?:postgres|postgresql|mysql|mongodb(?:\+srv)?|redis)://[^\s:@/'\"\]]+:[^\s@/'\"\]]+@")),
    ("MED", "generic_token_assignment", re.compile(r"(?i)\b(api[_-]?key|apikey|access[_-]?token|auth[_-]?token|client[_-]?secret|secret[_-]?key)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]")),
    ("MED", "bearer_literal", re.compile(r"(?i)bearer\s+[A-Za-z0-9._-]{20,}")),
    ("MED", "email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("MED", "vietnamese_phone", re.compile(r"\b(?:\+84|0)(?:2\d{9}|9\d{8}|8\d{8}|7\d{8}|5\d{8}|3\d{8})\b")),
]

# Emails that are genuinely public / non-personal
EMAIL_ALLOW = re.compile(r"(?i)@(?:example\.(?:com|org)|users\.noreply\.github\.com|anthropic\.com|openai\.com|nousresearch\.com)$")

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv",
             "site-packages", "vendor", ".mypy_cache", ".ruff_cache"}
SKIP_FILES = {"secret_scan.json", "secret_scan.md"}
MAX_SIZE = 20_000_000


def is_text(p: Path) -> bool:
    if p.suffix.lower() not in TEXT_EXT:
        return False
    try:
        with p.open("rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" not in chunk
    except Exception:
        return False


def main():
    hits = []
    scanned = 0
    skipped_big = 0
    for base in TARGETS:
        if not base.exists():
            continue
        for dp, dn, fn in os.walk(base):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            for f in fn:
                p = Path(dp) / f
                if f in SKIP_FILES or not is_text(p):
                    continue
                try:
                    if p.stat().st_size > MAX_SIZE:
                        skipped_big += 1
                        continue
                    text = p.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue
                scanned += 1
                for lineno, line in enumerate(text.splitlines(), 1):
                    if len(line) > 4000:
                        continue
                    for sev, name, rx in PATTERNS:
                        m = rx.search(line)
                        if not m:
                            continue
                        if name == "email_address" and EMAIL_ALLOW.search(m.group(0)):
                            continue
                        # ignore obvious placeholders
                        frag = m.group(0)
                        if re.search(r"(?i)(your|xxx|placeholder|redacted|example|dummy|sample|<|\*{3})", frag):
                            continue
                        hits.append({
                            "severity": sev, "pattern": name,
                            "file": str(p), "line": lineno,
                            "context": line.strip()[:200],
                        })
    high = [h for h in hits if h["severity"] == "HIGH"]
    med = [h for h in hits if h["severity"] == "MED"]

    print(f"scanned {scanned} text files ({skipped_big} skipped >20MB)")
    print(f"HIGH: {len(high)}   MED: {len(med)}")
    if high:
        print("\n--- HIGH severity ---")
        for h in high[:60]:
            print(f"  [{h['pattern']}] {h['file']}:{h['line']}")
            print(f"      {h['context'][:150]}")
    if med:
        print("\n--- MEDIUM severity (first 40) ---")
        for h in med[:40]:
            print(f"  [{h['pattern']}] {h['file']}:{h['line']}  {h['context'][:110]}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"scanned": scanned, "high": len(high), "med": len(med),
                               "hits": hits}, indent=2), encoding="utf-8")
    print(f"\nwrote {OUT}")
    return 1 if high else 0


if __name__ == "__main__":
    sys.exit(main())
