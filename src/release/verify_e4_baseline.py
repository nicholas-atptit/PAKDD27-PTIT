"""Read-only reconciliation of the sealed E4 authority against requested targets."""
from common import *
from final_analysis import E4,MAIN

def main():
    hashes=manifest_check(E4,E4/'SHA256SUMS.txt');tests=json.loads((E4/'logs/TEST_EXECUTION_RECEIPT.json').read_text());repeat=json.loads((E4/'outputs/REPRODUCIBILITY_REPEAT_CHECK.json').read_text());protected=json.loads((E4/'evidence/FINAL_PRESERVATION_VERIFICATION.json').read_text())
    results=read(E4/'BASELINE_VS_E4_RESULTS.csv').set_index('condition');r=results.loc[MAIN];s=results.loc['E4_STRICT_SOURCE_CONFIRMED']
    actual=dict(executed_tests=sum(x['tests'] for x in tests['suites']),reproduced_artifacts=repeat['artifacts'],protected_files=protected['files'],sealed_files=hashes['files'],outcomes=int(r['n']),securities=int(r['securities']),mrl_full_median=float(r['mrl_full_median']),strict_outcomes=int(s['n']),recovery100_identified=truth(r['km_rec_100_identifiable']),rmst100_identified=truth(r['rmst100_identifiable']))
    targets=dict(executed_tests=114,reproduced_artifacts=31,protected_files=2567,sealed_files=2991,outcomes=35,securities=28,mrl_full_median=-.17604090577063547,strict_outcomes=2,recovery100_identified=False,rmst100_identified=False)
    checks={k:bool(np.isclose(actual[k],v,atol=1e-12,rtol=0)) if isinstance(v,float) else actual[k]==v for k,v in targets.items()}
    ok=hashes['pass'] and tests['pass_check'] and repeat['pass_check'] and protected['pass_check'] and all(checks.values())
    write('evidence/SEALED_E4_RECONCILIATION.json',dict(at_utc=utc(),status='COMPLETE' if ok else 'NOT_ESTABLISHED',pass_check=ok,actual=actual,reconciliation_targets=targets,checks=checks,manifest_sha256=sha(E4/'SHA256SUMS.txt'),manifest_verification=hashes,authority=str(E4),authority_mutated=False))
    log('Sealed E4 reconciled: '+str(actual));assert ok

if __name__=='__main__':main()
