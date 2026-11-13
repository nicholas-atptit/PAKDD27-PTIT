"""Public primary-source recovery; no challenge bypass or retry of blocked hosts."""
from common import *
import requests
from urllib.parse import urlparse,urljoin,quote,parse_qs
from bs4 import BeautifulSoup

ALLOWED={'investor.waskita.co.id','www.pgn.co.id','ir.pgn.co.id','www.xlsmart.co.id','www.smartfren.com','staticxl.ext.xlaxiata.co.id',
         'www.klcc.com.my','klcc.com.my','www.insage.com.my','misc.irplc.com',
         'corporateweb-api.pgn.co.id','static-cms-xlsmart.xlaxiata.my.id',
         'www.telkom.co.id','www.sec.gov','klccp.listedcompany.com','mrem.bernama.com','media.iforte.id',
         'www.ambankgroup.com','www.supermax.com.my','www.ytlpowerinternational.com','corporate.mrdiy.com',
         'www.pefindo.com','www.akr.co.id','www.sig.id','www.indocement.co.id','www.medcoenergi.com',
         'www.hkexnews.hk','www.ioigroup.com','www.westportsholdings.com','www.ytl.com',
         'web.ksei.co.id','www.ksei.co.id','gudanggaramtbk.com','www.gudanggaramtbk.com',
         'ir.ptpp.co.id','ptpp.co.id','solusibangunindonesia.com'}


def allowed(url):return urlparse(url).scheme=='https' and (urlparse(url).hostname or '').lower() in ALLOWED


def main():
    path=ROOT/'evidence/acquisition/REQUESTS.jsonl'
    receipts=[json.loads(t) for t in path.read_text(encoding='utf-8').splitlines()] if path.exists() else []
    seen={r['request_key'] for r in receipts};blocked={r['host'] for r in receipts if r['status']=='ACCESS_CONTROL_BLOCKED'}
    network_errors={host:sum(r['host']==host and r['status']=='NETWORK_OR_ROUTE_ERROR' for r in receipts) for host in {r['host'] for r in receipts}}
    s=requests.Session();s.headers['User-Agent']='PAKDD2027-primary-source-remediation/1.0'
    def fetch(url,pids,kind,provenance,method='GET',data=None,key=None):
        request_key=key or url
        if request_key in seen:return None
        host=(urlparse(url).hostname or '').lower()
        row={'request_key':request_key,'url':url,'packet_ids':pids,'kind':kind,'provenance':provenance,'method':method,'host':host,'at_utc':utc(),'http_status':'','status':'','path':'','sha256':'','error':''}
        if not allowed(url):row['status']='NOT_ATTEMPTED_UNVERIFIED_SOURCE_HOST'
        elif host in blocked:row['status']='NOT_ATTEMPTED_HOST_BLOCKED'
        elif network_errors.get(host,0)>=3:row['status']='NOT_ATTEMPTED_REPEATED_HOST_ROUTE_FAILURE'
        else:
            try:
                current=url
                for i in range(5):
                    r=s.request(method,current,data=data,timeout=(10,30),allow_redirects=False)
                    if r.is_redirect:
                        nxt=urljoin(current,r.headers['Location'])
                        if not allowed(nxt):raise ValueError('Redirect to unverified host '+nxt)
                        current=nxt;method='GET';data=None
                    else:break
                row.update(http_status=r.status_code,final_url=current,content_type=r.headers.get('Content-Type',''))
                body=r.content;digest=hashlib.sha256(body).hexdigest()
                pdf=body.lstrip()[:5]==b'%PDF-';suffix='.pdf' if pdf else '.html'
                target=ROOT/'evidence/acquisition'/(digest+suffix);target.write_bytes(body)
                row.update(path=str(target.relative_to(ROOT)),sha256=digest,bytes=len(body))
                small=body[:20000].decode('utf-8',errors='ignore').lower()
                if r.status_code in [401,403,429] or any(x in small for x in ['cf-chl-','incapsula incident','just a moment...']):
                    row['status']='ACCESS_CONTROL_BLOCKED';blocked.add(host)
                elif r.status_code!=200:row['status']='HTTP_ERROR'
                else:row['status']='PDF_BYTES_ARCHIVED_PENDING_IDENTITY_REVIEW' if pdf else 'HTML_BYTES_ARCHIVED_LOCATOR_OR_DOCUMENT_PENDING_REVIEW'
            except Exception as e:
                row.update(status='NETWORK_OR_ROUTE_ERROR',error=type(e).__name__+': '+str(e))
                network_errors[host]=network_errors.get(host,0)+1
        seen.add(request_key);receipts.append(row)
        with path.open('a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
        return row
    queue=read(ROOT/'config/public_source_queue_v1.csv')
    for r in queue.itertuples():fetch(r.url,r.packet_ids,r.kind,r.provenance,key=getattr(r,'request_key','') or None)
    # MISC's public issuer-embedded date filter; ordinary form submission, no auth/captcha bypass.
    portal='https://www.insage.com.my/ir/cmn/trps02/Announcements_trps02.aspx?Fullview=Yes&Symbol=3816'
    for packet,date in [('HA-0005','5/12/2025'),('HA-0151','2/3/2026'),('HA-0027','6/9/2024'),('HA-0169','3/9/2024'),('HA-0270','31/12/2025'),
                        ('HA-0011','11/9/2025'),('HA-0063','14/8/2024'),('HA-0136','10/5/2024'),('HA-0153','31/3/2026'),('CHRONOLOGY_MISC_PLL','3/2/2026')]:
        key=portal+'|FILTER_DATE='+date
        if key in seen:continue
        if 'www.insage.com.my' in blocked:fetch(portal,packet,'ISSUER_EMBED_FORM','MISC official issuer embed',key=key);continue
        # Fresh publicly rendered form state is required by ASP.NET, not authentication.
        initial=fetch(portal,packet,'PUBLIC_FORM_STATE','MISC official embedded form',key=portal+'|STATE_FOR='+date)
        if not initial or initial['http_status']!=200:continue
        h=BeautifulSoup((ROOT/initial['path']).read_text(encoding='utf-8',errors='replace'),'html.parser')
        payload={x['name']:x.get('value','') for x in h.select('input[name]') if x.get('type')=='hidden'}
        payload.update({'ctl00$cphContent$selStock':'3816','ctl00$cphContent$ddlNewsType':'0','ctl00$cphContent$txtDateFrom':date,'ctl00$cphContent$txtDateTo':date,
                        'ctl00$cphContent$hfDateFrom':date,'ctl00$cphContent$hfDateTo':date,'ctl00$cphContent$hfCatId':'0','ctl00$cphContent$btnSearch':'Filter'})
        result=fetch(portal,packet,'PUBLIC_FORM_DATE_RESULT','Date format and field names from actual public form; ordinary Filter action',method='POST',data=payload,key=key)
        if result and result['http_status']==200:
            page=BeautifulSoup((ROOT/result['path']).read_text(encoding='utf-8',errors='replace'),'html.parser')
            for a in page.select('.announcementTitle a[href]'):
                link=urljoin(portal,a['href'])
                if allowed(link):
                    fetch(link,packet,'ISSUER_EMBED_ANNOUNCEMENT','Actual result link from issuer-embedded MISC date filter: '+a.get_text(' ',strip=True))
                    query=parse_qs(urlparse(link).query)
                    if query.get('Symbol')==['3816'] and query.get('NewsID'):
                        body='https://www.insage.com.my/ir/cmn/Announcement.aspx?NewsID='+query['NewsID'][0]+'&Symbol=3816'
                        fetch(body,packet,'ISSUER_EMBED_ACTUAL_BODY','Actual public iframe template from issuer-linked wrapper; '+a.get_text(' ',strip=True))
    save(pd.DataFrame(receipts),'evidence/acquisition/REQUEST_RESULTS.csv')
    log(pd.DataFrame(receipts).status.value_counts().to_dict())


if __name__=='__main__':main()
