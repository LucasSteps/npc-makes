"""Extração reproduzível do PDF fornecido. Requer PyMuPDF apenas na pesquisa."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import re
import unicodedata

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'Jutsus-Jiraya.pdf'
OUT=ROOT/'documentacao/anexos'


def norm(value):
    return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',value).encode('ascii','ignore').decode().lower())


def extract():
    import pymupdf
    doc=pymupdf.open(SOURCE)
    lines=[];printed={}
    for index,page in enumerate(doc):
        for block in page.get_text('dict')['blocks']:
            for line in block.get('lines',[]):
                spans=[s for s in line['spans'] if s['text'].strip()]
                if not spans:continue
                x,y,_,_=line['bbox'];value=''.join(s['text'] for s in line['spans']).strip()
                if y>808:
                    if value.isdigit():printed[index+1]=value
                    continue
                lines.append(dict(page=index+1,col=int(x>=300),x=x,y=y,text=value,
                                  font=spans[0]['font'],size=max(s['size'] for s in spans)))
    lines.sort(key=lambda l:(l['page'],l['col'],l['y'],l['x']))
    starts=[]
    for i,line in enumerate(lines):
        if not line['text'].startswith('Classification:'):continue
        start=i-1
        if 'Trirong' not in lines[start]['font'] or not 12.4<lines[start]['size']<12.8:
            raise ValueError(f'Cabeçalho não reconhecido: {line}')
        while start>0 and 'Trirong' in lines[start-1]['font'] and 12.4<lines[start-1]['size']<12.8:
            start-=1
        starts.append((start,i))
    toc={(page,norm(name)):name for level,name,page in doc.get_toc()}
    fields=['Classification','Rank','Casting Time','Range','Duration','Components','Cost','Keywords','Description']
    records=[];warnings=[];toc_matches=0
    for ordinal,(start,classification) in enumerate(starts):
        end=starts[ordinal+1][0] if ordinal+1<len(starts) else len(lines)
        # New chapter/rank introductions are not part of the previous technique.
        for k in range(classification+1,end):
            if 'Trirong' in lines[k]['font'] and lines[k]['size']>13:
                end=k;break
        name=' '.join(l['text'] for l in lines[start:classification])
        page=lines[start]['page'];name=toc.get((page,norm(name)),name)
        toc_matches+=int((page,norm(name)) in toc)
        body=lines[classification:end]
        raw='\n'.join(l['text'] for l in body)
        notes=[];parse_raw=raw
        if name=='Fire Release: Sunbeam':
            # Verified on PDF 96: the second label is printed as Keywords instead of Description.
            parse_raw=parse_raw.replace('Keywords: You create','Description: You create',1)
            notes.append('PDF 96: o segundo rótulo Keywords introduz a descrição; normalizado no catálogo, original preservado.')
        description_start=re.search(r'(?m)^Description(?::\s*|\s+)',parse_raw)
        header=parse_raw[:description_start.start()] if description_start else parse_raw
        pattern=r'(?m)^('+ '|'.join(fields[:-1]) + r')(?::\s*|\s+)'
        matches=list(re.finditer(pattern,header));values={}
        for pos,m in enumerate(matches):
            values[m[1]]=header[m.end():matches[pos+1].start() if pos+1<len(matches) else len(header)].strip()
        if description_start:values['Description']=parse_raw[description_start.end():].strip()
        if any(re.match(r'^(Rank|Range|Cost|Casting Time|Description)\s+\S',l['text']) for l in body[:12]):
            notes.append('Rótulo sem dois-pontos no PDF; campos normalizados sem alterar seus valores.')
        def compact(key):return re.sub(r'\s+',' ',values.get(key,'')).strip()
        rank_match=re.fullmatch(r'([EDCBAS])[- ]?[Rr]ank\.?',compact('Rank'))
        rank=rank_match[1] if rank_match else compact('Rank')
        cost=compact('Cost');numeric=re.fullmatch(r'(\d+)\s*[Cc]hakra\.?',cost)
        description=values.get('Description','')
        # Keep paragraphs/line order and upcasting verbatim; metadata is exposed separately.
        upcast=re.search(r'(?im)^\s*At Higher (?:Ranks?|Levels?):',description)
        entry=dict(id=f'jiraya-{ordinal+1:04}',nome=name,rank=rank,rank_normalizado=rank,
                   classificacao_original=compact('Classification'),tempo_conjuracao=compact('Casting Time'),
                   alcance=compact('Range'),duracao=compact('Duration'),componentes=compact('Components'),
                   custo=cost,custo_numerico=int(numeric[1]) if numeric else None,keywords=compact('Keywords'),
                   descricao=description[:upcast.start()].strip() if upcast else description,
                   upcast=description[upcast.start():].strip() if upcast else '',
                   texto_original=raw,pdf_page=page,pdf_end_page=body[-1]['page'],pagina_impressa=printed.get(page),
                   source_id='jiraya',fonte=f'Jutsus-Jiraya.pdf · PDF {page}',extraction_notes=notes)
        missing=[key for key in fields if not compact(key)]
        if missing:entry['extraction_notes'].append('Campos ausentes no texto extraído: '+', '.join(missing))
        if rank not in 'EDCBAS' or len(rank)!=1:entry['extraction_notes'].append('Rank não padronizado: '+rank)
        if missing or rank not in 'EDCBAS' or len(rank)!=1:warnings.append(dict(id=entry['id'],name=name,page=page,notes=entry['extraction_notes']))
        records.append(entry)
    counts=Counter(r['classificacao_original'] for r in records)
    report=dict(source=SOURCE.name,sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),pdf_pages=len(doc),
                classification_headers=len(starts),entries=len(records),toc_name_matches=toc_matches,
                classes=dict(counts),ranks=dict(Counter(r['rank'] for r in records)),
                duplicate_names={name:count for name,count in Counter(r['nome'] for r in records).items() if count>1},
                source_label_notes=[dict(id=r['id'],name=r['nome'],page=r['pdf_page'],notes=r['extraction_notes']) for r in records if r['extraction_notes']],
                warnings=warnings)
    OUT.mkdir(exist_ok=True)
    (OUT/'jutsus_jiraya.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
    (OUT/'jiraya_validacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':extract()
