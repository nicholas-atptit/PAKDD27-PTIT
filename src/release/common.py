"""Shared workspace helpers.

Path resolution is environment-driven so the same code runs (a) in the original
Windows development tree and (b) inside the reproduction container, without
editing frozen research code. Nothing else in this module differs from the
release version.

Environment variables (all optional; the container sets them):
  VDQ_WORKSPACE        analysis workspace root (config/, inputs/, evidence/, outputs/)
  VDQ_REPOSITORY       upstream research repository root
  VDQ_SOURCE_ONTOLOGY  source/ontology reconciliation tree
  VDQ_HUMAN_RELEASE    human-label integration tree
  VDQ_HISTORICAL       historical data-validity experiments tree
  VDQ_HUMAN_WORKBOOK   path to the reviewed label workbook
  VDQ_VENDOR_DIRS      os.pathsep-separated vendored site dirs (legacy Windows runs only)
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,re,sys
sys.dont_write_bytecode=True

_E=os.environ


class _PortablePath(type(Path())):
    """A Path whose `/` operator understands Windows separators recorded in data.

    The frozen releases record relative paths as `evidence\\acquisition\\x.pdf`. Those
    strings are *data*, and they must keep their bytes; only the join has to be
    portable. Normalising here keeps every `ROOT / record['path']` call site unchanged
    and leaves the recorded values untouched.
    """

    def __truediv__(self, key):
        try:
            key = str(key).replace('\\', '/')
        except Exception:
            pass
        return super().__truediv__(key)


ROOT=_PortablePath(_E.get('VDQ_WORKSPACE') or Path(__file__).resolve().parents[1])
CFG=json.loads((ROOT/'config/run_v1.json').read_text(encoding='utf-8'))


def _p(env_key,cfg_key):
    raw=_E.get(env_key) or CFG.get(cfg_key) or ''
    return _PortablePath(raw) if raw else _PortablePath(ROOT/'__unmounted__'/env_key.lower())


REPO=_p('VDQ_REPOSITORY','repository')
SRC=_p('VDQ_SOURCE_ONTOLOGY','source_reconciliation')
HUM=_p('VDQ_HUMAN_RELEASE','human_release')
HIST=_p('VDQ_HISTORICAL','historical')
CLOSE=HIST/'FINAL_CLOSEOUT_20261101T143506'
BASELINE_E4=_p('VDQ_BASELINE_E4','baseline_e4')
HUMAN_WORKBOOK=_PortablePath(_E.get('VDQ_HUMAN_WORKBOOK') or CFG.get('human_workbook') or ROOT/'inputs/label.xlsx')

# The Windows release needed a task-local Arrow vendor ahead of pandas. In the container
# pyarrow is a pinned wheel on the normal path, so these inserts only apply when the
# directories actually exist (legacy runs, never silently shadowing a pinned wheel).
for _d in [ROOT/'vendor',HUM/('vendor313' if sys.version_info[:2]==(3,13) else 'vendor'),
           *[Path(x) for x in _E.get('VDQ_VENDOR_DIRS','').split(os.pathsep) if x.strip()]]:
    if _d.is_dir():sys.path.insert(0,str(_d))

import pandas as pd
import numpy as np

def read(p):return pd.read_csv(p,dtype=str,keep_default_na=False)
def save(df,name):
    p=Path(name);p=p if p.is_absolute() else ROOT/p
    p.parent.mkdir(parents=True,exist_ok=True)
    df.to_csv(p,index=False,encoding='utf-8-sig')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
def utc():return datetime.now(timezone.utc).isoformat()
def truth(v):return str(v).lower() in {'true','yes','1'}
def log(msg):print(utc()+' '+str(msg),flush=True)
def write(name,value):
    p=Path(name);p=p if p.is_absolute() else ROOT/p
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding='utf-8')
def q(n,rv=1):return f'reviewer{rv}_'+['Q1_qualifies_primary_shock_YES_NO_UNSURE','Q2_ontology_concept','Q3_issuer_is_focal_entity_YES_NO_UNSURE','Q4_instrument_is_listed_share_YES_NO_UNSURE','Q5_same_underlying_event_as_packet_id','Q6_notes'][n-1]

def manifest_check(root,path):
    missing=[];changed=[];n=0
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        digest,name=line.split(maxsplit=1);p=root/name.lstrip('*').removeprefix('./');n+=1
        if not p.is_file():missing.append(str(p))
        elif sha(p)!=digest:changed.append(str(p))
    return {'files':n,'missing':missing,'changed':changed,'pass':not missing and not changed}
