"""Read-only lineage helpers for SOURCE-ONTOLOGY-1.0.0."""
from pathlib import Path
import csv
import hashlib
import json
import re
from datetime import datetime, timezone
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'config/run_v1.json').read_text(encoding='utf-8'))
REPO = Path(CONFIG['repository'])
OLD = Path(CONFIG['prior_release'])
HIST = REPO / 'paper_outputs/PAKDD2027_DATA_VALIDITY_EXPERIMENTS_20261101T104910'
CLOSE = HIST / 'FINAL_CLOSEOUT_20261101T143506'
QSUFFIX = ['Q1_qualifies_primary_shock_YES_NO_UNSURE','Q2_ontology_concept',
           'Q3_issuer_is_focal_entity_YES_NO_UNSURE','Q4_instrument_is_listed_share_YES_NO_UNSURE',
           'Q5_same_underlying_event_as_packet_id','Q6_notes']

def q(n,rv=1): return f'reviewer{rv}_{QSUFFIX[n-1]}'
def read(p): return pd.read_csv(p,dtype=str,keep_default_na=False)
def save(d,name): d.to_csv(ROOT/name,index=False,encoding='utf-8-sig')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def utc(): return datetime.now(timezone.utc).isoformat()
def links(s):
    if s.strip().upper() in {'','NONE','NO','N/A'}: return set()
    return {t for t in re.split(r'[;,\s]+',s) if t}
def truth(s): return str(s).lower() in {'true','yes','1'}

def graph(nodes,edges):
    parent={n:n for n in nodes}
    def find(n):
        while parent[n]!=n:
            parent[n]=parent[parent[n]];n=parent[n]
        return n
    for a,b in edges:
        if a not in parent or b not in parent: raise ValueError('unknown graph node')
        x,y=find(a),find(b);parent[max(x,y)]=min(x,y)
    return {n:find(n) for n in nodes}

def actual_canonical_relation(a,b):
    """An excluded/missing canonical identity is unknown, never a shared cluster."""
    if not a or not b: return 'NOT_APPLICABLE_CANONICAL_ID_MISSING'
    return 'SAME' if a==b else 'DIFFERENT'
