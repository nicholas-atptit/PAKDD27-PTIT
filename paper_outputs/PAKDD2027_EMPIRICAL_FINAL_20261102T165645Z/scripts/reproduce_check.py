"""Regenerate current analysis and compare deterministic scientific artifacts."""
from common import *
import subprocess,os

ARTIFACTS=[
 'E4_CORRECTED_EVENT_REGISTRY.csv','E4_CORRECTED_CANONICAL_GROUPS.csv','E4_CORRECTED_EVENT_TIMELINE.csv',
 'E4_CORRECTED_PRICE_AND_REFERENCE_FLAGS.parquet','E4_CORRECTED_OUTCOME_COHORT.parquet','E4_EVENT_LEVEL_OUTCOMES.csv',
 'RECOVERED_DOCUMENT_REVIEW.csv','SOURCE_SUPPORTED_CORRECTIONS.csv','SOURCE_MISSING_RESIDUAL.csv','EVENT_CLASSIFICATION_RECONCILIATION.csv',
 'BASELINE_VS_E4_RESULTS.csv','E4_QC_DETECTION_RESULTS.csv','E4_QC_ABLATION_RESULTS.csv','E4_FALSE_EXCLUSION_ESTIMATES.csv',
 'E4_SURVIVAL_IDENTIFIABILITY.csv','E4_EVENT_LEVEL_IMPACT_ATTRIBUTION.csv','outputs/E4_PRICE_PATH_OBSERVATIONS.parquet',
 'outputs/E4_KM_CURVES.csv','outputs/E4_MARKET_RESULTS.csv','outputs/E4_SECURITY_CLUSTER_BOOTSTRAP.json',
 'outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv','outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv',
 'outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv','outputs/E4_OBSERVED_DISTINCT_OMITTED_EVENTS.csv',
 'outputs/E4_UNDERLYING_EVENT_MATCHED_EFFECTS.csv','outputs/E4_MATCHED_AND_COMPOSITION_SUMMARY.csv',
 'outputs/E4_LEGAL_PROCESS_CHRONOLOGY_TRACE.csv','outputs/E4_SOURCE_BACKED_EVENT_STAGE_CHRONOLOGY.csv',
 'outputs/E4_SOURCE_IDENTITY_PAIR_EVALUATION.csv','outputs/E4_HISTORICAL_BLANK_ID_REPAIR.csv',
 'outputs/HISTORICAL_BASELINE_CONSISTENCY.csv']

def run(script,label):
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
    with (ROOT/'logs'/('repeat_'+label+'.log')).open('w',encoding='utf-8') as f:
        result=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts'/script)],cwd=REPO,env=env,stdout=f,stderr=subprocess.STDOUT)
    assert result.returncode==0,(script,result.returncode)

def main():
    run('report_e4.py','initial_report')
    before={p:sha(ROOT/p) for p in ARTIFACTS}
    for script in ['assemble_evidence.py','run_e4.py','evaluate_e4.py','build_chronology.py','report_e4.py']:
        log('Repeatability: '+script);run(script,script[:-3])
    checks=[dict(path=p,before_sha256=v,after_sha256=sha(ROOT/p),pass_check=v==sha(ROOT/p)) for p,v in before.items()]
    save(pd.DataFrame(checks),'outputs/REPRODUCIBILITY_REPEAT_ARTIFACTS.csv')
    write('outputs/REPRODUCIBILITY_REPEAT_CHECK.json',dict(at_utc=utc(),artifacts=len(checks),pass_check=all(r['pass_check'] for r in checks),
        criterion='BYTE_IDENTICAL_DETERMINISTIC_TABLES_PATHS_KM_BOOTSTRAP_AND_EVALUATION; dynamic timestamps and release-status reports excluded',
        historical_aggregate_tolerance=1e-12,failed=[r['path'] for r in checks if not r['pass_check']]))
    log('Repeatability pass='+str(all(r['pass_check'] for r in checks)))
    assert all(r['pass_check'] for r in checks)

if __name__=='__main__':main()
