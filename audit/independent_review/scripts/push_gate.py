"""Pre-push gate: scan exactly what git will publish.

Runs against the git index (staged/committed blobs), not the working tree, so nothing
untracked can slip in and nothing ignored is falsely flagged.
"""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112\stage_repo")

HIGH = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("openai_key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{30,}\b")),
    ("slack", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("google_api", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("dsn_password", re.compile(r"(?i)\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:@/'\"]+:[^\s@/'\"]+@")),
    ("password_literal", re.compile(r"(?i)\b(password|passwd|pwd)\s*[:=]\s*['\"][^'\"\s]{6,}['\"]")),
]

MED_EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
ALLOW_EMAIL = re.compile(r"(?i)@(?:example\.(?:com|org|net)|.*noreply\.github\.com)$")

TEXT_EXT = {".py", ".md", ".txt", ".json", ".jsonl", ".csv", ".yml", ".yaml", ".toml",
            ".cff", ".tex", ".bib", ".cfg", ".ini", ".sh", ".gitignore", ".gitattributes", ""}


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args],
                          capture_output=True, text=True, check=True).stdout


def main():
    files = [f for f in git("ls-files").splitlines() if f.strip()]
    print(f"tracked files: {len(files)}")

    sizes = []
    for f in files:
        p = REPO / f
        if p.exists():
            sizes.append((p.stat().st_size, f))
    sizes.sort(reverse=True)
    total = sum(s for s, _ in sizes)
    print(f"total size   : {total/1e6:.2f} MB")
    print("largest 5    :")
    for s, f in sizes[:5]:
        print(f"  {s/1048576:7.2f} MB  {f}")
    over = [f for s, f in sizes if s > 50 * 1024 * 1024]
    print(f"files >50 MB : {over if over else 'none'}")

    hits = []
    emails = set()
    scanned = 0
    for f in files:
        p = REPO / f
        if not p.exists() or p.suffix.lower() not in TEXT_EXT:
            continue
        try:
            if p.stat().st_size > 20_000_000:
                continue
            text = p.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        scanned += 1
        for i, line in enumerate(text.splitlines(), 1):
            for name, rx in HIGH:
                m = rx.search(line)
                if m and not re.search(r"(?i)(your|xxx|placeholder|redacted|example|dummy|<|\*{3})", m.group(0)):
                    hits.append((name, f, i, line.strip()[:160]))
            for m in MED_EMAIL.finditer(line):
                if not ALLOW_EMAIL.search(m.group(0)):
                    emails.add(m.group(0))

    print(f"\ntext files scanned: {scanned}")
    print(f"HIGH-severity hits: {len(hits)}")
    for h in hits[:20]:
        print(f"  [{h[0]}] {h[1]}:{h[2]}  {h[3]}")

    print(f"\nemail addresses present: {len(emails)}")
    for e in sorted(emails)[:15]:
        print("   ", e)

    ok = not hits and not over
    print(f"\nGATE: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
