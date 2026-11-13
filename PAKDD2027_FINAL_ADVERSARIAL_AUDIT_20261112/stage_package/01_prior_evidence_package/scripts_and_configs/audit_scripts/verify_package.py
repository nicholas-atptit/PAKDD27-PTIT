"""Verify the built evidence package: archive integrity, checksums, schemas, row counts.

Fails loudly rather than reporting success. Does not trust the builder's own output.
"""
import csv
import hashlib
import io
import json
import os
import sys
import zipfile

from openpyxl import load_workbook

AUD = r"K:\VSEF NEW PAPER\PAKDD2027_AUDIT_20261112"
ZIP = os.path.join(AUD, "PAKDD2027_final_evidence_package.zip")
REL = r"K:\VSEF NEW PAPER\paper_outputs\PAKDD2027_EMPIRICAL_FINAL_20261102T165645Z"

problems = []


def ok(cond, msg, detail=""):
    print(f"  {'OK  ' if cond else 'FAIL'} {msg}" + (f"  [{detail}]" if detail else ""))
    if not cond:
        problems.append(msg)


print("=== 1. archive integrity ===")
with zipfile.ZipFile(ZIP) as z:
    bad = z.testzip()
    ok(bad is None, "zip CRC test", f"first bad={bad}")
    names = z.namelist()
    ok(len(names) > 0, f"archive has {len(names)} entries")
    top = {n.split("/")[0] for n in names}
    ok(top == {"PAKDD2027_final_evidence_package"}, f"single top-level dir {top}")

    # required deliverables from the specification
    print("\n=== 2. required deliverables ===")
    required = ["results_summary.md", "evidence_summary.md", "final_34_events_audit.xlsx",
                "reproducibility_check.md", "paper_results_verified.xlsx",
                "event_error_propagation.csv", "case_study_analysis.md",
                "episode_level_sensitivity.md", "seal_provenance_incident.md",
                "limitations_and_claims.md", "package_manifest.md", "SHA256SUMS.txt"]
    for r in required:
        p = f"PAKDD2027_final_evidence_package/{r}"
        ok(p in names, r)
    for d in ("tables_and_figures/", "scripts_and_configs/", "logs/",
              "manuscript_revision/"):
        ok(any(n.startswith(f"PAKDD2027_final_evidence_package/{d}") for n in names),
           f"directory {d}")

    print("\n=== 3. checksum verification ===")
    sums = z.read("PAKDD2027_final_evidence_package/SHA256SUMS.txt").decode()
    entries = [ln.split("  ", 1) for ln in sums.strip().splitlines() if ln.strip()]
    mism, missing = [], []
    for declared, rel in entries:
        member = f"PAKDD2027_final_evidence_package/{rel}"
        if member not in names:
            missing.append(rel)
            continue
        actual = hashlib.sha256(z.read(member)).hexdigest()
        if actual != declared:
            mism.append(rel)
    ok(not missing, f"all {len(entries)} manifest files present", str(missing[:3]))
    ok(not mism, "all checksums match", str(mism[:3]))

    print("\n=== 4. spreadsheet schemas ===")
    wb = load_workbook(io.BytesIO(z.read(
        "PAKDD2027_final_evidence_package/final_34_events_audit.xlsx")), data_only=True)
    ws = wb["all_34_events"]
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    ok(len(rows) == 34, f"final_34_events_audit: {len(rows)} rows")
    hdr = [c.value for c in ws[1]]
    i = hdr.index("event_id")
    ids = [r[i] for r in rows if r[i]]
    ok(len(set(ids)) == 34, f"34 unique event ids ({len(set(ids))})")

    wb2 = load_workbook(io.BytesIO(z.read(
        "PAKDD2027_final_evidence_package/paper_results_verified.xlsx")), data_only=True)
    ws = wb2["event_level"]
    hdr = [c.value for c in ws[1]]
    r2 = list(ws.iter_rows(min_row=2, values_only=True))
    ok(len(r2) == 34, f"paper_results_verified: {len(r2)} event rows")
    si = hdr.index("status")
    ok(all(r[si] == "PASS" for r in r2), "all event-level rows PASS")
    di = hdr.index("abs_diff")
    mx = max((r[di] for r in r2 if r[di] is not None), default=None)
    ok(mx is not None and mx < 1e-12, "worst MRL recomputation diff < 1e-12", f"{mx}")

    print("\n=== 5. event coverage vs the sealed release ===")
    import pandas as pd
    ev = pd.read_csv(os.path.join(REL, "FINAL_EVENT_LEVEL_OUTCOMES.csv"))
    coh = set(ev[ev.condition == "FINAL_SOURCE_SUPPORTED_FAILURE_ANALYSIS"].event_id)
    ok(set(ids) == coh, f"audit workbook covers the cohort exactly ({len(coh)} ids)")

    print("\n=== 6. CSV schemas ===")
    for name, expect_cols in (
            ("event_error_propagation.csv", 40),
            ("four_cases_paper_table.csv", 10),
            ("paper_claims_traceability.csv", 6)):
        raw = z.read(f"PAKDD2027_final_evidence_package/{name}").decode("utf-8-sig")
        rd = list(csv.reader(io.StringIO(raw)))
        ncol = len(rd[0])
        ok(ncol >= expect_cols, f"{name}: {ncol} cols, {len(rd)-1} rows")
    raw = z.read("PAKDD2027_final_evidence_package/event_error_propagation.csv").decode("utf-8-sig")
    rd = list(csv.reader(io.StringIO(raw)))
    ok(len(rd) - 1 == 4, f"event_error_propagation has 4 case rows ({len(rd)-1})")
    tickers = {r[0] for r in rd[1:]}
    ok(tickers == {"BTS", "SAB", "MAPI", "INTP"}, f"four cases present {tickers}")

    print("\n=== 7. markdown content sanity ===")
    for name in ("results_summary.md", "limitations_and_claims.md",
                 "independent_review_findings.md", "seal_provenance_incident.md",
                 "package_manifest.md"):
        txt = z.read(f"PAKDD2027_final_evidence_package/{name}").decode("utf-8")
        ok(len(txt) > 500 and "TODO" not in txt and "PLACEHOLDER" not in txt.upper(),
           f"{name}: {len(txt):,} chars, no placeholders")

    print("\n=== 8. no fabricated empirical placeholders ===")
    suspects = []
    for n in names:
        if n.endswith((".csv", ".md", ".json")):
            try:
                t = z.read(n).decode("utf-8-sig", errors="ignore")
            except Exception:                                  # noqa: BLE001
                continue
            for pat in ("XXX", "TBD", "N/A_", "lorem", "placeholder_value",
                        "example.com/data"):
                if pat in t:
                    suspects.append((n.split("/")[-1], pat))
    ok(not suspects, "no placeholder tokens in data or text", str(suspects[:3]))

    print("\n=== 9. manuscript presence ===")
    tex = [n for n in names if n.endswith(("main.tex", "revised_manuscript.pdf"))]
    ok(len(tex) == 2, f"manuscript source + PDF present ({tex})")
    ok(any("manuscript_change_log" in n for n in names), "change log present")

print("\n" + ("PACKAGE VERIFIED" if not problems else
              f"PACKAGE FAILED {len(problems)} CHECK(S)"))
for p in problems:
    print("  -", p)
sys.exit(0 if not problems else 1)
