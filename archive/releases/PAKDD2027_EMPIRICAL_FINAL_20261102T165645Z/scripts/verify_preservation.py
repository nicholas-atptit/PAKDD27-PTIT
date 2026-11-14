from common import *
import platform,importlib.metadata

def main():
    d=read(ROOT/'evidence/INITIAL_PRESERVATION_MANIFEST.csv');missing=[];changed=[]
    for r in d.itertuples():
        p=Path(r.path)
        if not p.is_file():missing.append(str(p))
        elif sha(p)!=r.sha256:changed.append(str(p))
    receipt=dict(files=len(d),changed=changed,missing=missing,at_utc=utc(),pass_check=not changed and not missing)
    write('evidence/FINAL_PRESERVATION_VERIFICATION.json',receipt)
    from vdq import io
    frozen_check=manifest_check(io.REL,io.REL/'SHA256SUMS.txt')
    write('evidence/FROZEN_ORIGINAL_RELEASE_MANIFEST_CHECK.json',frozen_check)
    assert frozen_check['pass']
    import pyarrow
    packages={}
    for name in ['pandas','numpy','scipy','pytest','pypdf','Pillow','requests','beautifulsoup4','openpyxl','pypdfium2','matplotlib']:
        try:packages[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:packages[name]='NOT_INSTALLED_IN_CURRENT_IMPORT_PATH'
    packages['pyarrow']=pyarrow.__version__
    write('ENVIRONMENT_MANIFEST.json',dict(at_utc=utc(),python=sys.version,executable=sys.executable,platform=platform.platform(),packages=packages,
        arrow_module=str(pyarrow.__file__),vendor_paths=[str(ROOT/'vendor'),str(HUM/'vendor313')],
        network_capture_environment_receipt='evidence/acquisition/REQUESTS.jsonl; network commands executed via reviewed host environment',
        import_order_fix='Task-local vendor paths must precede pandas import so pandas sees the actual supported pyarrow version; no library safety patch was disabled.'))
    log(receipt)
    assert receipt['pass_check']

if __name__=='__main__':main()
