"""Export a supplied completed human workbook to a new intake; never fill decisions."""
import sys
sys.dont_write_bytecode=True
from common import *
from openpyxl import load_workbook
import argparse


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('workbook',type=Path)
    ap.add_argument('--intake-name',required=True)
    args=ap.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+',args.intake_name):raise ValueError('Use a simple unique intake name')
    wb=load_workbook(args.workbook,read_only=True,data_only=False)
    out=ROOT/'human_intakes'/args.intake_name
    out.mkdir(parents=True,exist_ok=False)
    for sheet,name in [('adjudication','PACKET_ADJUDICATIONS.csv'),('event_decisions','EVENT_REGISTRY_DECISIONS.csv'),('author_interpretations','AUTHOR_INTERPRETATIONS.csv')]:
        rows=list(wb[sheet].values)
        if any(isinstance(v,str) and v.startswith('=') for row in rows for v in row):raise ValueError('Formula cells are not accepted as human decisions')
        pd.DataFrame(rows[1:],columns=rows[0]).fillna('').to_csv(out/name,index=False,encoding='utf-8-sig')
    (out/'INTAKE_PROVENANCE.json').write_text(json.dumps({'supplied_workbook':str(args.workbook.resolve()),'sha256':sha(args.workbook),'exported_at_utc':utc(),'decisions_generated':False},indent=2),encoding='utf-8')
    print(json.dumps({'intake':str(out),'status':'EXPORTED_NOT_VALIDATED_OR_AUTHENTICATED'}))


if __name__=='__main__':main()
