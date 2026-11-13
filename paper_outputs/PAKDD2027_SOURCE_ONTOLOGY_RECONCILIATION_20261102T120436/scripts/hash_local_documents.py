"""Content-hash census avoids relying on filenames to find original evidence."""
import sys
sys.dont_write_bytecode=True
from common import *


def main():
    rows=[]
    for r in read(ROOT/'evidence/LOCAL_DOCUMENT_LOCATOR_INDEX.csv').itertuples():
        p=Path(r.path)
        item={'path':r.path,'filename':r.filename,'bytes_at_locator_scan':r.bytes,'sha256':'','status':''}
        try:
            item.update(sha256=sha(p),status='HASHED_READ_ONLY',bytes_now=p.stat().st_size)
        except (OSError,PermissionError) as e:item['status']=type(e).__name__
        rows.append(item)
    d=pd.DataFrame(rows).fillna('');save(d,'evidence/LOCAL_DOCUMENT_HASH_CENSUS.csv')
    inv=read(ROOT/'DOCUMENT_EVIDENCE_INVENTORY.csv')
    targets=[]
    for r in inv.itertuples():
        h=r.expected_sha256 or (r.sha256 if r.artifact_kind in ['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'] else '')
        if h:targets.append({'packet_id':r.packet_id,'expected_or_recovered_document_sha256':h,'match_basis':'ORIGINAL_ATTACHMENT_INDEX_HASH' if r.expected_sha256 else 'RETRIEVED_ORIGINAL_DOCUMENT_HASH'})
    t=pd.DataFrame(targets).drop_duplicates()
    matches=t.merge(d,left_on='expected_or_recovered_document_sha256',right_on='sha256',how='inner')
    save(matches,'evidence/LOCAL_HASH_MATCHES_TO_RELEVANT_DOCUMENTS.csv')
    result={'local_files_enumerated':len(d),'local_bytes_at_scan':int(pd.to_numeric(d.bytes_at_locator_scan).sum()),
            'local_files_hashed':int(d.status.eq('HASHED_READ_ONLY').sum()),'unreadable_or_missing':int(d.status.ne('HASHED_READ_ONLY').sum()),
            'relevant_hash_matches':len(matches),'filename_independent':True,'files_modified':False}
    (ROOT/'evidence/LOCAL_HASH_CENSUS_SUMMARY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result))


if __name__=='__main__':main()
