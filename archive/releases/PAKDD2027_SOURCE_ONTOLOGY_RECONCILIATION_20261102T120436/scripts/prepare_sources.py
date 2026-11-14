"""Inventory local official captures and attachment references; no semantic assignments."""
import sys
sys.dont_write_bytecode=True
from common import *
import html
import os
from urllib.parse import urlparse


def main():
    allz=read(ROOT/'inputs/HUMAN_AI_LABEL_COMPARISON.csv')
    pending=read(ROOT/'inputs/HUMAN_ADJUDICATION_REQUIRED.csv')
    fnids=set(read(CLOSE/'outputs/FALSE_NEGATIVE_LEDGER.csv').eval_id)
    scope=allz[allz.packet_id.isin(pending.packet_id)|allz.reviewer_notes_claim_document_read.eq('True')|
               (allz.set.eq('HELDOUT_176')&allz.record_id.isin(fnids))|allz.set.eq('FN_TRACED_FIRST_DISCLOSURE')].copy()
    save(scope,'evidence/SOURCE_RECOVERY_SCOPE.csv')
    rawvn=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32/P2_A32_VN_RAW_SOURCE_REGISTRY.csv')
    attvn=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32/P2_A32_ATTACHMENT_TEXT_EXTRACTION_AUDIT.csv')
    textvn=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32/P2_A32_FULL_DOCUMENT_TEXT_REGISTRY.csv')
    pop=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32b/AUDITED_A32B_PRIMARY_REGISTRY.csv').set_index('event_id_v9')
    urls=[];rows=[];urlrows=[];hashes=[]
    # Inventory actual local PDF/Office/text artifacts by name/hash locator.
    local_files=[]
    skip={'.git','node_modules','vendor','vendor313','.venv','__pycache__'}
    for base,dirs,files in os.walk(REPO):
        dirs[:]=[d for d in dirs if d not in skip and not (Path(base)/d).resolve().is_relative_to(ROOT)]
        for name in files:
            if Path(name).suffix.lower() in {'.pdf','.doc','.docx','.xls','.xlsx'}:
                local_files.append(Path(base)/name)
    for ext in ['*.pdf','*.doc','*.docx']:
        local_files.extend(Path(r'C:\Users\luong\Downloads').rglob(ext))
    byname={}
    for p in local_files: byname.setdefault(p.name.lower(),[]).append(p)
    save(pd.DataFrame([{'path':str(p),'filename':p.name,'bytes':p.stat().st_size} for p in local_files if p.exists()]),'evidence/LOCAL_DOCUMENT_LOCATOR_INDEX.csv')
    def add_url(pid,url,kind,provenance):
        if url.startswith('https://'):
            urlrows.append({'packet_id':pid,'url':url,'kind':kind,'url_provenance':provenance})
    for r in scope.to_dict('records'):
        pid=r['packet_id'];eid=r['event_id'];src=r['local_source_file']
        if src:
            f=REPO/src
            rows.append({'packet_id':pid,'event_id':eid,'artifact_kind':'OFFICIAL_METADATA_CAPTURE','path':str(f),
                         'sha256':sha(f) if f.exists() else '', 'expected_sha256':'', 'exists':f.exists(),
                         'source_url':r['source_url'],'status':'LOCAL_BYTES_VERIFIED' if f.exists() else 'MISSING_LOCAL_CAPTURE',
                         'document_identity_status':'METADATA_NOT_UNDERLYING_DOCUMENT','evidence_scope':'title/summary/attachment names'})
        add_url(pid,r['source_url'],'ORIGINAL_DISCLOSURE_LOCATOR','prior official capture')
        rid=''
        match=re.search(r'/(\d+)(?:\?.*)?$',r['source_url']) if 'hsx.vn' in r['source_url'] else None
        if match: rid=match.group(1)
        elif r['market']=='Vietnam':
            prov=read(REPO/'paper_outputs/paper2_primary_shock_recovery_a32b/P2_A32B_VN_330_PRIMARY_PROVENANCE.csv')
            rr=prov[prov.candidate_event_id.eq(eid)]
            if len(rr): rid=rr.iloc[0].record_id
        if rid:
            add_url(pid,f'https://api.hsx.vn/n/api/v1/1/news/{rid}','OFFICIAL_DETAIL_API','route documented in preserved A3 source registry; record id from capture')
            add_url(pid,f'https://api.hsx.vn/m/api/v1/1/mediafiles/1/{rid}?pageIndex=1&pageSize=100','OFFICIAL_MEDIA_API','route documented in preserved A3 acquisition source; record id from capture')
        rv=rawvn[rawvn.record_id.eq(rid)] if rid else rawvn.iloc[:0]
        if not len(rv) and r['market']=='Vietnam':
            title=html.unescape(r['official_title_verbatim']).strip()
            rv=rawvn[(rawvn.ticker==r['ticker'])&rawvn.raw_title.map(lambda t:html.unescape(t).strip()).eq(title)&rawvn.publication_timestamp.str[:10].eq(r['date'])]
        for v in rv.itertuples():
            refs=attvn[attvn.record_id.eq(v.record_id)]
            for a in refs.itertuples():
                candidates=[REPO/'paper_outputs/paper2_primary_shock_recovery_a3'/a.document_local_path,
                            REPO/'paper_outputs/paper2_primary_shock_recovery_a31'/a.document_local_path]
                candidates+=byname.get(Path(a.document_local_path).name.lower(),[])
                candidates+=byname.get(a.raw_attachment_filename.lower(),[])
                valid=[]
                for f in dict.fromkeys(candidates):
                    if f.is_file() and sha(f)==a.document_sha256: valid.append(f)
                add_url(pid,a.raw_attachment_url,'OFFICIAL_ATTACHMENT','A32 attachment record '+v.record_id)
                rows.append({'packet_id':pid,'event_id':eid,'artifact_kind':'OFFICIAL_ATTACHMENT_REFERENCE','path':str(valid[0]) if valid else str(candidates[0]),
                             'sha256':a.document_sha256 if valid else '', 'expected_sha256':a.document_sha256,'exists':bool(valid),
                             'source_url':a.raw_attachment_url,'status':'LOCAL_DOCUMENT_HASH_MATCHED' if valid else 'REFERENCED_DOCUMENT_BYTES_NOT_FOUND',
                             'document_identity_status':'SHA256_MATCH_TO_OFFICIAL_ATTACHMENT_INDEX' if valid else 'METADATA_REFERENCE_ONLY',
                             'evidence_scope':a.raw_attachment_filename})
            tx=textvn[textvn.record_id.eq(v.record_id)]
            if len(tx) and tx.iloc[0].full_text_vi:
                t=tx.iloc[0];f=ROOT/'evidence/text'/f'LOCAL_DERIVATIVE_{v.record_id}.txt'
                f.write_text(t.full_text_vi,encoding='utf-8')
                rows.append({'packet_id':pid,'event_id':eid,'artifact_kind':'HISTORICAL_DOCUMENT_TEXT_DERIVATIVE','path':str(f),
                             'sha256':sha(f),'expected_sha256':t.full_text_sha256,'exists':True,'source_url':v.raw_attachment_url,
                             'status':'TEXT_DERIVATIVE_ONLY_ORIGINAL_BYTES_REQUIRE_RECOVERY','document_identity_status':'NOT_AUTHENTICATED_WITHOUT_ORIGINAL_BYTES',
                             'evidence_scope':'Historical extracted text; no new human classification'})
        if not src and not len(rv):
            rows.append({'packet_id':pid,'event_id':eid,'artifact_kind':'SOURCE_ABSENCE_RECORD','path':'','sha256':'','expected_sha256':'',
                         'exists':False,'source_url':r['source_url'],'status':'NO_LOCAL_OFFICIAL_CAPTURE_OR_DOCUMENT',
                         'document_identity_status':'UNVERIFIED_SEALED_HEADLINE_ONLY','evidence_scope':r['official_title_verbatim']})
        # Capture actual raw IDX attachment URLs, not only filenames.
        if src and r['market']=='Indonesia':
            data=json.loads((REPO/src).read_text(encoding='utf-8'))
            for raw in data.get('records') or []:
                if raw.get('title')==r['official_title_verbatim'] and str(raw.get('published_at_exchange_local','')).startswith(r['date']):
                    for a in (raw.get('raw') or {}).get('Attachments') or []:
                        if isinstance(a,dict):
                            for key in ['FullSavePath','Path','url','URL']:
                                u=str(a.get(key) or '')
                                if u.startswith('/'):u='https://www.idx.co.id'+u
                                add_url(pid,u,'OFFICIAL_ATTACHMENT','matched IDX raw record attachment '+str(a.get('OriginalFilename','')))
    # Matched official issuer sources discovered by ordinary public web search.
    supplements=[
      ('HA-0034','https://staticxl.ext.xlaxiata.co.id/s3fs-public/media/documents/Joint%20Press%20Release%20Merger%20Eng%20%2811%20Des%202024%29.pdf','Issuer joint press release dated 11 December 2024'),
      ('HA-0034','https://axiata.listedcompany.com/newsroom/Axiata_Group_Berhad_-_Proposed_Merger.pdf','Parent issuer formal proposed-merger announcement'),
      ('HA-0099','https://klccp.listedcompany.com/newsroom/PressRelease_ProposedAcquisition_26012024_20240126.pdf','Issuer official press release dated 26 January 2024'),
      ('HA-0086','https://www.gulf.co.th/en/newsroom/news-and-activities/461/gulf-s-credit-rating-upgraded-to-aa-by-tris-reflecting-financial-strength-post-intuch','Issuer official 1 April 2025 corporate and debenture rating announcement'),
    ]
    for pid,u,why in supplements: add_url(pid,u,'OFFICIAL_ISSUER_DOCUMENT',why)
    extra_sources=ROOT/'config/additional_public_sources.csv'
    if extra_sources.is_file():
        for r in read(extra_sources).itertuples():add_url(r.packet_id,r.url,r.kind,r.url_provenance)
    loc=pd.DataFrame(rows)
    save(loc,'evidence/LOCAL_DOCUMENT_EVIDENCE_INVENTORY.csv')
    ur=pd.DataFrame(urlrows).drop_duplicates(['packet_id','url'])
    save(ur,'evidence/SOURCE_URL_QUEUE.csv')
    sourcefiles={REPO/'paper_outputs/paper2_primary_shock_recovery_a32'/n for n in ['P2_A32_VN_RAW_SOURCE_REGISTRY.csv','P2_A32_ATTACHMENT_TEXT_EXTRACTION_AUDIT.csv','P2_A32_FULL_DOCUMENT_TEXT_REGISTRY.csv']}
    sourcefiles|={Path(p) for p in loc.path if p and Path(p).is_file() and not Path(p).is_relative_to(ROOT)}
    sourcefiles|={OLD/'SHA256SUMS.txt',OLD/'SHA256_VERIFICATION.json'}
    save(pd.DataFrame([{'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(sourcefiles)]),'evidence/ORIGINAL_INPUT_HASHES.csv')
    print(json.dumps({'scope_packet_rows':len(scope),'local_inventory_rows':len(loc),'urls':len(ur),'unique_urls':ur.url.nunique(),'matched_local_documents':int(loc.status.eq('LOCAL_DOCUMENT_HASH_MATCHED').sum())}))

if __name__=='__main__': main()
