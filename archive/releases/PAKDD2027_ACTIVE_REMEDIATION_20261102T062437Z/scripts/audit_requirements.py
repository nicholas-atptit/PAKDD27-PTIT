"""Executable closeout requirements; scientific dependencies remain distinct gates."""
from common import *

REQUIRED=['E4_CORRECTED_EVENT_REGISTRY.csv','E4_CORRECTED_CANONICAL_GROUPS.csv','E4_CORRECTED_EVENT_TIMELINE.csv',
 'E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet','E4_CORRECTED_OUTCOME_COHORT.parquet','E4_EVENT_LEVEL_OUTCOMES.csv',
 'RECOVERED_DOCUMENT_REVIEW.csv','SOURCE_SUPPORTED_CORRECTIONS.csv','SOURCE_MISSING_RESIDUAL.csv',
 'ONTOLOGY_IMPLEMENTATION_CHANGELOG.md','EVENT_CLASSIFICATION_RECONCILIATION.csv','CANONICALIZATION_REPAIR_REPORT.md',
 'BASELINE_VS_E4_RESULTS.csv','E4_QC_DETECTION_RESULTS.csv','E4_QC_ABLATION_RESULTS.csv','E4_FALSE_EXCLUSION_ESTIMATES.csv',
 'E4_SURVIVAL_IDENTIFIABILITY.csv','E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv','E4_FINAL_SCIENTIFIC_RESULTS.md',
 'PAKDD_APPLIED_FINAL_EMPIRICAL_READINESS.md','README_REPRODUCE.md','ENVIRONMENT_MANIFEST.json']

def main():
    checks=[]
    def check(name,ok,evidence,boundary=''):
        checks.append(dict(requirement=name,pass_check=bool(ok),evidence=evidence,remaining_boundary=boundary))
    ev=read(ROOT/'E4_CORRECTED_EVENT_REGISTRY.csv');docs=read(ROOT/'RECOVERED_DOCUMENT_REVIEW.csv')
    original=read(ROOT/'evidence/DOCUMENT_MANIFEST.csv');sources=read(ROOT/'SOURCE_MISSING_RESIDUAL.csv')
    sample=read(ROOT/'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv');trace=read(ROOT/'outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv')
    fresh=read(ROOT/'outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv');results=read(ROOT/'BASELINE_VS_E4_RESULTS.csv')
    tests=json.loads((ROOT/'logs/TEST_EXECUTION_RECEIPT.json').read_text());repeat=json.loads((ROOT/'outputs/REPRODUCIBILITY_REPEAT_CHECK.json').read_text())
    preservation=json.loads((ROOT/'evidence/FINAL_PRESERVATION_VERIFICATION.json').read_text())
    frozen=json.loads((ROOT/'evidence/FROZEN_ORIGINAL_RELEASE_MANIFEST_CHECK.json').read_text())
    check('All named deliverables',all((ROOT/p).is_file() and (ROOT/p).stat().st_size>0 for p in REQUIRED),';'.join(REQUIRED))
    check('Protected original bytes',preservation['pass_check'] and frozen['pass'],'evidence/FINAL_PRESERVATION_VERIFICATION.json; evidence/FROZEN_ORIGINAL_RELEASE_MANIFEST_CHECK.json','Historical seven pre-existing manifest mismatches remain separately disclosed.')
    check('All 86 recovered originals processed',len(original)==86 and set(original.sha256)<=set(docs.sha256),'RECOVERED_DOCUMENT_REVIEW.csv; evidence/DOCUMENT_MANIFEST.csv')
    scanned=docs[docs.sha256.isin(original.sha256)].method.str.contains('VISUAL',case=False).sum()
    check('Scanned-page review',scanned>=44 and len(list((ROOT/'evidence/pages').glob('CONTACT_SCANNED_*.jpg')))==19,'Recorded visual facts with page references; 19 preserved contact sheets','Long source appendices were inspected only where relevant; no fabricated OCR.')
    check('Captured source identity and mapping',docs.sha256.is_unique and all(sha(ROOT/r.path)==r.sha256 and set(r.event_ids.split(';'))<=set(ev.event_id) for r in docs.itertuples()),'evidence/ACTIVE_DOCUMENT_MANIFEST.csv; RECOVERED_DOCUMENT_REVIEW.csv','Context and distributor copies do not certify exact packet-original bytes.')
    check('All 66 missing-source cases worked',len(sources)==66 and not sources.e4_casework_status.str.contains('PENDING').any() and sources.precise_missing_fact.ne('').all(),'SOURCE_MISSING_RESIDUAL.csv; evidence/acquisition/REQUESTS.jsonl; evidence/ISSUER_ROUTE_INSPECTION.csv; evidence/ADDITIONAL_ROUTE_LIMITATIONS.json','Finite public routes recorded; inaccessible originals remain unavailable, not fabricated.')
    needed={'original_disclosure_id','underlying_event_id','canonical_event_id','market','issuer','security_id','original_source_document','source_hash','event_date','effective_session','corrected_family','realization_status','disclosure_role','focal_entity','event_instrument','evidence_tier','human_label','original_pipeline_label','corrected_evidence_supported_classification','equity_outcome_eligibility','reason_code','unresolved_dependencies'}
    check('Five axes and registry schema',needed<=set(ev.columns) and ev.event_id.is_unique,'E4_CORRECTED_EVENT_REGISTRY.csv','Source-known event validity and observed price eligibility remain distinct.')
    check('Required case remediation and chronology',(ROOT/'outputs/E4_REQUIRED_CASE_REMEDIATION.csv').is_file() and len(read(ROOT/'outputs/E4_LEGAL_PROCESS_CHRONOLOGY_TRACE.csv'))>0,'outputs/E4_REQUIRED_CASE_REMEDIATION.csv; outputs/E4_LEGAL_PROCESS_CHRONOLOGY_TRACE.csv','Unrecovered PKPU orders and case years remain unverified.')
    edges=read(ROOT/'evidence/Q5_RECIPROCAL_LINK_CHECK.csv');pairs=read(ROOT/'outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv')
    check('Canonicalization and blank-ID repair',edges.target_exists.map(truth).all() and edges.reciprocal.map(truth).all() and not edges.self_link.map(truth).any() and pairs.e4_safe_comparison.eq('NOT_APPLICABLE').sum()==310,'tests/test_e4.py; evidence/Q5_RECIPROCAL_LINK_CHECK.csv; outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv','Partial Q5 links are not complete canonicalization ground truth.')
    check('Probability/nonprobability separation',len(sample)==176 and sample.event_id.is_unique and len(trace)==66 and trace.sampling_weight.eq('NOT_APPLICABLE_NONPROBABILITY').all(),'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv; outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv','Event-cluster inclusion probabilities remain unknown; no event-population HT total.')
    check('Locked additional independent draw',len(fresh)==48 and set(fresh.event_id)==set(read(ROOT/'evidence/FRESH_SAMPLE_DRAW_V1.csv').event_id) and fresh.genuine_human_reference.eq('').all(),'evidence/FRESH_SAMPLE_FRAME_V1.csv; evidence/FRESH_SAMPLE_DRAW_V1.csv','Independent random sampling is executed; independent reference judgments are unavailable.')
    ident=read(ROOT/'E4_SURVIVAL_IDENTIFIABILITY.csv');unidentified=ident[~ident.identified.map(truth)]
    check('No unsupported survival points',len(unidentified)>0 and unidentified.estimate.eq('').all(),'E4_SURVIVAL_IDENTIFIABILITY.csv; tests/test_e4.py','Conditional censoring assumptions remain scientific limits beyond computational identifiability.')
    check('Actual scenarios and ablations',len(results)==17 and len(read(ROOT/'E4_QC_ABLATION_RESULTS.csv'))==6,'BASELINE_VS_E4_RESULTS.csv; E4_QC_ABLATION_RESULTS.csv','Five explicit sensitivity configurations are not global bounds over every unknown registry.')
    check('Historical results reconciled',read(ROOT/'outputs/HISTORICAL_BASELINE_CONSISTENCY.csv').pass_check.map(truth).all(),'outputs/HISTORICAL_BASELINE_CONSISTENCY.csv; tolerance 1e-12')
    check('Executed tests',tests['pass_check'] and all(s['tests']>0 and s['skipped']==0 and s['failures']==0 and s['errors']==0 for s in tests['suites']),'logs/TEST_EXECUTION_RECEIPT.json; intact isolated legacy suites')
    repeated=read(ROOT/'outputs/REPRODUCIBILITY_REPEAT_ARTIFACTS.csv')
    check('Deterministic independent rerun',repeat['pass_check'] and all(sha(ROOT/r.path)==r.after_sha256 for r in repeated.itertuples()),'outputs/REPRODUCIBILITY_REPEAT_CHECK.json; outputs/REPRODUCIBILITY_REPEAT_ARTIFACTS.csv; current bytes match repeated artifacts')
    check('No fabricated human adjudication',sha(ROOT/'inputs/label.xlsx')=='21793f45f759f70064f06eb7b32ad6ed22add8bd6d6c6e52a35d24bc91ff43eb' and ev.human_adjudicator_final_label.eq('').all(),'Preserved original label.xlsx; copied genuine reviewer cells','Gate H is NOT_AVAILABLE and does not block E4 completion.')
    save(pd.DataFrame(checks),'outputs/FINAL_REQUIREMENTS_AUDIT.csv')
    write('outputs/FINAL_REQUIREMENTS_AUDIT.json',dict(at_utc=utc(),checks=len(checks),pass_check=all(r['pass_check'] for r in checks),failed=[r['requirement'] for r in checks if not r['pass_check']],scope='Executable E4 completion; scientific limitations retained in separate release gates; final checksum verified separately'))
    log(checks)
    assert all(r['pass_check'] for r in checks)

if __name__=='__main__':main()
