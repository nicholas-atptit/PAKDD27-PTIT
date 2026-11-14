"""Re-open the generated workbooks and validate schema, row counts and event coverage."""
import sys

from openpyxl import load_workbook

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"

problems = []


def check(cond, msg):
    print(("  OK   " if cond else "  FAIL ") + msg)
    if not cond:
        problems.append(msg)


# ---------------------------------------------------------------- Phase 1 book
print("=== final_34_events_audit.xlsx ===")
wb = load_workbook(AUD + r"\final_34_events_audit.xlsx", data_only=True)
expected = ["all_34_events", "source_evidence", "eligibility_review",
            "status_summary", "needs_follow_up", "field_definitions"]
check(wb.sheetnames == expected, f"sheets = {wb.sheetnames}")

ws = wb["all_34_events"]
hdr = [c.value for c in ws[1]]
rows = list(ws.iter_rows(min_row=2, values_only=True))
check(len(rows) == 34, f"all_34_events has {len(rows)} data rows (expect 34)")
i = hdr.index("event_id")
ids = [r[i] for r in rows if r[i]]
check(len(set(ids)) == len(ids), f"event_id unique: {len(set(ids))}/{len(ids)}")
check(all(ids), "no blank event_id")

# every id must exist in the sealed release cohort
import pandas as pd
ev = pd.read_csv(REL + r"\FINAL_EVENT_LEVEL_OUTCOMES.csv")
coh = set(ev[ev.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].event_id)
missing = [x for x in ids if x not in coh]
check(not missing, f"all workbook event_ids exist in the release cohort (missing={missing[:3]})")

# ---------------------------------------------------------- paper_results book
print("\n=== paper_results_verified.xlsx ===")
wb2 = load_workbook(AUD + r"\paper_results_verified.xlsx", data_only=True)
exp2 = ["summary", "manuscript_checks", "count_recon", "event_level",
        "revision_numbers", "validation"]
check(wb2.sheetnames == exp2, f"sheets = {wb2.sheetnames}")

ws = wb2["manuscript_checks"]
rows = list(ws.iter_rows(min_row=2, values_only=True))
check(len(rows) == 59, f"manuscript_checks has {len(rows)} rows (expect 59)")

ws = wb2["event_level"]
hdr = [c.value for c in ws[1]]
rows = list(ws.iter_rows(min_row=2, values_only=True))
check(len(rows) == 34, f"event_level has {len(rows)} rows (expect 34)")
si = hdr.index("status")
st = [r[si] for r in rows]
check(all(s == "PASS" for s in st), f"event_level statuses: {set(st)}")
i = hdr.index("event_id")
eids = {r[i] for r in rows}
check(eids == coh, f"event_level ids == cohort ids ({len(eids)} vs {len(coh)})")

di = hdr.index("abs_diff")
mx = max((r[di] for r in rows if r[di] is not None), default=None)
check(mx is not None and mx < 1e-12, f"worst |reported-recomputed| MRL = {mx}")

ws = wb2["revision_numbers"]
rows = list(ws.iter_rows(min_row=2, values_only=True))
hdr = [c.value for c in ws[1]]
si = hdr.index("status")
check(all(r[si] == "TRACED" for r in rows),
      f"all {len(rows)} revision numbers TRACED ({[r[si] for r in rows]})")

print("\n" + ("ALL WORKBOOK CHECKS PASSED" if not problems
              else f"{len(problems)} PROBLEM(S)"))
sys.exit(0 if not problems else 1)
