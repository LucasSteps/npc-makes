"""Complementa a extração com OCR de imagens; resultados não são regras validadas."""
import json
import sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'pesquisa' / 'fontes'
TESS = ROOT / 'pesquisa' / 'tessdata'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    for alias in ['kage', 'pack1', 'bingo']:
        data = json.loads((OUT / (alias+'.json')).read_text(encoding='utf-8'))
        doc = pymupdf.open(ROOT / data['filename'])
        pages = []
        for i, page in enumerate(doc):
            tp = page.get_textpage_ocr(language='eng', tessdata=str(TESS), dpi=180, full=False)
            added = []
            for block in tp.extractDICT()['blocks']:
                if block.get('type') != 0:
                    continue
                for line in block['lines']:
                    text = ' '.join(s['text'] for s in line['spans'] if s['font'] == 'GlyphLessFont')
                    if text.strip():
                        added.append(text)
            pages.append({'pdf_page': i+1, 'text': '\n'.join(added)})
            if i % 10 == 0:
                print(alias, i+1, '/', len(doc), flush=True)
        (OUT / (alias+'_ocr.json')).write_text(json.dumps({'filename':data['filename'],'pages':pages}, ensure_ascii=False, indent=2),encoding='utf-8')
        (OUT / (alias+'_ocr.txt')).write_text('\n\n'.join(f"===== PDF PAGE {p['pdf_page']} OCR =====\n{p['text']}" for p in pages),encoding='utf-8')
        print(alias, 'OCR concluído', sum(len(p['text']) for p in pages), 'caracteres', flush=True)


if __name__ == '__main__':
    main()
