"""Bounded direct public official GET acquisition. Never bypass access controls."""
import sys
sys.dont_write_bytecode=True
from common import *
import csv
import threading
import requests
from urllib.parse import urlparse,urljoin,quote
from concurrent.futures import ThreadPoolExecutor

ALLOWED={'idx.co.id','set.or.th','hsx.vn','xlaxiata.co.id','axiata.listedcompany.com','klccp.listedcompany.com',
         'gulf.co.th','hsc.com.vn','reecorp.com','novaland.com.vn','ais.th','sccc.co.th','waskita.co.id','shb.com.vn','energyabsolute.co.th',
         'hapseng.com.my','ytlpowerinternational.com','miscgroup.com','insage.com.my','klcc.com.my'}

def official(url):
    host=urlparse(url).hostname or ''
    return urlparse(url).scheme=='https' and any(host==d or host.endswith('.'+d) for d in ALLOWED)

def media_urls(payload):
    found=[]
    def walk(x):
        if isinstance(x,dict):
            if x.get('filePath'):
                p=str(x['filePath']);p=p[2:] if p.startswith('~/') else p.lstrip('/')
                found.append(('https://staticfile.hsx.vn/'+quote(p,safe='/()_.-'),str(x.get('fileName',''))))
            for v in x.values():walk(v)
        elif isinstance(x,list):
            for v in x:walk(v)
    walk(payload)
    return sorted(set(found))

def main():
    queue=read(ROOT/'evidence/SOURCE_URL_QUEUE.csv')
    results=[];lock=threading.Lock();blocked={};errors={};seen=set()
    acquisition_manifest=ROOT/'evidence/ACQUISITION_MANIFEST.jsonl'
    # Resume only exact URL receipts; no repeated network request is necessary.
    if acquisition_manifest.exists():
        results=[json.loads(line) for line in acquisition_manifest.read_text(encoding='utf-8').splitlines() if line]
        seen={r['requested_url'] for r in results}
        for r in results:
            if r['status']=='ACCESS_CONTROL_BLOCKED':blocked[r['host']]=r['http_status']
    def fetch(url,kind,provenance):
        host=urlparse(url).hostname
        with lock:
            if url in seen:return None
            seen.add(url)
        row={'requested_url':url,'host':host,'kind':kind,'url_provenance':provenance,'acquired_at_utc':utc(),
             'http_status':'','content_type':'','final_url':url,'bytes':0,'sha256':'','local_path':'','status':'','error':''}
        if not official(url):row['status']='NOT_ATTEMPTED_NONOFFICIAL_URL'
        elif host in blocked:row['status']='NOT_ATTEMPTED_HOST_ACCESS_BLOCK';row['error']=str(blocked[host])
        elif errors.get(host,0)>=3:row['status']='NOT_ATTEMPTED_HOST_NETWORK_ERRORS'
        else:
            try:
                current=url
                for attempt in range(6):
                    response=requests.get(current,timeout=(10,25),allow_redirects=False,
                                          headers={'User-Agent':'PAKDD2027-source-audit/1.0','Accept':'application/pdf,application/json,text/html;q=0.9,*/*;q=0.5'})
                    if response.is_redirect:
                        nxt=urljoin(current,response.headers.get('Location',''))
                        if not official(nxt):raise ValueError('Redirect outside verified official domain allowlist: '+nxt)
                        current=nxt;continue
                    break
                else:raise ValueError('Redirect limit')
                body=response.content
                row.update(http_status=response.status_code,content_type=response.headers.get('Content-Type',''),final_url=current,bytes=len(body))
                h=hashlib.sha256(body).hexdigest()
                ispdf=body[:1024].lstrip().startswith(b'%PDF-')
                isjson='json' in row['content_type'].lower()
                suffix='.pdf' if ispdf else '.json' if isjson else '.html'
                relative=Path('evidence/documents' if ispdf else 'evidence/http')/(h+suffix)
                (ROOT/relative).write_bytes(body)
                row.update(sha256=h,local_path=relative.as_posix())
                text=body[:20000].decode('utf-8',errors='ignore').lower()
                access=response.status_code in {401,403,429} or any(s in text for s in ['incapsula incident','request unsuccessful. incapsula','cf-chl-','just a moment...','access denied'])
                if access:
                    row['status']='ACCESS_CONTROL_BLOCKED';blocked[host]=response.status_code
                elif response.status_code!=200:row['status']='HTTP_ERROR'
                elif ispdf:row['status']='OFFICIAL_PDF_ARCHIVED'
                elif isjson:row['status']='OFFICIAL_JSON_ARCHIVED'
                else:row['status']='OFFICIAL_HTML_ARCHIVED_NOT_DOCUMENT'
                if isjson and response.status_code==200 and kind=='OFFICIAL_MEDIA_API':
                    payload=response.json()
                    for link,name in media_urls(payload):
                        with lock:
                            additions.append({'packet_id':'','url':link,'kind':'OFFICIAL_ATTACHMENT_FROM_MEDIA',
                                              'url_provenance':url+' | '+name})
            except Exception as e:
                row['status']='NETWORK_OR_ROUTE_ERROR';row['error']=type(e).__name__+': '+str(e)
                errors[host]=errors.get(host,0)+1
        with lock:
            results.append(row)
            with open(acquisition_manifest,'a',encoding='utf-8') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
            if len(results)%10==0:print('Receipts',len(results),'PDFs',sum(x['status']=='OFFICIAL_PDF_ARCHIVED' for x in results),flush=True)
        return row
    unique=queue.drop_duplicates('url')
    additions=[]
    def hostbatch(g):
        for r in g.itertuples():fetch(r.url,r.kind,r.url_provenance)
    groups=[g for _,g in unique.groupby(unique.url.map(lambda u:urlparse(u).hostname))]
    with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(hostbatch,groups))
    # Resume discovery from archived public pages, without re-requesting them.
    for archived in list(results):
        if archived['status']=='OFFICIAL_JSON_ARCHIVED' and archived['kind']=='OFFICIAL_MEDIA_API':
            payload=json.loads((ROOT/archived['local_path']).read_text(encoding='utf-8-sig'))
            for link,name in media_urls(payload):
                additions.append({'packet_id':'','url':link,'kind':'OFFICIAL_ATTACHMENT_FROM_MEDIA',
                                  'url_provenance':archived['requested_url']+' | '+name})
        elif archived['status']=='OFFICIAL_HTML_ARCHIVED_NOT_DOCUMENT' and archived['host'].endswith('set.or.th'):
            page=(ROOT/archived['local_path']).read_text(encoding='utf-8',errors='replace').replace('\\u002F','/')
            for link in set(re.findall(r'https://weblink\.set\.or\.th/dat/news/[^\s"<>\\]+\.pdf',page)):
                additions.append({'packet_id':'','url':link,'kind':'OFFICIAL_ATTACHMENT_FROM_SET_PAGE',
                                  'url_provenance':archived['requested_url']})
    if additions:
        extra=pd.DataFrame(additions).drop_duplicates('url')
        save(extra,'evidence/DISCOVERED_OFFICIAL_ATTACHMENT_URLS.csv')
        for r in extra.itertuples():fetch(r.url,r.kind,r.url_provenance)
    save(pd.DataFrame(results),'evidence/ACQUISITION_RESULTS.csv')
    print(json.dumps({'requests_or_skips':len(results),'status_counts':pd.Series([r['status'] for r in results]).value_counts().to_dict()}))

if __name__=='__main__':main()
