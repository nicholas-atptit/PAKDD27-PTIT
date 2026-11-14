"""Seal all bytes and independently verify exact membership and hashes.

Only the self-referential root manifest and its verification receipt are excluded.
"""
from common import *
import argparse

EXCLUDED={'SHA256SUMS.txt','SEAL_VERIFICATION.json'}

def inventory():
    return {p.relative_to(ROOT).as_posix():p for p in sorted(ROOT.rglob('*')) if p.is_file() and p.relative_to(ROOT).as_posix() not in EXCLUDED}

def verify():
    manifest=ROOT/'SHA256SUMS.txt';expected={}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        assert re.fullmatch('[0-9a-f]{64}',digest) and name not in expected
        p=(ROOT/name).resolve();assert p.is_relative_to(ROOT.resolve()) and name not in EXCLUDED
        expected[name]=digest
    actual=inventory();missing=sorted(set(expected)-set(actual));extra=sorted(set(actual)-set(expected))
    changed=[name for name in sorted(set(expected)&set(actual)) if sha(actual[name])!=expected[name]]
    ok=not missing and not extra and not changed
    receipt=dict(verified_at_utc=utc(),status='PASS' if ok else 'FAIL',pass_check=ok,manifest_sha256=sha(manifest),
        covered_files=len(expected),covered_bytes=sum(p.stat().st_size for p in actual.values()),missing=missing,unexpected=extra,changed=changed,
        exclusions=sorted(EXCLUDED),coverage='All files recursively including source bytes, rendered pages, vendors, logs and nested legacy-copy manifests. Only receipt and manifest self-reference are excluded.',
        preservation_receipt_sha256=sha(ROOT/'evidence/FINAL_PRESERVATION_VERIFICATION.json'),requirements_receipt_sha256=sha(ROOT/'outputs/FINAL_COMPLETION_AUDIT.json'),
        repeat_receipt_sha256=sha(ROOT/'outputs/FINAL_REPEATABILITY.json'),test_receipt_sha256=sha(ROOT/'logs/TEST_EXECUTION_RECEIPT.json'))
    write('SEAL_VERIFICATION.json',receipt);log(receipt)
    assert ok,'Release checksum or membership mismatch'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--verify',action='store_true');args=parser.parse_args()
    if not args.verify:
        assert not (ROOT/'SHA256SUMS.txt').exists(),'Seal exists; use --verify. Reproduction must use a separate additive copy.'
        for p in ['outputs/FINAL_COMPLETION_AUDIT.json','outputs/FINAL_REPEATABILITY.json','logs/TEST_EXECUTION_RECEIPT.json','evidence/FINAL_PRESERVATION_VERIFICATION.json']:
            assert json.loads((ROOT/p).read_text())['pass_check'],p
        scope=read(ROOT/'FINAL_SCOPE_CLOSEOUT.csv').set_index('question_id')
        assert scope.loc['1','status']=='COMPLETE' and scope.loc['8','status']=='COMPLETE_WITH_DOCUMENTED_LIMITATIONS'
        files=inventory();assert len(files)>0
        (ROOT/'SHA256SUMS.txt').write_text(''.join(sha(p)+'  '+name+'\n' for name,p in files.items()),encoding='utf-8')
    verify()

if __name__=='__main__':main()
