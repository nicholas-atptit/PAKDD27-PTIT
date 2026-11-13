"""Extract per-page text and render real source pages for visual review."""
from common import *
from pypdf import PdfReader
from PIL import Image,ImageDraw,ImageOps
import pypdfium2 as pdfium
from bs4 import BeautifulSoup


def main():
    docs=read(ROOT/'evidence/DOCUMENT_MANIFEST.csv');pages=[];summary=[]
    for r in docs.itertuples():
        source=ROOT/r.path;assert sha(source)==r.sha256
        folder=ROOT/'evidence/pages'/r.document_id;folder.mkdir(exist_ok=True)
        if r.format=='pdf':
            reader=PdfReader(source);render=pdfium.PdfDocument(source)
            texts=[];scanned=[]
            for i,page in enumerate(reader.pages):
                try:t=page.extract_text() or ''
                except Exception:t=''
                texts.append(t)
                reliable=len(re.sub(r'\s','',t))>80
                if not reliable:scanned.append(i+1)
                pagefile=folder/f'page_{i+1:03d}.jpg'
                # All pages rendered, not only low-text pages. Never synthesize source text.
                if not pagefile.exists():
                    image=render[i].render(scale=1.8).to_pil().convert('RGB')
                    image.save(pagefile,quality=90)
                (folder/f'page_{i+1:03d}.txt').write_text(t,encoding='utf-8')
                pages.append({'document_id':r.document_id,'page':i+1,'characters':len(t),'embedded_text_usable':reliable,
                              'page_image':str(pagefile.relative_to(ROOT)),'page_image_sha256':sha(pagefile),'packet_ids':r.packet_ids})
            render.close()
            text='\n\n'.join(f'=== PAGE {i+1} ===\n'+t for i,t in enumerate(texts))
            summary.append({'document_id':r.document_id,'pages':len(reader.pages),'pages_requiring_visual_review':';'.join(map(str,scanned)),
                            'packet_ids':r.packet_ids,'all_pages_rendered':True,'text_characters':sum(map(len,texts))})
        else:
            text=BeautifulSoup(source.read_text(encoding='utf-8'),'html.parser').get_text(' ',strip=True)
            summary.append({'document_id':r.document_id,'pages':1,'pages_requiring_visual_review':'','packet_ids':r.packet_ids,'all_pages_rendered':'HTML_TEXT','text_characters':len(text)})
        (ROOT/'evidence/text'/(r.document_id+'.txt')).write_text(text,encoding='utf-8')
    save(pd.DataFrame(pages),'evidence/DOCUMENT_PAGE_RENDER_INDEX.csv')
    save(pd.DataFrame(summary),'evidence/DOCUMENT_PROCESSING_INDEX.csv')
    # Contact sheets provide navigation; substantive inspection uses full page images.
    low=pd.DataFrame(pages);low=low[~low.embedded_text_usable]
    for k,start in enumerate(range(0,len(low),12)):
        part=low.iloc[start:start+12];canvas=Image.new('RGB',(1800,2100),'#d9d9d9');draw=ImageDraw.Draw(canvas)
        for j,row in enumerate(part.itertuples()):
            im=Image.open(ROOT/row.page_image);im.thumbnail((440,630))
            x=(j%4)*450;y=(j//4)*700
            canvas.paste(im,(x,y+40));draw.text((x+5,y+5),row.document_id[:10]+' p'+str(row.page),fill='black')
            draw.text((x+5,y+22),row.packet_ids[:50],fill='black')
        canvas.save(ROOT/'evidence/pages'/f'CONTACT_SCANNED_{k+1:02d}.jpg',quality=90)
    log({'documents':len(docs),'rendered_pages':len(pages),'low_text_pages':len(low),'contact_sheets':(len(low)+11)//12})


if __name__=='__main__':main()
