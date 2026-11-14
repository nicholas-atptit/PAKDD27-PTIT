"""Cross-file deliverable, contract, source identity and link checks."""
import sys
sys.dont_write_bytecode=True
from common import *
from urllib.parse import unquote,urlparse
from bs4 import BeautifulSoup
from openpyxl import load_workbook

REQUIRED=['ONTOLOGY_CONSISTENCY_AUDIT.md','DOCUMENT_EVIDENCE_INVENTORY.csv','MANUAL_SOURCE_ACQUISITION_QUEUE.csv',
          'PRIORITIZED_FINAL_ADJUDICATION.xlsx','DUPLICATE_GRAPH_VALIDATION.md','REVISED_EVALUATION_PROTOCOL.md',
          'H4_RERUN_READINESS.md','FINAL_DEPENDENCY_AND_ACCEPTANCE_REPORT.md']


def main():
    checks=[]
    def check(name,value):checks.append({'check':name,'pass':bool(value)})
    for f in REQUIRED:check('Required deliverable: '+f,(ROOT/f).is_file() and (ROOT/f).stat().st_size>0)
    from h4_contract import FINAL_FIELDS
    wb=load_workbook(ROOT/'PRIORITIZED_FINAL_ADJUDICATION.xlsx',read_only=True,data_only=False)
    rows=list(wb['adjudication'].values);d=pd.DataFrame(rows[1:],columns=rows[0]).fillna('')
    csv=read(ROOT/'contracts/FINAL_PACKET_ADJUDICATIONS_TEMPLATE.csv')
    check('Workbook and packet CSV have same IDs/order',d.packet_id.tolist()==csv.packet_id.tolist())
    check('Every final packet field blank in workbook and CSV',d[FINAL_FIELDS].eq('').all().all() and csv[FINAL_FIELDS].eq('').all().all())
    check('No completed empirical H4 output directory',(ROOT/'future_runs').exists() is False)
    v=read(ROOT/'config/verified_html_documents.csv')
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    for r in v.itertuples():
        item=inv[(inv.packet_id==r.packet_id)&(inv.sha256==r.sha256)&inv.artifact_kind.eq('OFFICIAL_ISSUER_HTML_DOCUMENT')]
        check(r.packet_id+': unique verified issuer HTML binding',len(item)==1)
        if len(item):
            text=BeautifulSoup(Path(item.iloc[0].path).read_text(encoding='utf-8'),'html.parser').get_text(' ',strip=True)
            check(r.packet_id+': exact issuer, date and named transaction/person',all(marker in text for marker in [r.identity_marker,r.date_marker,r.issuer_marker]))
    for r in read(ROOT/'config/H4_FROZEN_INPUT_CHECKSUMS.csv').itertuples():check('Frozen H4 input '+r.input,sha(REPO/r.path)==r.sha256)
    for f in ROOT.glob('*.md'):
        # Relative Markdown destinations; URLs/code examples are not file links.
        for dest in re.findall(r'\]\(([^)]+)\)',f.read_text(encoding='utf-8')):
            if urlparse(dest).scheme or dest.startswith('#'):continue
            target=unquote(dest.split('#',1)[0])
            check(f.name+' relative link '+target,(f.parent/target).is_file())
    receipt={'status':'PASS' if all(r['pass'] for r in checks) else 'FAIL','checks':len(checks),
             'failed':[r['check'] for r in checks if not r['pass']],'details':checks}
    (ROOT/'outputs/DELIVERABLE_CONSISTENCY_VERIFICATION.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in receipt.items() if k!='details'}))
    return 0 if receipt['status']=='PASS' else 1


if __name__=='__main__':sys.exit(main())
