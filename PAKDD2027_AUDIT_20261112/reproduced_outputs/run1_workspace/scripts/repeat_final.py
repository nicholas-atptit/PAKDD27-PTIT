"""Execute a fresh full analysis and hash all deterministic final evidence/figures."""
from common import *
import subprocess,os

STEPS=['assemble_evidence.py','run_e4.py','evaluate_e4.py','build_chronology.py','final_analysis.py','build_failure_evidence.py','make_final_figures.py']
ARTIFACTS=['FINAL_EVENT_REGISTRY.csv','FINAL_EVENT_TIMELINE.csv','FINAL_ANALYTICAL_COHORT.parquet','FINAL_EVENT_LEVEL_OUTCOMES.csv','SOURCE_TO_EVENT_LINEAGE.csv','FINAL_CORRECTION_LEDGER.csv','BASELINE_VS_FINAL.csv','MATCHED_EVENT_COMPARISON.csv','COMMON_SUPPORT_ANALYSIS.csv','QC_FAILURE_MODE_EVIDENCE.csv','FINAL_QC_ABLATIONS.csv','SURVIVAL_SUPPORT_AND_IDENTIFIABILITY.csv','REGISTRY_COMPLETENESS_LIMITS.csv','SOURCE_MISSING_EXPOSURE_AND_PRIORITY.csv','RECOVERED_DOCUMENT_REVIEW.csv','E4_FALSE_EXCLUSION_ESTIMATES.csv','outputs/HISTORICAL_PATH_RECONSTRUCTION_CHECK.csv','outputs/B0_RECONSTRUCTED_PATHS.parquet','outputs/E4_PRICE_PATH_OBSERVATIONS.parquet','outputs/COMMON_SUPPORT_SUMMARY.csv','outputs/MATCHED_COMPARISON_SUMMARY.csv','outputs/PAIRED_SECURITY_BOOTSTRAP.json','outputs/SURVIVAL_CLUSTER_BOOTSTRAP.json','outputs/FINAL_KM_CURVES.csv','outputs/HEADLINE_ESTIMAND_DECISION.json','outputs/ABLATION_MATCHED_PATH_DETAILS.csv','outputs/FAILURE_CASE_LEDGER.csv','outputs/CONDITIONAL_MISSING_SOURCE_BOUNDARY_EXPOSURE.csv','outputs/FAMILY_DISPLAY_CROSSWALK.csv','outputs/COHORT_COMPOSITION.csv','outputs/E4_FRESH_INDEPENDENT_SAMPLE.csv','outputs/E4_PROBABILITY_SAMPLE_REASSESSMENT_176.csv','outputs/E4_NONPROBABILITY_TRACING_REVIEW.csv','figures/FIGURE_MANIFEST.csv']

def run(script,prefix):
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
    path=ROOT/'logs'/(prefix+script[:-3]+'.log')
    with path.open('w',encoding='utf-8') as f:r=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts'/script)],cwd=REPO,env=env,stdout=f,stderr=subprocess.STDOUT)
    assert r.returncode==0,(script,r.returncode,str(path))

def main():
    # Intact legacy report tests enrich the review CSV with diagnostic-only columns.
    # Restore the versioned source-annotation schema before the analysis checkpoint;
    # implemented roles remain in the separately checked final lineage table.
    run('assemble_evidence.py','checkpoint_')
    figures=read(ROOT/'figures/FIGURE_MANIFEST.csv');artifacts=sorted(set(ARTIFACTS+list(figures.path)+list(figures.data_path)))
    before={p:sha(ROOT/p) for p in artifacts}
    for script in STEPS:log('Fresh repeat: '+script);run(script,'repeat_final_')
    checks=[dict(path=p,before_sha256=d,after_sha256=sha(ROOT/p),pass_check=d==sha(ROOT/p)) for p,d in before.items()]
    save(pd.DataFrame(checks),'outputs/FINAL_REPEATABILITY_ARTIFACTS.csv')
    write('outputs/FINAL_REPEATABILITY.json',dict(at_utc=utc(),artifacts=len(checks),pass_check=all(x['pass_check'] for x in checks),failed=[x['path'] for x in checks if not x['pass_check']],criterion='BYTE_IDENTICAL_FINAL_DATA_MATCHED_COMMON_SUPPORT_RISKSETS_ABLATIONS_BOOTSTRAPS_AND_6FIGURES_ALL_FORMATS; dynamic receipts and status documents excluded',source_schema_checkpoint='Versioned source annotations reassembled after intact legacy-report tests; diagnostic enrichment is separately archived, final implemented source-to-event roles remain checked',numerical_tolerance_for_historical_path_reconstruction=1e-12,script_sha256={s:sha(ROOT/'scripts'/s) for s in STEPS}))
    log('Final fresh repeat pass='+str(all(x['pass_check'] for x in checks)));assert all(x['pass_check'] for x in checks)

if __name__=='__main__':main()
