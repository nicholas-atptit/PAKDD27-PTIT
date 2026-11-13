"""Verify the provenance claim behind the seven recovered source documents.

The subagent claimed three recovered Vietnam PDFs are byte-identical to ATTACHMENT_SHA256
values declared in a registry file. It cited a path that does not carry those columns, so
the claim must be located and re-tested rather than accepted.

Scans CSV/JSON/parquet metadata under paper_outputs and _RECOVERY for each declared hash.
"""
import json
import os
from pathlib import Path

ROOT = Path(r"K:\VSEF NEW PAPER")
OUT = ROOT / "PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112" / "outputs" / "provenance_verification.json"

TARGETS = {
    "a5ac5c2af9722b8c57f0482bb7af486a91eaded94a5cce8b315f150ceb026a77": "HA-0035",
    "ca7dd1a4152ad27b5bd307ff5e90ebd21f8c47d935d021dec36c236edf90fb62": "HA-0257",
    "79dab5721023e3efbc738775faecffa1d564df1cd2e4fae32f6963f11f784e84": "HA-0055",
}
SCAN_ROOTS = ["paper_outputs", "_RECOVERY"]
MAX_BYTES = 40_000_000


def main():
    hits = {pk: [] for pk in TARGETS.values()}
    scanned = 0
    for root in SCAN_ROOTS:
        base = ROOT / root
        if not base.exists():
            continue
        for dirpath, _dirnames, filenames in os.walk(base):
            for fn in filenames:
                if not fn.lower().endswith((".csv", ".json", ".txt", ".md")):
                    continue
                p = Path(dirpath) / fn
                try:
                    if p.stat().st_size > MAX_BYTES:
                        continue
                    text = p.read_bytes().decode("utf-8", "ignore").lower()
                except Exception:
                    continue
                scanned += 1
                for h, pk in TARGETS.items():
                    if h in text:
                        hits[pk].append(str(p.relative_to(ROOT)))

    print(f"files scanned: {scanned}\n")
    for pk, files in sorted(hits.items()):
        print(f"{pk}: {len(files)} file(s)")
        for f in files[:6]:
            print("   ", f)

    # For the first hit of each, confirm the column context
    print("\n--- column context of first hit ---")
    for pk, files in sorted(hits.items()):
        if not files:
            continue
        p = ROOT / files[0]
        try:
            lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        header = lines[0]
        cols = header.split(",")
        idx = [i for i, c in enumerate(cols) if "SHA" in c.upper()]
        print(f"{pk} in {files[0]}")
        print("   sha columns:", [cols[i] for i in idx])
        target = next(h for h, v in TARGETS.items() if v == pk)
        for ln in lines[1:]:
            if target in ln.lower():
                parts = ln.split(",")
                for i in idx:
                    if i < len(parts):
                        print(f"   {cols[i]} = {parts[i][:20]}")
                break

    OUT.write_text(json.dumps({"scanned": scanned, "hits": hits}, indent=2), encoding="utf-8")
    print("\nwrote", OUT)


if __name__ == "__main__":
    main()
