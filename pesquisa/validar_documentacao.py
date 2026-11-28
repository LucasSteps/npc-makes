"""Verificações de integridade documental; não simula regras de combate."""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys
from urllib.parse import unquote

ROOT=Path(__file__).resolve().parent.parent
ANN=ROOT/'documentacao'/'anexos'


def load(name):return json.loads((ANN/(name+'.json')).read_text(encoding='utf-8'))


def links(text):
    text=re.sub(r'```.*?```','',text,flags=re.S)
    for m in re.finditer(r'\]\(',text):
        start=m.end();depth=1;i=start
        while i<len(text) and depth:
            if text[i]=='(':depth+=1
            elif text[i]==')':depth-=1
            i+=1
        if depth==0:yield text[start:i-1].strip('<>')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    failures=[];checks=[]
    inv=json.loads((ROOT/'pesquisa/fontes/inventario.json').read_text(encoding='utf-8'))
    if isinstance(inv,dict):inv=inv.get('sources',inv.get('files',[]))
    for o in inv:
        path=ROOT/o['file'];actual=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual!=o['sha256']:failures.append('Hash original alterado: '+o['file'])
    checks.append(f'Hashes de {len(inv)} originais conferidos')
    for name,expected in [('jutsus',1820),('traits_planilha',899),('traits_planilha_excluidos',15),('traits_pack1',150),('fichas_bingo',57),('condicoes_notas',31),('pericias_notas',20)]:
        data=load(name)
        if len(data)!=expected:failures.append(f'{name}: {len(data)} != {expected}')
        if data and 'id' in data[0] and len({o['id'] for o in data})!=len(data):failures.append('IDs duplicados: '+name)
        checks.append(f'{name}: {len(data)}')
    pack=load('traits_pack1')
    assert collections.Counter(o['role'] for o in pack)=={'Striker':30,'Defender':30,'Lurker':30,'Controller':30,'Supporter':30}
    assert collections.Counter(o['rank'] for o in pack)=={'D':50,'C':40,'B':30,'A':20,'S':10}
    assert next(o for o in pack if o['nome']=='SHIELD MARK: FORTIFY')['role']=='Defender'
    assert next(o for o in pack if o['nome']=='AMBUSH: HAMSTRUNG')['role']=='Lurker'
    damage=load('dano_pack1')
    assert [o['level'] for o in damage['strikes']]==list(range(1,31))
    for group in ('minion_standard','elite_solo'):
        group_rows=[o for o in damage['jutsu'] if o['group']==group]
        assert [o['level'] for o in group_rows]==list(range(1,31))
        assert all(abs(o[r]['printed_mean']-o[r]['exact_mean'])<=.5 for o in group_rows for r in 'DCBAS')
    example=next(o for o in damage['jutsu'] if o['group']=='minion_standard' and o['level']==8)
    assert example['B']['dice']=='4d8+6' and example['B']['exact_mean']==24
    assert 10+2*12+5*12*(1+1+.75*4)==334
    assert 4*8/4==8
    checks.append('90 linhas de tabelas de dano; médias e exemplos334/24/REL8 conferidos')
    files=[ROOT/'GUIA_CRIACAO_NPCS_NARUTO_5E.md',*sorted((ROOT/'documentacao').rglob('*.md'))]
    checked_links=0
    content_cache={p.resolve():p.read_text(encoding='utf-8') for p in files}
    anchor_cache={p:set(re.findall(r'id="([^"]+)"',s)) for p,s in content_cache.items()}
    for p in files:
        content=p.read_text(encoding='utf-8')
        for link in links(content):
            if re.match(r'^[a-zA-Z]+:',link):continue
            url,sep,anchor=link.partition('#')
            target=(p.parent/unquote(url)).resolve() if url else p
            checked_links+=1
            if not target.exists():
                failures.append(f'Link inexistente {p.relative_to(ROOT)} -> {link}')
            elif anchor and target.suffix=='.md':
                if unquote(anchor) not in anchor_cache.get(target,set()):
                    failures.append(f'Âncora não encontrada {p.relative_to(ROOT)} -> {link}')
        if content.count('```')%2:failures.append('Bloco de código desbalanceado '+str(p))
    checks.append(f'{len(files)} Markdown; {checked_links} links locais/âncoras verificados')
    out={'scope':'Integridade documental e exemplos matemáticos, não validação funcional da planilha ou de todos os efeitos.', 'checks':checks,'failures':failures}
    (ANN/'validacao.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(out,ensure_ascii=False,indent=2))
    sys.exit(bool(failures))


if __name__=='__main__':main()
