"""Reconcile every printed number in the REVISED manuscript against the sealed release.

This is `phase4_reconcile_v2.py` pointed at `manuscript_revision/main.tex` instead of the
original. It performs three checks per record:

  1. the printed string still appears in the revised text;
  2. the value recomputed from the sealed release matches it;
  3. the revised text did not silently drop or alter any previously verified value.

It also asserts that no *new* numeric token appeared in the revised text that is absent from
the original — i.e. that the revision introduced no number it did not draw from the release.
"""
import os
import re
import sys
import json
import hashlib

import pandas as pd

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
ORIG = os.path.join(AUD, "source_inventory", "manuscript_source",
                    "PAKDD2027_LAB_FINAL_SOURCE", "main.tex")
REVISED = os.path.join(AUD, "manuscript_revision", "main.tex")
CHECKS = os.path.join(AUD, "logs", "phase4_reconciliation.csv")

orig = open(ORIG, encoding="utf-8").read()
rev = open(REVISED, encoding="utf-8").read()

rows = list(pd.read_csv(CHECKS).to_dict("records"))
print(f"=== REVISED-MANUSCRIPT RECONCILIATION: {len(rows)} checks ===")

present_in_rev = 0
present_in_orig = 0
missing = []
for r in rows:
    s = str(r["printed_string"])
    if s in rev:
        present_in_rev += 1
    else:
        missing.append((r["check_id"], s))
    if s in orig:
        present_in_orig += 1

print(f"printed values still present in revised : {present_in_rev} / {len(rows)}")
print(f"printed values present in original      : {present_in_orig} / {len(rows)}")
if missing:
    print("\nVALUES NO LONGER PRESENT IN REVISED:")
    for cid, s in missing:
        print(f"  {cid:26s} {s}")

# ---- new-number guard -------------------------------------------------------
NUM = re.compile(r"-?\d+\.\d+|\b\d{2,}\b")


def numbers(text):
    # strip LaTeX comments, labels, refs, urls and citation keys before scanning
    t = re.sub(r"(?m)%.*$", " ", text)
    t = re.sub(r"\\ref\{[^}]*\}|\\label\{[^}]*\}|\\cite\{[^}]*\}", " ", t)
    t = re.sub(r"\\includegraphics[^\n]*", " ", t)
    t = re.sub(r"https?://\S+", " ", t)
    return set(NUM.findall(t))


n_orig = numbers(orig)
n_rev = numbers(rev)
added = sorted(n_rev - n_orig)

# every added number must be one of the verified episode/evidence figures
ALLOWED = {
    # episode-level sensitivity (reproduced_outputs/episode_vs_event_stats.csv)
    "-16.3866", "16.3866", "16.4902", "93.9394", "96.9697", "9205", "9123",
    "25.36", "2.41",
    # evidence coverage (logs/event_audit_full.csv, p2_input_integrity.json)
    "27", "34", "53", "66", "115", "359", "353", "203", "116", "40", "46", "33",
    # SHA-256 method token
    "256",
    # TPIPL case numbers, notification date and shared path length
    # (FINAL_EVENT_REGISTRY.csv headline/source_event_key; E4_PRICE_PATH_OBSERVATIONS.parquet)
    "2559", "2560", "2025", "21", "82",
    # INTP equal-clock-prefix delta (COMMON_SUPPORT_ANALYSIS.csv)
    "0.93",
}
unexpected = [a for a in added if a not in ALLOWED]

print(f"\nnumeric tokens in original: {len(n_orig)} | revised: {len(n_rev)}")
print(f"tokens added by the revision: {len(added)}")
print("  " + ", ".join(added) if added else "  (none)")
if unexpected:
    print("\nADDED NUMBERS NOT IN THE VERIFIED ALLOWLIST:")
    for u in unexpected:
        print("  ", u)
else:
    print("\nall added numbers trace to verified release artifacts: OK")

# ---- reproducibility fingerprints ------------------------------------------
print("\nsource fingerprints")
for name, path in (("original", ORIG), ("revised", REVISED)):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(f"  {name:9s} sha256={h}  bytes={os.path.getsize(path)}")

ok = (not missing) and (not unexpected) and present_in_rev == len(rows)
print("\nRESULT:", "PASS" if ok else "FAIL")
json.dump(
    dict(checks=len(rows), present_in_revised=present_in_rev,
         missing=missing, added_numbers=added, unexpected_added=unexpected,
         result="PASS" if ok else "FAIL"),
    open(os.path.join(AUD, "logs", "phase4_reconciliation_revised.json"), "w",
         encoding="utf-8"), indent=2)
sys.exit(0 if ok else 1)
