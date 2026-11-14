"""Seal and verify the local additive release; no historical writes. v1.0.0."""
from pathlib import Path
import json
import sys
import zipfile
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
from human_core import *


def main():
    required = [
        "HUMAN_LABEL_VALIDATION_REPORT.md", "REVIEWER_AGREEMENT_RESULTS.csv", "REVIEWER_DISAGREEMENT_LEDGER.csv",
        "HUMAN_AI_LABEL_COMPARISON.csv", "HUMAN_CONSENSUS_LABELS.csv", "HUMAN_ADJUDICATION_REQUIRED.csv", "HUMAN_SOURCE_CONFLICTS.md",
        "HUMAN_REFERENCED_QC_METRICS.csv", "QC_CONFUSION_MATRICES.csv", "QC_UNSURE_COVERAGE_REPORT.md",
        "QC_GATE_EFFECTIVENESS_HUMAN.csv", "QC_ABLATION_HUMAN.csv", "HUMAN_FALSE_NEGATIVE_LEDGER.csv",
        "HUMAN_WEIGHTED_FALSE_EXCLUSION_ESTIMATES.csv", "HUMAN_CANONICAL_EVENT_RECONCILIATION.csv", "FALSE_EXCLUSION_UNCERTAINTY_REPORT.md",
        "HUMAN_INFORMED_EVENT_REGISTRY.csv", "HUMAN_INFORMED_EVENT_TIMELINE.csv", "HUMAN_INFORMED_EVENT_LEVEL_OUTCOMES.csv",
        "HUMAN_INFORMED_OUTCOME_COHORT.parquet", "EVENT_LEVEL_CHANGE_ATTRIBUTION.csv", "FINAL_HUMAN_REFERENCED_RESULTS.csv",
        "SURVIVAL_IDENTIFIABILITY_HUMAN.csv", "BASELINE_VS_HUMAN_CORRECTED.csv", "HUMAN_CORRECTED_COHORT_FLOW.csv",
        "HUMAN_CORRECTED_KM_CURVES.csv", "DOWNSTREAM_IMPACT_HUMAN.md", "ENVIRONMENT_MANIFEST.json", "README_REPRODUCE.md",
        "DATASET_SCHEMA.csv", "DATASET_SCHEMAS.md", "FINAL_EVIDENCE_LEDGER.csv", "FINAL_HUMAN_VALIDATION_REPORT.md",
        "FINAL_SCIENTIFIC_ACCEPTANCE_AFTER_HUMAN_LABELS.md", "PAKDD2027_APPLIED_DATA_SCIENCE_EVIDENCE_READINESS.md",
        "logs/pytest_junit.xml", "logs/INDEPENDENT_RECONCILIATION_CHECKS.csv", "evidence/BASELINE_SERIALIZATION_RECONCILIATION.csv"]
    checks = [{"check": "required:" + f, "passed": (ROOT / f).is_file()} for f in required]
    rec = pd.read_csv(ROOT / "logs/INDEPENDENT_RECONCILIATION_CHECKS.csv")
    checks.append({"check": "all independent reconciliation checks passed", "passed": bool(rec.passed.all())})
    xml = ET.parse(ROOT / "logs/pytest_junit.xml")
    suites = xml.findall(".//testsuite")
    checks.append({"check": "actual tests no failures/errors/skips", "passed": all(int(s.attrib.get("failures", 0)) + int(s.attrib.get("errors", 0)) + int(s.attrib.get("skipped", 0)) == 0 for s in suites)})
    # Tests of additive report calculations, separate from the intact pytest suite.
    price = pd.read_csv(ROOT / "outputs/INDEPENDENT_PRICE_GATE_REFERENCE_RESULTS.csv")
    checks.append({"check": "price flag reference accounting", "passed": bool((price.independently_confirmed_flags + price.contradicted_flags + price.unverified_flags == price.flagged_total).all())})
    checks.append({"check": "no unsupported price recall from unverified negatives", "passed": bool(price.population_recall.str.startswith("NOT_ESTIMABLE").all())})
    weighted = pd.read_csv(ROOT / "outputs/HUMAN_WEIGHTED_QC_SENSITIVITY.csv")
    checks.append({"check": "weighted confusion numerator/denominator consistency", "passed": bool(np.allclose(weighted.loc[weighted.metric.eq("recall"), "numerator_HT"], weighted.loc[weighted.metric.eq("recall"), "HT_TP"]) and np.allclose(weighted.loc[weighted.metric.eq("recall"), "denominator_HT"], weighted.loc[weighted.metric.eq("recall"), "HT_TP"] + weighted.loc[weighted.metric.eq("recall"), "HT_FN"]))})
    rounding = pd.read_csv(ROOT / "evidence/BASELINE_SERIALIZATION_RECONCILIATION.csv")
    checks.append({"check": "frozen baseline every cell within recorded precision", "passed": bool(rounding.within_recorded_precision.all())})
    repeat = json.loads((ROOT / "logs/REPORT_REGENERATION_REPEATABILITY.json").read_text(encoding="utf-8"))
    checks.append({"check": "repeat generation leaves all reported data identical", "passed": repeat["all_identical"] and repeat["files_checked"] > 0})
    availability = pd.read_csv(ROOT / "evidence/SOURCE_AVAILABILITY_BY_STRATUM.csv")
    checks.append({"check": "market-stratum source coverage covers probability sample exactly", "passed": int(availability.sample_records.sum()) == len(read(ROOT / "HUMAN_FALSE_NEGATIVE_LEDGER.csv"))})
    for file in ["HISTORICAL_CURRENT_STATE_LOCK.csv", "INPUT_SOURCE_HASHES.csv"]:
        lock = read(ROOT / "evidence" / file)
        checks.append({"check": "all original bytes unchanged:" + file, "passed": all(sha(Path(r.path)) == r.sha256 for r in lock.itertuples())})
    original_tests = HIST / "tests/test_vdq.py"
    checks.append({"check": "original 19-test source retained byte for byte", "passed": sha(original_tests) == sha(ROOT / "historical_source/tests/test_vdq.py")})
    checks.append({"check": "original completed workbook unchanged", "passed": sha(Path(CFG["original_workbook"])) == sha(ROOT / "inputs/label.xlsx")})
    out = pd.DataFrame(checks)
    save(out, "logs/FINAL_RELEASE_CHECKS.csv")
    assert out.passed.all(), out[~out.passed].to_string(index=False)
    codepaths = sorted([p for d in ["scripts", "tests", "config", "historical_source/vdq", "historical_source/tests", "historical_source/config"] for p in (ROOT / d).rglob("*") if p.is_file() and "__pycache__" not in p.parts])
    code = pd.DataFrame([{"version": "HUMAN-INTEGRATION-1.0.0", "path": p.relative_to(ROOT).as_posix(), "sha256": sha(p)} for p in codepaths])
    save(code, "SOURCE_VERSION_MANIFEST.csv")
    archive = ROOT / "source_v1.0.0.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as f:
        for p in codepaths:
            f.write(p, p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive) as f:
        assert all(hashlib.sha256(f.read(r.path)).hexdigest() == r.sha256 for r in code.itertuples())
    (ROOT / "MANIFEST_SCOPE.md").write_text("SHA256SUMS.txt covers all local release files including source archive, both task-local dependency builds, completed-label copy, raw-source hash receipts, scientific outputs and failed-attempt logs. Only SHA256SUMS.txt and SHA256_VERIFICATION.json are excluded to avoid a self-referential checksum. Original inputs outside this directory are covered by evidence/INPUT_SOURCE_HASHES.csv and evidence/HISTORICAL_CURRENT_STATE_LOCK.csv. This is a private local research release, not a redistribution authorization.\n", encoding="utf-8")
    paths = sorted(p for p in ROOT.rglob("*") if p.is_file() and p.name not in {"SHA256SUMS.txt", "SHA256_VERIFICATION.json"})
    manifest = ROOT / "SHA256SUMS.txt"
    manifest.write_text("".join(f"{sha(p)} *./{p.relative_to(ROOT).as_posix()}\n" for p in paths), encoding="utf-8")
    bad = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        digest, name = line.split(" ", 1)
        p = ROOT / name.lstrip("*").removeprefix("./")
        if sha(p) != digest:
            bad.append(str(p))
    result = {"files_verified": len(paths), "mismatches": bad, "manifest_sha256": sha(manifest),
              "release_checks_passed": len(checks), "original_test_source_unchanged": True,
              "scientific_verdict": "FAIL_FOR_FINALIZATION; PASS_WITH_LIMITATIONS_FOR_LOCAL_FAILURE_ANALYSIS"}
    (ROOT / "SHA256_VERIFICATION.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    assert not bad
    print(json.dumps(result))


if __name__ == "__main__":
    main()
