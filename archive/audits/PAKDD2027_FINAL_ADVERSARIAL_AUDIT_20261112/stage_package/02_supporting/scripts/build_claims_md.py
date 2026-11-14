"""Render the final manuscript claims-audit markdown from the verified CSV.

Reads outputs/manuscript/claims_audit_final.csv and emits
docs/manuscript_claims_final_audit.md. Parent-verified findings are appended.
"""
import csv
from collections import Counter
from pathlib import Path

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
SRC = AUDIT / "outputs" / "manuscript" / "claims_audit_final.csv"
OUT = AUDIT / "docs" / "manuscript_claims_final_audit.md"

# Findings the parent verified independently against artifacts
PARENT_VERIFIED = [
    dict(
        id="PARENT-01", severity="high",
        claim="Abstract: 'whereas reference, clock and corporate-action gates alter neither'",
        artifact="FINAL_QC_ABLATIONS.csv",
        truth="FINAL_WITHOUT_PRICE_CLOCK: changed_matched_paths = 2, path_obs_total = 9215 vs "
              "baseline 9205. I verified this myself from the artifact.",
        why_wrong="The clock ablation DOES alter paths - two matched paths lengthen. 'Alter "
                  "neither' holds only for membership and the MRL measures, not for paths. The "
                  "manuscript's own Table 4 row and its Results sentence at l.256 "
                  "('Removing the price-clock gate still lengthens two matched paths') contradict "
                  "the Abstract.",
        fix="Restore the earlier, correct wording: 'leave its membership and loss measures "
            "unchanged'."),
    dict(
        id="PARENT-02", severity="high",
        claim="Results (BTS): 'That event ... is no longer active'",
        artifact="FINAL_EVENT_REGISTRY.csv",
        truth="V9EVT-f3b6a0c089b315460bfdbeb4 is present with underlying_event_validity = VALID, "
              "realization_status = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL, "
              "outcome_eligible = False. Verified independently.",
        why_wrong="The record was re-classified, not removed. What changed is the boundary RULE "
                  "(next-event -> next-outcome-eligible).",
        fix="'the boundary rule changed from next-event to next-outcome-eligible; the 2024-08-02 "
            "record remains in the registry as VALID with outcome_eligible=False'."),
    dict(
        id="PARENT-03", severity="high",
        claim="Results (SAB, INTP): case dates given as '9 September -> 25 October 2024' and "
              "'15 April to 22 May 2026'",
        artifact="FINAL_EVENT_REGISTRY.csv (event timestamps) + FINAL_EVENT_LEVEL_OUTCOMES.csv",
        truth="Those are EFFECTIVE SESSIONS. Root event dates are 2024-09-06 -> 2024-10-24 (SAB) "
              "and 2026-04-14 -> 2026-05-21 (INTP).",
        why_wrong="Conflates the session clock with the event date, which is exactly the "
                  "distinction the paper's own methodology section relies on.",
        fix="Use root event dates, or label the values explicitly as effective sessions."),
    dict(
        id="PARENT-04", severity="high",
        claim="Results (BTS): '(-54.07 pp) is boundary-induced' as the mechanism magnitude",
        artifact="recomputed from outputs/E4_PRICE_PATH_OBSERVATIONS.parquet + B0 paths",
        truth="Verified: d = 0.00 pp at h=2, -11.9617 pp from h=20 to h=200, -54.0670 pp at h=381. "
              "77.88% of the delta exists only past observation 200.",
        why_wrong="MRL is a running minimum and is monotone non-increasing in window length by "
                  "construction. Quoting the full-path value as the boundary defect's cost is a "
                  "horizon artefact.",
        fix="Report -54.07 pp at full path alongside about -11.96 pp at any shared horizon, and "
            "state that 77.9% accrues past observation 200."),
    dict(
        id="PARENT-05", severity="medium",
        claim="Results (SAB): 'the components cannot be separated here'",
        artifact="recomputed counterfactuals",
        truth="Boundary -19.696970 pp + anchor +1.128051 pp = -18.568919 pp total. Separation IS "
              "possible; the split is order-dependent by 0.285463 pp.",
        why_wrong="The release's NaN arises because its counterfactual pairs the FINAL effective "
                  "session with the B0 boundary (n=0). That is a construction artefact.",
        fix="Report boundary -19.70 pp and anchor +1.13 pp with the 0.29 pp order-dependence "
            "flagged."),
    dict(
        id="PARENT-06", severity="high",
        claim="Mechanism taxonomy: root / timing / reference as three channels; MAPI a 'pure "
              "reference effect'",
        artifact="price panel, hash-verified; outputs/f1_reference_check.json",
        truth="418/418 event arms have reference_price exactly equal to the prior session's "
              "analysis_close (max |diff| 2.8e-14). The anchor is a deterministic function of the "
              "timing decision.",
        why_wrong="There are at most TWO independent channels, not three. 'Pure reference effect' "
                  "is a restatement of 'the root moved'.",
        fix="State in Methods that reference_price = prior-session close by construction, and "
            "recast the MAPI result as the timing decision expressed in the level. Also disclose "
            "that a 14m38s margin against the 16:00 cutoff flips it to 0.00 pp."),
    dict(
        id="PARENT-07", severity="medium",
        claim="Results: 'The boundary component averages -3.18 pp over the 17 pairs where it is "
              "defined'",
        artifact="FINAL_QC_ABLATIONS.csv / contrast recomputation",
        truth="16 of the 17 boundary components are exact zeros by construction (CF_EQUALS_FINAL).",
        why_wrong="This is one number divided by seventeen zeros, not a distribution over "
                  "boundary effects.",
        fix="'is -54.07 pp in one pair and exactly zero in the other 16 by construction'."),
    dict(
        id="PARENT-08", severity="medium",
        claim="Results (INTP): 'On the five identical dates the change is +9.85 pp'",
        artifact="recomputed; outputs/parent_spotcheck.json",
        truth="The five dates are the FINAL arm's own support and exclude the B0 argmin "
              "(2026-05-20). On full B0 support the anchor effect is +9.550721 pp.",
        why_wrong="The design restricts only the B0 arm and deletes the observation that produced "
                  "its result; the two valid answers differ by 0.301601 pp (order-dependent).",
        fix="Report +9.55 pp on full B0 support, or label +9.85 pp explicitly as 'conditional on "
            "the final arm's five dates'. Note the B0 root is also UNRESOLVED."),
]


def main():
    rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
    counts = Counter((r.get("status") or "").strip() for r in rows)

    L = []
    A = L.append
    A("# Final manuscript claims audit")
    A("")
    A("**Audit date:** 2026-11-12  ")
    A("**Manuscript audited:** the revised candidate under "
      "`manuscript_revision/` (main.tex lineage) and the R3 adversarial revision  ")
    A("**Method:** every consequential numerical claim traced to an artifact in the sealed release. "
      "No prior '59/59 verified' claim was accepted on trust; the audit was re-derived.")
    A("")
    A("---")
    A("")
    A("## 1. Headline")
    A("")
    A(f"**{len(rows)} claims checked.**")
    A("")
    A("| Status | n |")
    A("|---|---:|")
    for k in ("VERIFIED", "WRONG", "AMBIGUOUS", "UNTRACEABLE"):
        A(f"| {k} | {counts.get(k, 0)} |")
    A("")
    A("The arithmetic holds: every cohort size, MRL statistic, recovery value, RMST bound, "
      "matched-pair figure, ablation row and failure-mode count recomputes from the artifacts. "
      "What fails is **wording**, in eight specific places, and one of those eight is a factual "
      "error that contradicts the manuscript's own table.")
    A("")
    A("**This manuscript must not be described as fully verified.** The numerical layer is "
      "verified; the interpretive layer is not, and two independent limitations (no human-labelled "
      "validation set; five recovered sources that contradict their event design) cannot be fixed "
      "by editing prose.")
    A("")
    A("---")
    A("")
    A("## 2. Claims that fail, with the artifact that contradicts them")
    A("")
    for p in PARENT_VERIFIED:
        A(f"### {p['id']} — {p['claim']}")
        A("")
        A(f"**Severity: {p['severity']}**")
        A("")
        A(f"*Artifact:* `{p['artifact']}`  ")
        A(f"*What the artifact shows:* {p['truth']}  ")
        A(f"*Why the claim fails:* {p['why_wrong']}  ")
        A(f"*Minimal correction:* {p['fix']}")
        A("")
    A("---")
    A("")
    A("## 3. Claims flagged by the delegated audit")
    A("")
    A("| ID | Location | Status | Note |")
    A("|---|---|---|---|")
    for r in rows:
        st = (r.get("status") or "").strip()
        if st in ("VERIFIED", ""):
            continue
        A(f"| {r['claim_id']} | {r['manuscript_location']} | **{st}** | "
          f"{(r.get('note') or '').replace('|', '/')[:220]} |")
    A("")
    A("---")
    A("")
    A("## 4. What is verified and should not be re-litigated")
    A("")
    A("Confirmed by recomputation, so these need no further work:")
    A("")
    A("- 34 outcome events on 27 securities across 4 markets; B0 at 57 events / 33 securities.")
    A("- Median MRL -16.9953%, mean -16.5791%, Q25 -25.1504%, Q75 -2.7148% (34 events).")
    A("- Recovery@20/40/60 = 94.1176 / 97.0588 / 97.0588%, risk sets 2 / 1 / 1.")
    A("- Recovery@100 and RMST100 correctly NOT IDENTIFIED, bounds [97.06%, 100%] and [5.68, 6.85].")
    A("- B0 Recovery@100 = 91.7895% and RMST100 = 12.6954, both identified.")
    A("- 18 matched pairs on 14 securities; mean -2.6356 pp, median 0, 14 clusters.")
    A("- Ablation cohorts 56/38/34/34/34/32; sensitivity 46/33/32/30/13.")
    A("- 1,305 of 2,000 clustered bootstrap draws nonidentified at h=100 (695 identified).")
    A("- 53 packets with an exposure classification are a strict subset of the 66 lacking "
      "originals (intersection 53, residual-only 13).")
    A("- Zero look-ahead violations; zero paths starting before the effective session.")
    A("")
    A("---")
    A("")
    A("## 5. What the manuscript may not say")
    A("")
    A("| Prohibited | Why |")
    A("|---|---|")
    A("| Any accuracy, precision, recall or error-rate figure presented as validated | No "
      "human-labelled reference set exists; H4 is NOT_ESTABLISHED |")
    A("| That the cohort is 34 independent primary shocks | HA-0055 is a result report of the "
      "HA-0050 transaction; two TPIPL rows share one path and one row bundles two cases |")
    A("| That reference and timing are independent mechanisms | reference_price = prior-session "
      "close, 418/418 |")
    A("| That the four case components are additive | only boundary (BTS/SAB) and anchor (MAPI) "
      "are isolable; INTP is order-dependent |")
    A("| That '-54.07 pp' is the cost of the boundary defect | 77.88% accrues past observation "
      "200 under a running-minimum estimand |")
    A("| That the paper generalises beyond the four audited markets | 2 of 34 strictly "
      "source-confirmed; no population estimate |")
    A("")
    A("---")
    A("")
    A("## 6. Reproduction")
    A("")
    A("```bash")
    A("PY=PAKDD2027_AUDIT_20261112/env/pakdd2027-repro/Scripts/python.exe")
    A("$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/parent_spotcheck2.py")
    A("$PY PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112/scripts/verify_f1_v2.py")
    A("```")
    A("")
    A("Full claim list: `outputs/manuscript/claims_audit_final.csv` (121 rows).")

    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {OUT}")
    print("status counts:", dict(counts))


if __name__ == "__main__":
    main()
