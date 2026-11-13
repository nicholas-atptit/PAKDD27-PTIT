"""Faithful embedded page-image extraction for reproducible source inspection."""
import sys
sys.dont_write_bytecode=True
from common import *
from pypdf import PdfReader


def main():
    observations=json.loads((ROOT/'config/source_observations_v1.json').read_text(encoding='utf-8'))['observations']
    rows=[]
    for r in observations:
        if not r['method'].startswith('Visual'):continue
        digest=r['source_sha256'];pdf=ROOT/'evidence/documents'/(digest+'.pdf')
        assert sha(pdf)==digest
        p=PdfReader(pdf)
        pages=set()
        for part in r['pages'].split(','):
            a=part.split('-');pages.update(range(int(a[0]),int(a[-1])+1))
        for page_number in sorted(pages):
            for i,img in enumerate(p.pages[page_number-1].images):
                suffix=Path(img.name).suffix or '.bin'
                target=ROOT/'evidence/visual'/(r['packet_ids'][0]+f'_page{page_number}_img{i}'+suffix)
                target.write_bytes(img.data)
                rows.append({'packet_id':r['packet_ids'][0],'source_pdf_sha256':digest,'page':page_number,
                             'embedded_image_index':i,'path':str(target.relative_to(ROOT)),'sha256':sha(target),
                             'method':'EXACT_EMBEDDED_IMAGE_BYTES_NO_OCR_NO_IMAGE_SYNTHESIS'})
    save(pd.DataFrame(rows),'evidence/REPRODUCIBLE_PAGE_IMAGE_EXTRACTION.csv')
    print(json.dumps({'exact_embedded_images':len(rows),'source_documents':len({r['source_pdf_sha256'] for r in rows})}))


if __name__=='__main__':main()
