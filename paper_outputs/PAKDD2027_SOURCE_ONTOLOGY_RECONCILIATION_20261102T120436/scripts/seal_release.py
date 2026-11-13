"""Seal additive release bytes without modifying original releases or inputs."""
import sys
sys.dont_write_bytecode=True
from common import *
import zipfile


def files():
    return sorted(p for p in ROOT.rglob('*') if p.is_file() and '__pycache__' not in p.parts)


def main():
    source=[]
    for folder in ['scripts','tests','config','contracts']:
        for p in sorted((ROOT/folder).rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts:source.append(p)
    manifest=pd.DataFrame([{'version':'SOURCE-ONTOLOGY-1.0.0','path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in source])
    save(manifest,'SOURCE_VERSION_MANIFEST.csv')
    with zipfile.ZipFile(ROOT/'source_v1.0.0.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in source:z.write(p,p.relative_to(ROOT).as_posix())
        z.write(ROOT/'SOURCE_VERSION_MANIFEST.csv','SOURCE_VERSION_MANIFEST.csv')
    excluded={'SHA256SUMS.txt','SHA256_VERIFICATION.json'}
    sealed=[p for p in files() if p.name not in excluded]
    lines=[sha(p)+' *./'+p.relative_to(ROOT).as_posix() for p in sealed]
    (ROOT/'SHA256SUMS.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    from verify_inputs import verify_manifest
    receipt=verify_manifest(ROOT,ROOT/'SHA256SUMS.txt')
    receipt.update(verified_at_utc=utc(),scope='All release files except root checksum manifest and its verification receipt; no self-reference',manifest_sha256=sha(ROOT/'SHA256SUMS.txt'))
    (ROOT/'SHA256_VERIFICATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps(receipt))
    return 0 if receipt['pass'] else 1


if __name__=='__main__':sys.exit(main())
