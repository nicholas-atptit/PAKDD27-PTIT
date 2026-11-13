"""Reproduce the entire scoped final package in an additive unsealed copy."""
from common import *
from repeat_final import run,STEPS
import argparse,shutil,subprocess

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--finish-existing',action='store_true',help='For this active unsealed workspace after the analysis steps have already executed.');args=parser.parse_args()
    assert not (ROOT/'SHA256SUMS.txt').exists(),'Do not regenerate a sealed release; use a new additive copy.'
    if not args.finish_existing:
        for script in STEPS:log('Execute '+script);run(script,'pipeline_')
    for script in ['verify_e4_baseline.py','verify_preservation.py','build_author_handoff.py','run_validation.py','repeat_final.py','verify_preservation.py','build_author_handoff.py']:
        log('Finalize '+script);run(script,'pipeline_')
    # Intact upstream report tests generate engine diagnostics. Keep these separate
    # from the authoritative FINAL author handoff, without dropping any test output.
    target=ROOT/'outputs/engine_diagnostics';target.mkdir(exist_ok=True)
    for name in ['E4_FINAL_SCIENTIFIC_RESULTS.md','PAKDD_APPLIED_FINAL_EMPIRICAL_READINESS.md','CANONICALIZATION_REPAIR_REPORT.md']:
        p=ROOT/name
        if p.exists():
            assert p.resolve().is_relative_to(ROOT.resolve()) and target.resolve().is_relative_to(ROOT.resolve())
            shutil.move(str(p),str(target/name))
    run('audit_final_completion.py','pipeline_')
    # No covered log may remain open for writing while its checksum is sealed.
    result=subprocess.run([sys.executable,'-X','utf8',str(ROOT/'scripts/seal_release.py')],cwd=REPO,capture_output=True,text=True,encoding='utf-8')
    print(result.stdout,flush=True)
    if result.stderr:print(result.stderr,flush=True)
    assert result.returncode==0

if __name__=='__main__':main()
