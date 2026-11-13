"""Link acquired original bytes to packet IDs, extract inspectable text and expose gaps."""
import sys
sys.dont_write_bytecode=True
from common import *
from pypdf import PdfReader
from urllib.parse import urlparse
from bs4 import BeautifulSoup


def main():
    queue=read(ROOT/'evidence/SOURCE_URL_QUEUE.csv')
    acq=read(ROOT/'evidence/ACQUISITION_RESULTS.csv')
    extra=read(ROOT/'evidence/DISCOVERED_OFFICIAL_ATTACHMENT_URLS.csv')
    scope=read(ROOT/'evidence/SOURCE_RECOVERY_SCOPE.csv').set_index('packet_id')
    pending=set(read(ROOT/'inputs/HUMAN_ADJUDICATION_REQUIRED.csv').packet_id)
    html_registry=read(ROOT/'config/verified_html_documents.csv')
    urlp={u:set(g.packet_id) for u,g in queue.groupby('url')}
    for r in extra.itertuples():
        parent=r.url_provenance.split(' | ',1)[0]
        urlp.setdefault(r.url,set()).update(urlp.get(parent,set()))
    inv=read(ROOT/'evidence/LOCAL_DOCUMENT_EVIDENCE_INVENTORY.csv').to_dict('records')
    extract=[];metadata=[]
    for r in acq.itertuples():
        pids=urlp.get(r.requested_url,set())
        if r.local_path:
            assert sha(ROOT/r.local_path)==r.sha256
        fulltext='';kind='HTTP_RECEIPT'
        if r.status=='OFFICIAL_PDF_ARCHIVED':
            kind='OFFICIAL_ORIGINAL_PDF'
            f=ROOT/r.local_path
            try:
                pdf=PdfReader(f)
                texts=[(page.extract_text() or '') for page in pdf.pages[:80]]
                fulltext='\n\n'.join(texts)
                path=Path('evidence/text')/(r.sha256+'.txt')
                (ROOT/path).write_text(fulltext,encoding='utf-8')
                extract.append({'sha256':r.sha256,'pdf_path':r.local_path,'text_path':path.as_posix(),
                                'pages':len(pdf.pages),'pages_extracted':min(80,len(pdf.pages)),'characters':len(fulltext),
                                'status':'EMBEDDED_TEXT_AVAILABLE' if len(fulltext.strip())>30 else 'IMAGE_OR_UNUSABLE_TEXT_REQUIRES_VISUAL_REVIEW',
                                'text_sha256':sha(ROOT/path),'ocr_used':False})
            except Exception as e:
                extract.append({'sha256':r.sha256,'pdf_path':r.local_path,'text_path':'','pages':'','pages_extracted':0,
                                'characters':0,'status':'PDF_PARSE_ERROR:'+type(e).__name__,'text_sha256':'','ocr_used':False})
        elif r.status=='OFFICIAL_JSON_ARCHIVED' and r.kind=='OFFICIAL_DETAIL_API':
            payload=json.loads((ROOT/r.local_path).read_text(encoding='utf-8-sig'))
            d=payload.get('data') or {}
            for pid in pids:
                expected=scope.loc[pid]
                metadata.append({'packet_id':pid,'record_id':str(d.get('id','')),'expected_ticker':expected.ticker,
                                 'record_id_matches':str(d.get('id',''))==r.requested_url.rstrip('/').split('/')[-1],
                                 'actual_ticker':d.get('code',''),'title_matches':str(d.get('title',''))==expected.official_title_verbatim,
                                 'ticker_matches':str(d.get('code',''))==expected.ticker,'api_success':payload.get('success') is True,
                                 'posted_epoch':d.get('postedDate',''),'original_api_path':r.local_path,'source_sha256':r.sha256})
        elif r.status=='OFFICIAL_HTML_ARCHIVED_NOT_DOCUMENT' and r.requested_url in set(html_registry.url):
            kind='OFFICIAL_ISSUER_HTML_DOCUMENT'
            fulltext=BeautifulSoup((ROOT/r.local_path).read_text(encoding='utf-8',errors='replace'),'html.parser').get_text(' ',strip=True)
            for entry in html_registry[html_registry.url.eq(r.requested_url)].itertuples():
                assert entry.sha256==r.sha256 and all(marker in fulltext for marker in [entry.identity_marker,entry.date_marker,entry.issuer_marker])
            path=ROOT/'evidence/text'/(r.sha256+'.txt');path.write_text(fulltext,encoding='utf-8')
        for pid in sorted(pids):
            matched_kind=kind
            if kind=='OFFICIAL_ISSUER_HTML_DOCUMENT' and not ((html_registry.packet_id==pid)&(html_registry.url==r.requested_url)).any():matched_kind='HTTP_RECEIPT'
            inv.append({'packet_id':pid,'event_id':scope.loc[pid,'event_id'],'artifact_kind':matched_kind,'path':str(ROOT/r.local_path) if r.local_path else '',
                        'sha256':r.sha256,'expected_sha256':'','exists':bool(r.local_path),'source_url':r.requested_url,
                        'status':'OFFICIAL_HTML_DOCUMENT_IDENTITY_VERIFIED' if matched_kind=='OFFICIAL_ISSUER_HTML_DOCUMENT' else r.status,
                        'acquisition_status':r.status,
                        'document_identity_status':'PUBLIC_OFFICIAL_ORIGIN_HASHED; MATCH_BY_DOCUMENT_CHAIN_NOT_DIGITAL_SIGNATURE' if matched_kind in {'OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'} else 'METADATA_OR_REQUEST_RECEIPT_NOT_UNDERLYING_DOCUMENT',
                        'evidence_scope':r.url_provenance,'acquisition_timestamp_utc':r.acquired_at_utc,'http_status':r.http_status,
                        'source_origin':'OFFICIAL_DIRECT_PUBLIC_GET','attached_text_available':bool(fulltext.strip())})
    inventory=pd.DataFrame(inv).fillna('')
    save(inventory,'DOCUMENT_EVIDENCE_INVENTORY.csv')
    save(pd.DataFrame(extract),'evidence/DOCUMENT_TEXT_EXTRACTION.csv')
    save(pd.DataFrame(metadata),'evidence/OFFICIAL_API_IDENTITY_CHECKS.csv')
    pdf=inventory[inventory.artifact_kind.isin(['OFFICIAL_ORIGINAL_PDF','OFFICIAL_ISSUER_HTML_DOCUMENT'])]
    packets_with_document=set(pdf.packet_id)
    claims=[]
    for pid,r in scope.iterrows():
        if not truth(r.reviewer_notes_claim_document_read):continue
        docs=pdf[pdf.packet_id.eq(pid)]
        claims.append({'packet_id':pid,'ticker':r.ticker,'date':r.date,'original_reviewer_note':r[q(6)],
                       'original_document_bytes_now_available':len(docs)>0,'document_hashes':';'.join(sorted(set(docs.sha256))),
                       'source_url':';'.join(sorted(set(docs.source_url))),
                       'process_attestation_status':'DOCUMENT_EXISTENCE_CORROBORATED_NOT_PROOF_REVIEWER_OPENED_IT' if len(docs) else 'CLAIM_NOT_CORROBORATED_BY_STORED_ORIGINAL',
                       'content_claim_status':'REQUIRES_FACT_SPECIFIC_DOCUMENT_REVIEW_NO_AUTOMATIC_HUMAN_DECISION'})
    save(pd.DataFrame(claims),'evidence/REVIEWER_DOCUMENT_CLAIM_CORROBORATION.csv')
    manual=[]
    for pid in sorted(pending):
        r=scope.loc[pid]
        items=queue[queue.packet_id.eq(pid)]
        documents=pdf[pdf.packet_id.eq(pid)]
        failures=acq[acq.requested_url.isin(items.url)&~acq.status.str.startswith('OFFICIAL_')]
        if not len(documents):
            manual.append({'packet_id':pid,'event_id':r.event_id,'market':r.market,'ticker':r.ticker,'disclosure_date':r.date,
                           'exact_disclosure_title':r.official_title_verbatim,'exact_known_urls':';'.join(sorted(set(items.url))),
                           'source_attachment_names':r.source_attachments_metadata,'acquisition_blocker':';'.join(sorted(set(failures.status))) or 'NO_ORIGINAL_DOCUMENT_URL_CAPTURED',
                           'required_action':'Obtain original issuer/exchange document and all referenced attachments; preserve public URL/export authority, acquisition timestamp, complete bytes and SHA256; identify earlier/later documents of same event',
                           'reviewer_claim_to_check':r[q(6)],'manual_operator':'','acquired_at_utc':'','document_path':'','sha256':'','content_match_verified_by':''})
    save(pd.DataFrame(manual),'MANUAL_SOURCE_ACQUISITION_QUEUE.csv')
    summary={'scope_packet_rows':len(scope),'pending_packet_rows':len(pending),'unique_original_PDFs':acq.loc[acq.status.eq('OFFICIAL_PDF_ARCHIVED'),'sha256'].nunique(),
             'verified_official_issuer_HTML_documents':html_registry.sha256.nunique(),
             'pending_packet_rows_with_official_document':len(pending&packets_with_document),'pending_packet_rows_without_official_document':len(pending-packets_with_document),
             'reviewer_read_claims':len(claims),'claims_with_original_bytes_now':sum(x['original_document_bytes_now_available'] for x in claims),
             'all_api_identity_matches':all(truth(x['record_id_matches']) and truth(x['title_matches']) and truth(x['ticker_matches']) and truth(x['api_success']) for x in metadata)}
    (ROOT/'evidence/SOURCE_RECOVERY_SUMMARY.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary))

if __name__=='__main__':main()
