"""Run intact legacy and E4 suites in isolated processes, preserving originals.

Legacy suites reuse generic module names and are not safe to collect in one interpreter.
The source-reconciliation H4 adapter tests intentionally write receipts; run them in a
byte-copied additive test workspace, never in the immutable source release.
"""
from common import *
import subprocess,shutil,os,xml.etree.ElementTree as ET

def main():
    copy=ROOT/'legacy_validation/source_reconciliation'
    if not copy.exists():
        copy.parent.mkdir(exist_ok=True)
        assert copy.resolve().is_relative_to(ROOT.resolve())
        shutil.copytree(SRC,copy)
        save(pd.DataFrame([dict(original=str(p),copy=str(copy/p.relative_to(SRC)),sha256=sha(p)) for p in sorted(SRC.rglob('*')) if p.is_file()]),'evidence/LEGACY_TEST_COPY_INITIAL_SHA256.csv')
    (ROOT/'legacy_validation/SOURCE_TEST_COPY_NOTICE.md').write_text('This is an additive validation copy of the sealed source-reconciliation release. Intact H4 fail-closed tests write their ordinary validation receipts here. It is not a new authority or a changed historical release. The initial copied-byte manifest is in evidence/LEGACY_TEST_COPY_INITIAL_SHA256.csv. Original release bytes are separately verified after testing.\n',encoding='utf-8')
    suites=[('E4',ROOT/'tests'),('HISTORICAL',HIST/'tests'),('HUMAN_INTEGRATION',HUM/'tests'),('SOURCE_RECONCILIATION_COPY',copy/'tests')]
    env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1';env['PYTHONPATH']=str(HUM/'vendor313')+os.pathsep+env.get('PYTHONPATH','')
    results=[]
    for name,path in suites:
        output=ROOT/'logs'/f'pytest_{name}_isolated.log';junit=ROOT/'logs'/f'pytest_{name}_isolated.xml'
        command=[sys.executable,'-X','utf8','-m','pytest',str(path),'-q','-p','no:cacheprovider','--junitxml='+str(junit)]
        log('Executing intact suite '+name)
        with output.open('w',encoding='utf-8') as f:r=subprocess.run(command,cwd=REPO,env=env,stdout=f,stderr=subprocess.STDOUT)
        counts={'tests':0,'failures':0,'errors':0,'skipped':0}
        if junit.exists():
            root=ET.parse(junit).getroot()
            for suite in root.iter('testsuite'):
                for k in counts:counts[k]+=int(suite.attrib.get(k,0))
        results.append(dict(suite=name,exit_code=r.returncode,**counts,log=str(output.relative_to(ROOT)),junit=str(junit.relative_to(ROOT))))
    write('logs/TEST_EXECUTION_RECEIPT.json',dict(at_utc=utc(),suites=results,pass_check=all(r['exit_code']==0 and r['tests']>0 and r['failures']==0 and r['errors']==0 and r['skipped']==0 for r in results)))
    log(results)
    assert all(r['exit_code']==0 for r in results)

if __name__=='__main__':main()
