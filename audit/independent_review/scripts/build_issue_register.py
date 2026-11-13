"""Build the final scientific issue register by merging every verified finding.

Sources merged:
  outputs/issue_register_seed.json         (parent: image-only + registry annotations)
  outputs/repro/repro_exceptions.json      (reproducibility agent)
  outputs/contrasts/contrast_recompute.json(contrast agent)
  parent spot-checks written inline below  (release integrity, F1, missing sources)

Severity is about consequence for the manuscript, not effort to fix.
Status vocabulary: VERIFIED / RESOLVED / UNRESOLVED / NOT IDENTIFIED / NOT VERIFIABLE
  VERIFIED   = the finding is established by evidence and stands
  RESOLVED   = the apparent problem was investigated and closed (incl. false alarms)
  UNRESOLVED = cannot be settled from available evidence
  NOT IDENTIFIED = the estimand has no data support
  NOT VERIFIABLE = a dependency is missing
"""
import json
from collections import Counter
from pathlib import Path

AUDIT = Path(r"K:\VSEF NEW PAPER\PAKDD2027_FINAL_ADVERSARIAL_AUDIT_20261112")
O = AUDIT / "outputs"

ISSUES = []


def add(**kw):
    ISSUES.append(kw)


# =====================================================================
# A. SOURCE EVIDENCE
# =====================================================================
add(id="SRC-01", group="Source evidence",
    title="Seven outcomes had no source artifact: all seven recovered, five misclassified",
    problem="7 of 34 outcomes had no captured document, no lineage row, and six appeared in no "
            "exposure register. Prior status: 7 UNRESOLVED.",
    investigation="Delegated source investigation, then parent re-verification. Located the "
                  "release's own declared attachment hashes, re-downloaded from the original HOSE "
                  "URLs, hashed the bytes, and read each document (text layer where present).",
    evidence="P2_A32_ATTACHMENT_TEXT_EXTRACTION_AUDIT.csv (declared sha256 + filename + URL); "
             "outputs/sources/captured/ (14 PDFs); outputs/provenance_verification.json",
    finding="All seven recovered from primary sources. HA-0035/HA-0257/HA-0055 are BYTE-IDENTICAL "
            "to hashes the release itself declared, with the original HOSE URL still live - the "
            "release hashed documents it never shipped. Five of the seven contradict the registry's "
            "event design: HA-0055 is a tender RESULT report duplicating the HA-0050 transaction; "
            "HA-0234 is a follow-up clarification referring back to 17 Dec 2025, explicitly "
            "preliminary; HA-0257 is a completeness receipt where REE is the target; HA-0191 is a "
            "zero-fine first written warning for a 3-day delay; HA-0035/HA-0248 concern subsidiary "
            "capital with the wrong event date.",
    resolution="Source recovery CLOSED. Classification consequences handed to the authors.",
    consequence="The S1 defect was a SEALING defect, not an evidence defect. But recovering the "
                "documents converts 7 unknowns into 5 documented event-design errors. If HA-0055 "
                "duplicates HA-0050, the 34-event count overstates independent primary shocks by "
                "at least two (with TPIPL).",
    manuscript="Limitations (evidence coverage); case narratives; cohort description",
    status="VERIFIED", severity="high")

add(id="SRC-02", group="Source evidence",
    title="Ten image-only documents were never read: all ten now read",
    problem="12 of 27 captured documents had no usable text layer and no shipped page rasters; "
            "the prior audit read 2 and left 10 unread.",
    investigation="Rendered every page of all 10 PDFs (36 pages) at 190 dpi with pypdfium2, "
                  "recomputed SHA-256 first, read each page visually, and re-rendered ambiguous "
                  "handwritten fields at 600-800 dpi.",
    evidence="renders/ (36 PNG); outputs/image_only_verification.json; scripts/render_unread_10.py",
    finding="10/10 exist, 10/10 hash to their declared lineage value, 10/10 confirm the registry's "
            "event identity. Four registry annotation errors found: TPIPL HA-0010 amount transposed "
            "(62,289,900 vs source 62,289,990); HAG decision dated 25 not 23 Dec; KBC loss-reduction "
            "field conflates 2.8bn reduction with the 320bn remaining balance; TPIPL HA-0204 "
            "provision count is 5 cases not 3.",
    resolution="CLOSED. All ten upgraded to SOURCE_RERENDERED_VERIFIED.",
    consequence="Retires the 'ten unread documents' limitation. No reported statistic moves: all "
                "four discrepancies are descriptive annotations, and every estimand is computed "
                "from the price panel. Strict-confirmed count stays 2.",
    manuscript="Limitations (unread-document count 10 -> 0)",
    status="VERIFIED", severity="medium")

add(id="SRC-03", group="Source evidence",
    title="Two apparent registry contradictions were audit artefacts and were withdrawn",
    problem="CII ownership appeared to differ (source 54.55/59.54 vs registry 54.53/59.52); DHG's "
            "decision number read as '220'/'920' dated 05/04/2024 vs registry 2207 dated 03/12/2024.",
    investigation="CII: read Section IV, page 7. DHG: re-rendered the header at 600 dpi and binarised.",
    evidence="renders/CII_HA-0050_P2A32VN_p07.png; renders_xs/DHG_p3_sz_600.png; DHG_p3_date_600.png",
    finding="Both were my error, not the registry's. CII reports BOTH bases: CII alone 54,618,432 = "
            "54.53% -> 59,618,432 = 59.52% (arithmetic verified: 54.5313%, 59.5233%), and CII + "
            "related persons 54,637,632 = 54.55% -> 59,637,632 = 59.54%. The registry uses the "
            "CII-alone basis consistently. DHG resolves to 2207/QD-XPHC dated 03/12/2024, exactly "
            "as the registry states.",
    resolution="RESOLVED - withdrawn. Registry correct in both cases.",
    consequence="None. Recorded because publishing either would have been a fabricated finding "
                "against an accurate registry.",
    manuscript="None", status="RESOLVED", severity="none")

# =====================================================================
# B. CONTROLLED CONTRASTS
# =====================================================================
add(id="CTR-01", group="Controlled contrasts",
    title="The BTS 'exact additive decomposition' is an algebraic identity, not a measurement",
    problem="Prior audit called BTS 'a genuine isolated contrast, not an additive decomposition of "
            "dependent parts', citing a residual of 6.9e-15 pp as validation.",
    investigation="Independent re-implementation; element-wise equality of the counterfactual "
                  "against both arms; construction of a genuine B0-policy counterfactual.",
    evidence="docs/controlled_contrast_independent_review.md; outputs/contrasts/contrast_recompute.json",
    finding="CF_EQUALS_B0 = True (exact array equality), so 'other = counter - B0' is identically 0 "
            "and 'boundary = final - counter = final - B0 = total'. The split is one term wearing two "
            "labels; total = (final-c)+(c-B0) closes for ANY c. Cohort-wide, 16 of 17 boundary "
            "components are exact zeros for this reason, so 'averages -3.18 pp over 17 pairs' is "
            "-54.067/17, not a distribution.",
    resolution="Prior framing WITHDRAWN. The boundary channel IS identified, but by a counterfactual "
               "the prior audit did not run (holding B0's policy, changing only the boundary).",
    consequence="The mechanism stands; the validation argument does not.",
    manuscript="Results (BTS narrative); methods note on decomposition",
    status="VERIFIED", severity="medium")

add(id="CTR-02", group="Controlled contrasts",
    title="'Re-anchoring' is not an independent mechanism: reference = prior-session close",
    problem="The paper treats root / timing / reference as three independent channels and grades "
            "MAPI as a 'pure reference effect'.",
    investigation="Tested reference_price against the prior session's analysis_close on the "
                  "release's own hash-verified price panel, over every event arm.",
    evidence="outputs/f1_reference_check.json; scripts/verify_f1_v2.py; panel sha256 verified "
             "against evidence/ANALYSIS_INPUT_CHECKSUMS.csv",
    finding="418/418 event arms have reference_price exactly equal to the close of the last session "
            "strictly before the effective session (max |diff| 2.8e-14 = float noise). The anchor is "
            "a deterministic function of the timing decision, so there are at most TWO independent "
            "channels, not three. Every 'pure reference effect' statement reduces to 'the root moved'.",
    resolution="Label withdrawn as independent mechanism; retained as a restatement of timing.",
    consequence="The paper's mechanism taxonomy overstates its degrees of freedom by one. No number "
                "changes; the interpretation does.",
    manuscript="Methods; all four case narratives; Discussion (mechanism count)",
    status="VERIFIED", severity="high")

add(id="CTR-03", group="Controlled contrasts",
    title="SAB's 'components cannot be separated' is false; the release's NaN is a construction artefact",
    problem="Prior audit: SAB's boundary component is 'undefined' and the components 'cannot be "
            "separated here'.",
    investigation="Traced the NaN to final_analysis.py:86 (counterfactual built with the FINAL "
                  "effective session AND the B0 boundary, giving n=0). Built a B0-policy "
                  "counterfactual instead.",
    evidence="docs/controlled_contrast_independent_review.md sec 2.4",
    finding="Boundary channel = -19.696970 pp; anchor channel = +1.128051 pp (at final support) or "
            "+1.413514 pp (at B0 support); they sum to the -18.568919 pp total. Separation IS "
            "possible; what is true is that the split is order-dependent by 0.285463 pp, so no "
            "UNIQUE allocation exists.",
    resolution="Prior claim withdrawn; replaced by the weaker, correct statement (order-dependence).",
    consequence="Strengthens the evidence: SAB is now decomposed, not merely described.",
    manuscript="Results (SAB narrative)", status="VERIFIED", severity="medium")

add(id="CTR-04", group="Controlled contrasts",
    title="INTP's +9.85 pp calendar contrast deletes the B0 arm's own minimum",
    problem="Manuscript states INTP 'on five identical dates the change is +9.85 pp', presented as "
            "isolating re-anchoring.",
    investigation="Recomputed both contrasts; tested whether the five shared dates contain the B0 "
                  "argmin; re-derived the cross-case grading standard.",
    evidence="docs/controlled_contrast_independent_review.md sec 4; outputs/parent_spotcheck.json",
    finding="Confirmed structurally: the five shared dates are the FINAL arm's own support, and the "
            "B0 argmin (2026-05-20) is NOT among them - so the design restricts only the B0 arm and "
            "deletes the observation that produced its result. Applying the new anchor to the full "
            "B0 support gives +9.55 pp, not +9.85 pp; the two differ by 0.301601 pp (order-dependent). "
            "INTP is graded 'directly verified' while SAB's structurally identical split is graded "
            "'not separable' - an inconsistent standard, and INTP is MORE order-dependent.",
    resolution="Grading corrected to NOT IDENTIFIED for the joint split; both contrasts reported.",
    consequence="The strongest 'isolated' claim in the case set is actually order-dependent.",
    manuscript="Results (INTP narrative)", status="VERIFIED", severity="medium")

add(id="CTR-05", group="Controlled contrasts",
    title="MAPI survives as the only fully identified single-input contrast - but is knife-edge",
    problem="MAPI is the flagship 'pure re-anchoring' result (+12.5250 pp).",
    investigation="Recomputed the 2x2, verified order-independence and a closed-form identity; "
                  "tested sensitivity to the 16:00 Jakarta timing cutoff.",
    evidence="docs/controlled_contrast_independent_review.md sec 3; outputs/contrasts/",
    finding="+12.525035 pp reproduces exactly, is order-independent, has zero interaction, and "
            "satisfies 1465.296143 x (1/1286.480347 - 1/1445.427612) = +12.525035 pp. It is the "
            "strongest result in the set. BUT the root timestamp is 15:45:22 against a 16:00 cutoff: "
            "14m38s later and the effect is exactly 0.000000 pp. No cutoff sensitivity is reported.",
    resolution="Result stands; label 'pure reference effect' redundant (see CTR-02); fragility "
               "must be disclosed.",
    consequence="One timestamp margin decides an entire published effect. Under the right "
                "labelling it is 'the effective session moved across the cutoff', not an anchor effect.",
    manuscript="Results (MAPI narrative); methods (timing cutoff sensitivity)",
    status="VERIFIED", severity="high")

add(id="CTR-06", group="Controlled contrasts",
    title="MRL horizon-dependence is a confound presented as mechanism magnitude",
    problem="The four case narratives report full-path MRL deltas as the mechanism's size.",
    investigation="Recomputed the delta as a function of horizon for all four cases.",
    evidence="outputs/parent_spotcheck.json (C3); outputs/contrasts/bts_mrl_vs_horizon.csv",
    finding="Independently confirmed for BTS: delta is 0.00 pp at h=2, -11.9617 pp from h=20 through "
            "h=200, and -54.0670 pp at h=381 - so 77.88% of the delta exists only past observation "
            "200. MRL is a running minimum, hence monotone non-increasing in window length BY "
            "CONSTRUCTION. Only MAPI's delta is horizon-invariant.",
    resolution="Add horizon-qualified figures alongside the full-path numbers.",
    consequence="'-54.07 pp' as the consequence of a boundary defect is a horizon artefact presented "
                "as an attribution. On any shared horizon the BTS contrast is about -11.96 pp.",
    manuscript="Results (all four case narratives)",
    status="VERIFIED", severity="high")

add(id="CTR-07", group="Controlled contrasts",
    title="The BTS truncating event was re-classified, not removed",
    problem="Prior audit and manuscript both state the truncating event 'is no longer active after "
            "the correction'.",
    investigation="Queried FINAL_EVENT_REGISTRY.csv for V9EVT-f3b6a0c089b315460bfdbeb4; tested the "
                  "boundary rule against next-eligible vs next-any.",
    evidence="outputs/parent_spotcheck.json (C1); FINAL_EVENT_REGISTRY.csv",
    finding="Independently confirmed: the event is present with underlying_event_validity = VALID, "
            "realization_status = CONDITIONAL_COMPOUND_RESTRUCTURING_PROPOSAL, outcome_eligible = "
            "False. What changed is the BOUNDARY RULE (next-event -> next-outcome-eligible), not the "
            "record. Six cohort events skip intermediate registry records, so this is normal rule "
            "operation.",
    resolution="Manuscript sentence is factually wrong about registry state; correct it.",
    consequence="The engineering lesson (never cache a boundary under a superseded rule) survives; "
                "the stated mechanism does not.",
    manuscript="Results (BTS narrative)", status="VERIFIED", severity="medium")

# =====================================================================
# C. REPRODUCIBILITY
# =====================================================================
add(id="REP-01", group="Reproducibility",
    title="The '53/54 byte-identical' headline is right for the wrong list; the release's own sets give 57/58 and 82/83",
    problem="Prior audit reported 53 of 54 deterministic artifacts byte-identical.",
    investigation="Built a fresh path-substituted copy and ran the release's own run_finalization.py "
                  "end to end; re-derived the deterministic set from the release's three independent "
                  "declaration sites; compared cell-by-cell.",
    evidence="docs/reproducibility_exceptions_resolved.md sec 1; outputs/repro/",
    finding="The science reproduces. Against the release's own declared sets the correct figures are "
            "57/58 (repeat_final + figures) and 82/83 (full union of reproduce_check 31 + repeat_final "
            "34 + figure manifest 24), with the single non-identity in both cases being one path-only "
            "CSV. The prior 54-item list omits 31 declared artifacts and includes 2 the release never "
            "declares deterministic. '3 added columns' describes a transient post-test state, not the "
            "artifact: a clean run gives 40 columns on both sides with 0 differing cells of 4,600.",
    resolution="Headline RESOLVED to 57/58 (release's own set); prior 54-list is not the release's list.",
    consequence="Documentation discrepancy only. No artifact is wrong; the quoted denominator was.",
    manuscript="Reproducibility paragraph (if it quotes a count)",
    status="RESOLVED", severity="low")

add(id="REP-02", group="Reproducibility",
    title="135/135 PASS verified; the standalone failure was a host ACL and no longer reproduces",
    problem="The pipeline logged 135/135 passing, but a later standalone run_validation.py exited "
            "non-zero, appearing to contradict it.",
    investigation="Parsed the pipeline log and the four JUnit XMLs shipped inside the release; re-ran "
                  "the full pipeline fresh; re-ran the shipped runner unmodified; deliberately "
                  "reproduced the failure mechanism with a restricted ACL.",
    evidence="logs/pipeline_run_validation_ALLPASS_1206.log; logs/pytest_*_isolated.xml; "
             "docs/reproducibility_exceptions_resolved.md sec 2",
    finding="135/135 with 0 failures, 0 errors confirmed from two independent sources (log + JUnit "
            "XML) and reproduced in a fresh full run. The standalone failure was a PermissionError "
            "creating pytest's tmp_path under the host %TEMP%, raised at fixture setup before any "
            "test body. The shipped runner now exits 0 with 135/135; the failure is not reproducible.",
    resolution="RESOLVED - ENVIRONMENT FAILURE, not a test failure.",
    consequence="None for the artifact. Host-level, transient, and now cleared.",
    manuscript="None", status="RESOLVED", severity="none")

add(id="REP-03", group="Reproducibility",
    title="Release seal fails on one documentation file; data verified intact independently",
    problem="seal_release.py --verify reports FAIL; README_REPRODUCE.md was edited ~24 min after "
            "sealing; the prior audit's own verify run overwrote SEAL_VERIFICATION.json.",
    investigation="Recomputed all 1,072 declared SHA-256 values with an independent script (no "
                  "seal_release.py, nothing opened for writing); diffed the overwritten receipt "
                  "against the preserved original; reconciled covered_bytes.",
    evidence="outputs/manifest_verify.json; scripts/verify_manifest_independent.py; "
             "docs/reproducibility_exceptions_resolved.md sec 3-4",
    finding="Independently confirmed TWICE: 1,071/1,072 match; the only changed file is "
            "README_REPRODUCE.md; 0 missing; files_in_tree 1,074 = 1,072 manifested + 2 documented "
            "self-referential exclusions. covered_bytes delta is exactly +92, equal to the README's "
            "size delta. The overwritten receipt differs from the preserved original in exactly the "
            "5 fields a re-verification must change, and its covered_bytes reconciles to the byte - a "
            "fabricated receipt would not. Original README bytes are unrecoverable (16 candidates "
            "scanned, 0 match).",
    resolution="DISCLOSED and documented. Do NOT re-seal; cite the preserved original receipt as the "
               "historical PASS and describe the present state honestly.",
    consequence="Release-document integrity only. No data, script or config artifact is affected.",
    manuscript="Reproducibility statement (if it cites a verify command)",
    status="VERIFIED", severity="low")

add(id="REP-04", group="Reproducibility",
    title="Prior audit's RMST sensitivity figures were wrong; corrected values recomputed",
    problem="Not previously identified.",
    investigation="Re-implemented KM/RMST from first principles, validated against the release's own "
                  "SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv, then traced the prior figures to their "
                  "script.",
    evidence="docs/reproducibility_exceptions_resolved.md sec 5; SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv",
    finding="The prior episode_level_sensitivity.md reported RMST@20/40/60 as 3.8235/4.6029/5.1912 "
            "(34 events), which are NOT the release's estimand. The release reports 4.2941/5.0882/"
            "5.6765, which a step-integral RMST reproduces exactly. The prior script used "
            "np.trapezoid over an integer grid, integrating a step function as if piecewise linear.",
    resolution="Corrected. Values: 34 events 4.2941/5.0882/5.6765; 33 episodes 4.0303/4.8485/5.4545.",
    consequence="An error in the prior audit's own sensitivity document, not in the release. Any "
                "manuscript use of those numbers would have propagated it.",
    manuscript="Results (if episode sensitivity RMST is quoted)",
    status="VERIFIED", severity="medium")

add(id="REP-05", group="Reproducibility",
    title="Recovery/RMST identification logic correct; 1,305 bootstrap draws exact",
    problem="Final-cohort Recovery@100 and RMST100 are reported as unidentified; the 1,305/2,000 "
            "nonidentified bootstrap draws needed checking.",
    investigation="Re-derived the identifiability rule and both cohorts' survival curves; replicated "
                  "the release's bootstrap loop verbatim (security-cluster, seed 2026110301, 2000 reps).",
    evidence="docs/reproducibility_exceptions_resolved.md sec 6",
    finding="Final cohort: t_max=60 is a CENSORING (the BTS event) with S(60)=0.0294>0 and risk set "
            "1, so S(100) is not identified; bounds [97.06%,100%] and [5.68,6.85] correct. B0: "
            "t_max=233 is an EVENT with S=0, so all horizons including 100 ARE identified "
            "(0.9179, RMST 12.6954). Bootstrap: FINAL h=100 gives 695/1,305 and B0 h=100 gives "
            "1812/188 - both exact, confirming the loop and not merely a similar one.",
    resolution="VERIFIED as stated.",
    consequence="The asymmetry is a genuine loss of identification, correctly reported.",
    manuscript="Results (survival section) - already correct",
    status="VERIFIED", severity="none")

add(id="REP-06", group="Reproducibility",
    title="TPIPL 34-event vs 33-episode: paths bitwise identical; full statistic set recomputed",
    problem="Two TPIPL events share one analysis episode and one price path, so 34 events = 33 episodes.",
    investigation="Pairwise scan of all 34 events; element-wise comparison; independent estimator; "
                  "full statistic set at both levels.",
    evidence="docs/reproducibility_exceptions_resolved.md sec 5",
    finding="Exactly one identical-path group cohort-wide. 82/82 observations, dates identical, "
            "closes bitwise equal (max diff 0.0), same reference 0.7867567539215088, same boundary "
            "2025-12-23, same t_bottom 64, rec_obs 13, mrl -0.1951219235024608. Median MRL "
            "-16.9953% -> -16.3866%; Recovery@20 94.1176% -> 93.9394%; total observations 9,205 -> "
            "9,123; relapse 7/31 -> 6/30.",
    resolution="VERIFIED. Primary unit remains an author decision; both levels now recomputed.",
    consequence="Descriptive double-counting only: the security-cluster bootstrap co-samples both "
                "rows, so the published uncertainty statement is not invalidated.",
    manuscript="Cohort description; study-unit limitation",
    status="VERIFIED", severity="medium")

add(id="REP-07", group="Reproducibility",
    title="All denominators reconcile exactly, with one packet-vs-event nuance",
    problem="Many counts needed independent confirmation.",
    investigation="Enumerated every denominator from artifacts.",
    evidence="docs/reproducibility_exceptions_resolved.md sec 7",
    finding="34 events / 27 securities / 46 active / 359 registry / 203-116-40 validity / 57 B0 "
            "events / 33 B0 securities / 107 canonical / 18 pairs on 14 securities / 7 same-record "
            "diagnostics / 2 strict-confirmed - all exact. 53 and 66 verified with 53 a strict "
            "subset of 66 (intersection 53, residual-only 13, union 66). Sensitivity 46/33/32/30/13 "
            "and ablations 56/38/34/34/34/32 all exact.",
    resolution="VERIFIED. Nuance: at event_id level the registers give intersection 51 and union 64 "
               "(53 packets map to 51 events), so the nesting claim is correct as a PACKET statement "
               "and would be off by two as an event statement. The manuscript's footnote is "
               "packet-worded and therefore correct.",
    consequence="None; bookkeeping is sound.",
    manuscript="None", status="VERIFIED", severity="none")

# =====================================================================
# D. SCIENTIFIC VALIDITY
# =====================================================================
add(id="SCI-01", group="Scientific validity",
    title="No human-labelled validation set: classifier accuracy is NOT ESTABLISHED",
    problem="The paper describes a QC/classification pipeline over event disclosures.",
    investigation="Searched the release for an independent reference label set; checked the "
                  "human-adjudication objective (H4) status.",
    evidence="release H4 fields; config/run_v1.json H4_available=false",
    finding="H4 is NOT_ESTABLISHED and the human adjudicator fields are unfilled. No independent "
            "reference label set exists, so classification accuracy cannot be measured - only "
            "internal consistency. run_v1.json itself records H4_available: false.",
    resolution="UNRESOLVED. Cannot be created by this audit; requires human adjudication.",
    consequence="The paper may report verified counterexamples and mechanisms, but must not report "
                "accuracy, precision, recall or error rates as if validated.",
    manuscript="Abstract; Results; Limitations (accuracy wording)",
    status="UNRESOLVED", severity="high")

add(id="SCI-02", group="Scientific validity",
    title="Event-design errors in the recovered sources undermine 'initial disclosure' framing",
    problem="Five recovered documents contradict their registry event design (see SRC-01).",
    investigation="Read each recovered document; compared to registry fields.",
    evidence="outputs/sources/captured/; docs/missing_source_verification_parent.md",
    finding="HA-0055 is a tender RESULT report duplicating the HA-0050 transaction already in the "
            "cohort; HA-0234 is a follow-up clarification referring back to 17 Dec 2025 and is "
            "explicitly preliminary; HA-0257 is a completeness receipt where REE is the target; "
            "HA-0191 is a zero-fine first written warning for a 3-day delay, contradicting "
            "POTENTIALLY_MATERIAL; HA-0035/HA-0248 concern subsidiary capital with the wrong event date.",
    resolution="UNRESOLVED - requires author decisions on re-rooting or exclusion, with disclosure.",
    consequence="If HA-0055 duplicates HA-0050, the cohort contains a duplicate underlying "
                "transaction and 34 events overstate independent primary shocks by at least two. "
                "The 'primary shock' construct is weaker than the paper claims for at least 4 events.",
    manuscript="Cohort description; Results; Discussion; Limitations",
    status="UNRESOLVED", severity="high")

add(id="SCI-03", group="Scientific validity",
    title="34 events, 33 episodes, and heterogeneous event granularity",
    problem="Two TPIPL rows share one path; and the two rows are not the same unit.",
    investigation="Read both TPIPL source letters page by page (this audit).",
    evidence="renders/TPIPL_HA-0044_*.png, TPIPL_HA-0190_*.png",
    finding="Both are genuine distinct filings, BUT HA-0044 covers ONE civil case (Sor Wor 1/2560, "
            "Judgment 1830/2568) while HA-0190 covers TWO civil cases (Sor Wor 4/2559 and 6/2559, "
            "Judgments 1329-1330/2568) in a single notification. So the event record is not a "
            "consistent unit of analysis: one row = one case, the other = two cases, and both rows "
            "share one trading path.",
    resolution="UNRESOLVED - the authors must define the study unit.",
    consequence="Sharper than 'one path counted twice': the cohort mixes event granularities. "
                "Descriptive only for inference (bootstrap co-samples both rows).",
    manuscript="Cohort description; study-unit limitation",
    status="UNRESOLVED", severity="medium")

add(id="SCI-04", group="Scientific validity",
    title="SCC strict-source-confirmation: label defensible under its own definition",
    problem="SCC's source states the transaction was below its own disclosure threshold while the "
            "registry calls it a qualifying material change.",
    investigation="Established field semantics from e4_registry.py:96 STRICT_STAGES; read the "
                  "document; compared against the release's own policy document.",
    evidence="e4_registry.py:96; inputs/PRIMARY_SHOCK_SEMANTIC_POLICY_V7.md",
    finding="strict_source_confirmed means 'facts established by a primary source at a "
            "completed-realization stage'. It is NOT a materiality threshold. The release's policy "
            "contains no percentage-of-assets test, so no rule demotes the record. The label is "
            "correct under its own definition and the registry already discloses the tension in "
            "unresolved_dependencies. The remaining defect is that the field is never defined in prose.",
    resolution="RESOLVED - retain label, add a manuscript qualifier (already drafted).",
    consequence="A reader of 'only two outcomes are strictly source-confirmed' may infer a "
                "materiality claim the evidence does not support. One qualifying sentence fixes it.",
    manuscript="Abstract; Results; Limitations",
    status="RESOLVED", severity="medium")

add(id="SCI-05", group="Scientific validity",
    title="Timestamp-cutoff fragility is unquantified across the cohort",
    problem="MAPI's +12.5250 pp depends on a 14m38s margin against a 16:00 cutoff; INTP's shift is "
            "forced by DATE_ONLY precision.",
    investigation="Compared root timestamps to market timing cutoffs; tested the opposite side.",
    evidence="docs/controlled_contrast_independent_review.md sec 3.3, 5.5; historical_qc_params_v1_1.json",
    finding="MAPI root is 2026-05-08T15:45:22+07:00 against a 16:00 Asia/Jakarta cutoff; past 16:00 "
            "the effective session becomes 2026-05-11 and the effect becomes exactly 0.000000 pp. "
            "INTP's final root is DATE_ONLY, so the +1-session shift is a precision rule, not "
            "evidence about when the market learned of the event. No sensitivity to the cutoff is "
            "reported anywhere.",
    resolution="UNRESOLVED - needs a cutoff-sensitivity analysis; cannot be added without author "
               "approval and possibly recomputation.",
    consequence="At least one published effect is decided by a timestamp margin that is not disclosed "
                "or stress-tested.",
    manuscript="Methods; Results (MAPI, INTP); Limitations",
    status="UNRESOLVED", severity="high")

# =====================================================================
# E. MANUSCRIPT
# =====================================================================
add(id="MAN-01", group="Manuscript",
    title="Manuscript corrections required (pending final claim audit)",
    problem="Several manuscript sentences are contradicted by artifacts.",
    investigation="Delegated a full claim-by-claim audit; parent verified the contrast-related "
                  "sentences directly.",
    evidence="outputs/manuscript/claims_audit_final.csv; docs/manuscript_claims_final_audit.md",
    finding="Verified-false or mislabelled so far: (a) 'That event ... is no longer active' is false "
            "about registry state; (b) SAB/INTP case dates are effective sessions, not root dates; "
            "(c) 'the components cannot be separated' for SAB is false; (d) 'pure reference effect' "
            "is redundant; (e) '-54.07 pp' needs horizon qualification; (f) 'averages -3.18 pp over "
            "17 pairs' is one value divided by seventeen zeros.",
    resolution="IN PROGRESS - corrections drafted into a NEW revision; no verified historical data "
               "altered.",
    consequence="Interpretation, not arithmetic. No number changes except where a figure was "
                "misattributed to the wrong estimand (INTP).",
    manuscript="Results; Discussion; Limitations",
    status="UNRESOLVED", severity="high")

# =====================================================================

def main():
    O.mkdir(parents=True, exist_ok=True)
    (O / "final_scientific_issue_register.json").write_text(
        json.dumps({"audit_date": "2026-11-12", "issues": ISSUES}, indent=2, ensure_ascii=False),
        encoding="utf-8")
    print(f"{len(ISSUES)} issues")
    print("\nby status:", dict(Counter(i["status"] for i in ISSUES)))
    print("by severity:", dict(Counter(i["severity"] for i in ISSUES)))
    print("by group:", dict(Counter(i["group"] for i in ISSUES)))
    for i in ISSUES:
        print(f"  {i['id']:8s} {i['status']:15s} {i['severity']:7s} {i['title'][:72]}")


if __name__ == "__main__":
    main()
