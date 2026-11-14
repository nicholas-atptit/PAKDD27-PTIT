"""Requirement-by-requirement evidence audit of this failure-analysis objective."""
from common import *
from final_analysis import FINAL,B0

REQUIRED=['FINAL_EVENT_REGISTRY.csv','FINAL_EVENT_TIMELINE.csv','FINAL_ANALYTICAL_COHORT.parquet','FINAL_EVENT_LEVEL_OUTCOMES.csv','SOURCE_TO_EVENT_LINEAGE.csv','FINAL_CORRECTION_LEDGER.csv','BASELINE_VS_FINAL.csv','MATCHED_EVENT_COMPARISON.csv','COMMON_SUPPORT_ANALYSIS.csv','QC_FAILURE_MODE_EVIDENCE.csv','FINAL_QC_ABLATIONS.csv','SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv','REGISTRY_COMPLETENESS_LIMITS.csv','PAKDD_EMPIRICAL_CLAIM_EVIDENCE_MATRIX.md','PAKDD_AUTHOR_RESULTS_HANDOFF.md','FINAL_SCIENTIFIC_CLOSEOUT.md','FINAL_SCOPE_CLOSEOUT.csv','README_REPRODUCE.md','ENVIRONMENT_MANIFEST.json']

def main():
    rows=[]
    def check(item,ok,evidence,limit=''):rows.append(dict(requirement=item,verified=bool(ok),authoritative_evidence=evidence,scope_limit=limit))
    def receipt(p):return json.loads((ROOT/p).read_text())
    e=read(ROOT/'FINAL_EVENT_REGISTRY.csv');o=read(ROOT/'FINAL_EVENT_LEVEL_OUTCOMES.csv');main=o[o.condition==FINAL];m=read(ROOT/'MATCHED_EVENT_COMPARISON.csv');risk=read(ROOT/'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv');ab=read(ROOT/'FINAL_QC_ABLATIONS.csv')
    check('Named final data, evaluation and author deliverables',all((ROOT/p).is_file() and (ROOT/p).stat().st_size>0 for p in REQUIRED),';'.join(REQUIRED))
    check('Sealed E4 verified against reconciliation targets',receipt('evidence/SEALED_E4_RECONCILIATION.json')['pass_check'],'evidence/SEALED_E4_RECONCILIATION.json; sealed baseline manifest')
    check('Historical inputs, original labels and sealed E4 preserved',receipt('evidence/FINAL_PRESERVATION_VERIFICATION.json')['pass_check'],'evidence/INITIAL_PRESERVATION_MANIFEST.csv; evidence/FINAL_PRESERVATION_VERIFICATION.json','Seven pre-existing historical mismatches remain disclosed, not rewritten.')
    missing=read(ROOT/'SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv')
    check('53 initially missing originals prioritized by actual exposure',len(missing)==53 and missing.packet_id.is_unique and missing.downstream_exposure.ne('').all() and not missing.blocks_failure_analysis.map(truth).any(),'SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv; outputs/CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv; actual request log','Context is distinct from exact originals; conditional exposure is not a classification.')
    lineage=read(ROOT/'SOURCE_TO_EVENT_LINEAGE.csv')
    check('Sources map to actual bytes, roles and downstream IDs',all(sha(ROOT/r.document_path)==r.document_sha256 for r in lineage.itertuples()) and set(lineage.event_id)<=set(e.event_id),'SOURCE_TO_EVENT_LINEAGE.csv; RECOVERED_DOCUMENT_REVIEW.csv; source bytes','Later contextual publications do not prove point-in-time availability of all attributes.')
    check('Corrections implemented with before/after lineage',len(read(ROOT/'FINAL_CORRECTION_LEDGER.csv'))>0,'FINAL_CORRECTION_LEDGER.csv; config/e4_policy_v1.json; tests/test_finalization.py')
    check('Full-cohort, composition and reference support calculated',set([B0,FINAL])<=set(read(ROOT/'BASELINE_VS_FINAL.csv').condition) and (ROOT/'outputs/COHORT_COMPOSITION.csv').exists(),'BASELINE_VS_FINAL.csv; outputs/COHORT_COMPOSITION.csv; Figure3','Different cohorts; aggregate contrast is not paired.')
    p=m[(m.membership=='MATCHED')&m.match_scope.eq('SOURCE_LINKED_UNDERLYING_EVENT')]
    check('Source-linked pairing separate from unsourced same-record diagnostics',len(p)>0 and p.source_hashes.ne('').all() and m[m.membership!='MATCHED'].paired_mrl_delta.eq('').all(),'MATCHED_EVENT_COMPARISON.csv; outputs/MATCHED_COMPARISON_SUMMARY.csv; Figure4','Working membership/materiality remains explicit; no unmatched pseudo-pairs.')
    c=read(ROOT/'COMMON_SUPPORT_ANALYSIS.csv')
    check('Common-support estimands and actual support separated',c.design.nunique()==6 and c[~c.supported.map(truth)].paired_common_mrl_delta.eq('').all(),'COMMON_SUPPORT_ANALYSIS.csv; outputs/COMMON_SUPPORT_SUMMARY.csv','Calendar intersection, equal clock and complete horizons are distinct conditional samples.')
    h=read(ROOT/'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv')
    check('Saved B0 paths independently reconstructed and reconciled',h.event_id.nunique()==57 and h.pass_check.map(truth).all(),'outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv; tolerance1e-12')
    unknown=risk[~risk.identified.map(truth)]
    check('Unsupported survival points excluded and risk sets present',len(unknown)>0 and unknown.recovery.eq('').all() and unknown.rmst_h.eq('').all(),'SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv; Figure6')
    decision=receipt('outputs/HEADLINE_ESTIMAND_DECISION.json')
    check('Headline horizon determined by support criterion',decision['eligible_common_primary_horizons']==[] and decision['primary_downstream_demonstration']=='MATCHED_AND_COMMON_SUPPORT_MRL_AND_MEASUREMENT_PROPAGATION','config/final_analysis_v1.json; outputs/HEADLINE_ESTIMAND_DECISION.json','RMST20 remains secondary with sparse later support; no favorable-horizon replacement.')
    check('Recurrent-security bootstrap diagnostics executed',len(receipt('outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json'))==4 and receipt('outputs/PAIRED_SECURITY_BOOTSTRAP.json')['reps']==2000,'outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json; outputs/PAIRED_SECURITY_BOOTSTRAP.json','Conditional exploratory intervals are not unconditional coverage or significance tests.')
    check('Six actual matched-design ablations and gate interactions',len(ab)==6 and set(ab.removed_gate)=={'semantic','canonical','price_clock','reference','corp_action','boundaries'},'FINAL_QC_ABLATIONS.csv; outputs/ABLATION_MATCHED_PATH_DETAILS.csv; Figure5','Intake fixed; root/role/boundary interactions are not additive accuracy contributions.')
    f=read(ROOT/'QC_FAILURE_MODE_EVIDENCE.csv')
    check('All required failure mechanisms have actual denominator/evidence',len(f)>=10 and f.unit.ne('').all() and f.denominator.ne('').all() and f.verification_method.ne('').all(),'QC_FAILURE_MODE_EVIDENCE.csv; outputs/FAILURE_CASE_LEDGER.csv; Figure2','Control behavior is not falsely promoted into an original-registry defect.')
    ref=receipt('outputs/INDEPENDENT_REFERENCE_INSPECTION.json')
    check('Independent reference inspected without fabrication',ref['fresh_sample_n']==48 and ref['nonblank_genuine_fresh_reference_n']==0 and e.human_adjudicator_final_label.eq('').all(),'outputs/INDEPENDENT_REFERENCE_INSPECTION.json; REGISTRY_COMPLETENESS_LIMITS.csv','Independent accuracy and H4 remain NOT_ESTABLISHED.')
    fm=read(ROOT/'figures/FIGURE_MANIFEST.csv');visual=receipt('figures/VISUAL_QA.json')
    check('Six figures with complete formats and actual visual inspection',fm.figure.nunique()==6 and len(fm)==18 and all(sha(ROOT/r.path)==r.sha256 for r in fm.itertuples()) and visual['pass_check'],'figures/FIGURE_MANIFEST.csv; figures/VISUAL_QA.json; PNG/PDF/SVG exports','Figure counts use explicit mixed units and display crosswalk.')
    claims=read(ROOT/'outputs/CLAIM_EVIDENCE_MATRIX.csv');check('Claim categories, evidence and prohibited overinterpretations',len(claims)>=15 and claims.prohibited_overinterpretations.ne('').all(),'PAKDD_EMPIRICAL_CLAIM_EVIDENCE_MATRIX.md; PAKDD_AUTHOR_RESULTS_HANDOFF.md','No substantive manuscript prose, significance, population accuracy or full registry certification.')
    tests=receipt('logs/TEST_EXECUTION_RECEIPT.json');check('All tests actually executed without skips/disabled assertions',tests['pass_check'] and all(x['skipped']==0 for x in tests['suites']),'logs/TEST_EXECUTION_RECEIPT.json; isolated legacy and extended final suites')
    repeated=read(ROOT/'outputs/FINAL_REPEATABILITY_ARTIFACTS.csv');repeat=receipt('outputs/FINAL_REPEATABILITY.json')
    check('Full fresh repeat covers final tables, paths, bootstrap and figures',repeat['pass_check'] and all(sha(ROOT/r.path)==r.after_sha256 for r in repeated.itertuples()),'outputs/FINAL_REPEATABILITY.json; outputs/FINAL_REPEATABILITY_ARTIFACTS.csv')
    scope=read(ROOT/'FINAL_SCOPE_CLOSEOUT.csv').set_index('question_id');check('Eight closeout questions answered with scope-specific statuses',len(scope)==9 and scope.loc['1','status']=='COMPLETE' and scope.loc['8','status']=='COMPLETE_WITH_DOCUMENTED_LIMITATIONS' and scope.loc['H4','status']=='NOT_ESTABLISHED','FINAL_SCOPE_CLOSEOUT.csv; FINAL_SCIENTIFIC_CLOSEOUT.md','Intended failure-analysis completion is separate from stronger benchmark claims.')
    save(pd.DataFrame(rows),'outputs/FINAL_COMPLETION_AUDIT.csv');ok=all(x['verified'] for x in rows)
    write('outputs/FINAL_COMPLETION_AUDIT.json',dict(at_utc=utc(),pass_check=ok,checks=len(rows),failed=[x['requirement'] for x in rows if not x['verified']],scope_status='COMPLETE_WITH_DOCUMENTED_LIMITATIONS' if ok else 'NOT_ESTABLISHED',scientific_scope='Evidence-grounded failure-analysis package; not universal registry validation; checksum verification separately required'))
    log('Final requirement verification '+str(ok));assert ok

if __name__=='__main__':main()
