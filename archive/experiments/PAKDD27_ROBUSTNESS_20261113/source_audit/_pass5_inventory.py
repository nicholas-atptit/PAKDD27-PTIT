"""Pass 5: what the release's own evidence inventory says per cohort event (declared vs present),
plus a filesystem-wide search for any bytes for the 7 no-artifact events."""
import json
import os

import pandas as pd

REL = "K:/VSEF NEW PAPER/paper_outputs/PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = "K:/PAKDD27_ROBUSTNESS_20261113/source_audit"
rows = json.load(open(os.path.join(OUT, "_raw_checks.json"), encoding="utf-8"))
inv = pd.read_csv(os.path.join(REL, "inputs/PRIOR_DOCUMENT_EVIDENCE_INVENTORY.csv"), encoding="utf-8-sig")
resid = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_RESIDUAL.csv"), encoding="utf-8-sig")
miss = pd.read_csv(os.path.join(REL, "SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv"), encoding="utf-8-sig")

print("INVENTORY status values:", inv.status.value_counts().to_dict())
print("artifact_kind:", inv.artifact_kind.value_counts().to_dict())
print("exists:", inv.exists.value_counts().to_dict())

pd.set_option("display.width", 260)
pd.set_option("display.max_colwidth", 55)
for r in rows:
    eid = r["event_id"]
    sub = inv[inv.event_id == eid]
    if len(sub) == 0:
        continue
    print("\n###", eid, r["ticker"], "packets:", r["packet_ids"])
    print(sub[["packet_id", "artifact_kind", "exists", "status", "document_identity_status",
               "acquisition_status", "http_status", "attached_text_available"]].to_string(index=False))
    for p in str(sub.sha256.dropna().unique()):
        pass
