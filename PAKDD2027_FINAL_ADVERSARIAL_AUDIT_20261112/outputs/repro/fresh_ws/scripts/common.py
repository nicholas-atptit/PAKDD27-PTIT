from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,sys
sys.dont_write_bytecode=True

ROOT=Path(__file__).resolve().parents[1]
CFG=json.loads((ROOT/'config/run_v1.json').read_text(encoding='utf-8'))
REPO=Path(CFG['repository']);SRC=Path(CFG['source_reconciliation']);HUM=Path(CFG['human_release']);HIST=Path(CFG['historical'])
CLOSE=HIST/'FINAL_CLOSEOUT_20261101T143506'
sys.path.insert(0,str(ROOT/'vendor'))
sys.path.insert(0,str(HUM/('vendor313' if sys.version_info[:2]==(3,13) else 'vendor')))
import pandas as pd
import numpy as np

def read(p):return pd.read_csv(p,dtype=str,keep_default_na=False)
def save(df,name):df.to_csv(ROOT/name,index=False,encoding='utf-8-sig')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def truth(v):return str(v).lower() in {'true','yes','1'}
def log(msg):print(utc()+' '+str(msg),flush=True)
def write(name,value):(ROOT/name).write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding='utf-8')
def q(n,rv=1):return f'reviewer{rv}_'+['Q1_qualifies_primary_shock_YES_NO_UNSURE','Q2_ontology_concept','Q3_issuer_is_focal_entity_YES_NO_UNSURE','Q4_instrument_is_listed_share_YES_NO_UNSURE','Q5_same_underlying_event_as_packet_id','Q6_notes'][n-1]

def manifest_check(root,path):
    missing=[];changed=[];n=0
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        digest,name=line.split(maxsplit=1);p=root/name.lstrip('*').removeprefix('./');n+=1
        if not p.is_file():missing.append(str(p))
        elif sha(p)!=digest:changed.append(str(p))
    return {'files':n,'missing':missing,'changed':changed,'pass':not missing and not changed}
