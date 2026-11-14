"""Build paper_results_verified.xlsx: every manuscript number with its verification record.

Sheets
  summary            counts of PASS / FAIL / NOT VERIFIABLE / NOT IDENTIFIED
  manuscript_checks  the 59 printed-value checks (present + recomputed)
  count_recon        B0 / final / matched count reconciliation
  event_level        all 34 events: reported vs recomputed MRL
  revision_numbers   numbers the revision added, with artifact provenance
  validation         the 135-test suite and its one environmental error
"""
import json
import os

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"
OUT = os.path.join(AUD, "paper_results_verified.xlsx")

wb = Workbook()
HDR = PatternFill("solid", fgColor="1F5FA8")
BOLD = Font(bold=True, color="FFFFFF")


def style_header(ws, ncol):
    for c in range(1, ncol + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = HDR
        cell.font = BOLD
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"


def autosize(ws, maxw=60):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        w = max((len(str(c.value)) for c in col if c.value is not None), default=8)
        ws.column_dimensions[letter].width = min(max(10, w + 2), maxw)


# ---------------------------------------------------------------- 1. summary
man = pd.read_csv(os.path.join(AUD, "logs", "phase4_reconciliation.csv"))
prov = json.load(open(os.path.join(AUD, "logs", "revision_number_provenance.json"),
                      encoding="utf-8"))
recon = pd.read_csv(os.path.join(AUD, "logs", "phase2_reconciliation.csv"))

ws = wb.active
ws.title = "summary"
ws.append(["Item", "Value", "Basis"])
rows = [
    ("Manuscript printed values checked", len(man), "logs/phase4_reconciliation.csv"),
    ("Manuscript printed values present in revised text",
     int(man["found_in_manuscript"].sum()), "audit_scripts/reconcile_revised.py"),
    ("Manuscript printed values recomputed from release",
     int(man["value_verified"].sum()), "audit_scripts/reconcile_revised.py"),
    ("Count-reconciliation checks", len(recon), "logs/phase2_reconciliation.csv"),
    ("Count-reconciliation PASS", int((recon.get("status") == "PASS").sum())
     if "status" in recon.columns else "see sheet"),
    ("Numbers added by the revision", len(prov), "logs/revision_number_provenance.json"),
    ("Added numbers traced to an artifact", sum(1 for p in prov if p["ok"]),
     "audit_scripts/trace_revision_numbers.py"),
    ("Event-level MRL recomputed", 34, "outputs/E4_PRICE_PATH_OBSERVATIONS.parquet"),
    ("B0 metrics recomputed", 627, "outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv"),
    ("Pipeline reproduction status", "PASS", "logs/run1_finalization.log"),
    ("Deterministic artifacts byte-identical", "53/54", "audit_scripts/compare_artifacts.py"),
    ("Tests passing (writable basetemp)", "135/135", "validation_environment_note.md"),
    ("Tests passing via shipped run_validation.py", "134/135",
     "logs/TEST_EXECUTION_RECEIPT.json (1 error = tmp_path PermissionError)"),
    ("Sealed files matching manifest", "1071/1072", "logs/f04_manifest_verify.json"),
    ("Sealed release files changed by this audit", 0, "logs/release_immutability_check.json"),
]
for r in rows:
    ws.append(list(r))
style_header(ws, 3)
autosize(ws)

# ------------------------------------------------------- 2. manuscript_checks
ws = wb.create_sheet("manuscript_checks")
cols = ["check_id", "printed_string", "found_in_manuscript", "value_verified",
        "source", "note"]
ws.append(cols)
for r in man.to_dict("records"):
    ws.append([r.get(c) for c in cols])
style_header(ws, len(cols))
autosize(ws, 70)

# ------------------------------------------------------------- 3. count_recon
ws = wb.create_sheet("count_recon")
ws.append(list(recon.columns))
for r in recon.to_dict("records"):
    ws.append([r[c] for c in recon.columns])
style_header(ws, len(recon.columns))
autosize(ws, 55)

# ------------------------------------------------------------- 4. event_level
obs = pd.read_parquet(os.path.join(REL, "outputs", "E4_PRICE_PATH_OBSERVATIONS.parquet"))
fin = obs[obs.condition == "E4_SOURCE_SUPPORTED_REMEDIATION"].copy()

# recompute MRL per event: min close/reference - 1
fin["x"] = fin.analysis_close / fin.reference_price - 1.0
rec = (fin.groupby("event_id", as_index=False)
       .agg(recomputed_mrl=("x", "min"), n_obs=("x", "size")))

ev = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
ev = ev[ev.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].copy()
m = ev.merge(rec, on="event_id", how="left")
m["reported_mrl"] = m["mrl_full"]
m["abs_diff"] = (m["recomputed_mrl"] - m["reported_mrl"]).abs()

ws = wb.create_sheet("event_level")
keep = ["event_id", "ticker", "market", "effective_session", "reference_price",
        "reported_mrl", "recomputed_mrl", "abs_diff", "n_obs"]
keep = [c for c in keep if c in m.columns]
ws.append(keep + ["status"])
for r in m.to_dict("records"):
    d = r.get("abs_diff")
    st = "PASS" if (d is not None and d == d and d < 1e-12) else "CHECK"
    ws.append([r.get(c) for c in keep] + [st])
style_header(ws, len(keep) + 1)
autosize(ws)

# --------------------------------------------------------- 5. revision_numbers
ws = wb.create_sheet("revision_numbers")
ws.append(["number", "claim", "artifact", "value_found", "status"])
for p in prov:
    ws.append([p["token"], p["claim"], p["artifact"], p["found"],
               "TRACED" if p["ok"] else "UNTRACED"])
style_header(ws, 5)
autosize(ws, 70)

# ---------------------------------------------------------------- 6. validation
ws = wb.create_sheet("validation")
ws.append(["suite", "exit_code", "tests", "failures", "errors", "skipped"])
try:
    rc = json.load(open(os.path.join(AUD, "reproduced_outputs", "run1_workspace",
                                     "logs", "TEST_EXECUTION_RECEIPT.json"),
                        encoding="utf-8"))
    for s in rc["suites"]:
        ws.append([s["suite"], s["exit_code"], s["tests"], s["failures"],
                   s["errors"], s["skipped"]])
    ws.append([])
    ws.append(["shipped pass_check", rc.get("pass_check"), "", "", "", ""])
except Exception as e:                                        # noqa: BLE001
    ws.append([f"(receipt unreadable: {e})"])
ws.append([])
ws.append(["NOTE: SOURCE_RECONCILIATION_COPY error is pytest tmp_path setup,"])
ws.append(["      PermissionError on host %TEMP%. With --basetemp inside the"])
ws.append(["      audit workspace: 33 passed, 0 errors."])
style_header(ws, 6)
autosize(ws)

wb.save(OUT)
print("wrote", OUT)
print("sheets:", wb.sheetnames)
print("event_level worst abs_diff:",
      float(m["abs_diff"].max()) if len(m) else "n/a",
      "| rows:", len(m), "| status counts:",
      m["abs_diff"].lt(1e-12).sum(), "PASS /", (~m["abs_diff"].lt(1e-12)).sum(), "CHECK")
