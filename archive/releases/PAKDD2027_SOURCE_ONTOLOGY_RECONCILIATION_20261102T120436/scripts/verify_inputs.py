"""Read-only verification of prior releases and source inputs; no repair."""
import sys
sys.dont_write_bytecode=True
from common import *


def verify_manifest(root,manifest):
    missing=[];changed=[];checked=0
    for line in manifest.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        digest,name=line.split(maxsplit=1)
        name=name.lstrip('*').removeprefix('./')
        p=root/name;checked+=1
        if not p.is_file():missing.append(name)
        elif sha(p)!=digest:changed.append(name)
    return {'checked':checked,'missing':missing,'changed':changed,'pass':not missing and not changed}


def main():
    prior=verify_manifest(OLD,OLD/'SHA256SUMS.txt')
    source=read(ROOT/'evidence/ORIGINAL_INPUT_HASHES.csv')
    errors=[]
    for r in source.itertuples():
        if not Path(r.path).is_file() or sha(Path(r.path))!=r.sha256:errors.append(r.path)
    frozen={ext:sha(ROOT/'inputs'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext))==sha(REPO/'paper_outputs/asean_event_recovery_v7_census_closure'/('PRIMARY_SHOCK_SEMANTIC_POLICY_V7.'+ext)) for ext in ['md','yaml']}
    result={'verified_at_utc':utc(),'prior_release':prior,'original_source_inputs_checked':len(source),
            'original_source_input_errors':errors,'frozen_policy_exact_byte_matches':frozen,
            'status':'PASS' if prior['pass'] and not errors and all(frozen.values()) else 'FAIL'}
    (ROOT/'outputs/PROTECTED_INPUT_INTEGRITY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))
    return 0 if result['status']=='PASS' else 1


if __name__=='__main__':sys.exit(main())
