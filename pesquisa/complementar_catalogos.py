"""Tabelas literais do Pack, notas OOXML mapeadas e índice de fichas."""
from gerar_catalogos import *
import posixpath


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pack=read('pack1')['pages']
    strike_lines=[s.strip() for s in pack[6]['text'].split('FREEFORM STRIKE TABLE')[1].splitlines() if s.strip()]
    strike_lines=strike_lines[strike_lines.index('1'):]
    assert len(strike_lines)==120,len(strike_lines)
    strikes=[]
    for i in range(0,120,4):
        n=int(strike_lines[i]);assert n==i//4+1
        strikes.append(dict(level=n,low=strike_lines[i+1],medium=strike_lines[i+2],high=strike_lines[i+3]))
    raw=pack[8]['text']
    table=[]
    # Cada linha contém nível e cinco expressões com média impressa.
    expression=r'(\d+d\d+(?:\s*\+\s*\d+)?)\s*\((\d+)\)'
    for label,part in [('minion_standard',raw.split('FREEFORM JUTSU DAMAGE TABLE – MINION/STANDARDS')[1].split('FREEFORM JUTSU DAMAGE TABLE')[0]),('elite_solo',raw.split('FREEFORM JUTSU DAMAGE TABLE – ELITES/SOLO’S')[1].split('EFFECT & CONDITIONS TABLE')[0])]:
        matches=list(re.finditer(expression,part))
        assert len(matches)==150,(label,len(matches))
        for i in range(30):
            o={'group':label,'level':i+1,'pdf_page':9}
            for j,r in enumerate('DCBAS'):
                m=matches[5*i+j];dice=re.sub(r'\s+','',m[1]); a,b,flat=re.fullmatch(r'(\d+)d(\d+)(?:\+(\d+))?',dice).groups()
                mean=int(a)*(int(b)+1)/2+int(flat or 0)
                o[r]={'dice':dice,'printed_mean':int(m[2]),'exact_mean':mean,'difference':int(m[2])-mean}
            table.append(o)
    save('dano_pack1', {'strikes':strikes,'jutsu':table,'policy':'Dados literais; médias exatas calculadas separadamente. Não extrapolar tabelas.'})
    parts=['# Tabelas de dano do Pack 1\n',
        'Transcrição estruturada da [página PDF 7](fonte_pack1.md#pdf-7) e da [página PDF 9](fonte_pack1.md#pdf-9). '
        'Multiplicadores de Strike representam o conjunto de ataques, não um bônus para aplicar duas vezes. '
        'Níveis de consulta não são novas permissões para aprender ranks.\n',
        '## Freeform Strikes\n','| Nível | Low | Medium | High |\n|---:|---|---|---|']
    for o in strikes:parts.append(f'| {o["level"]} | {o["low"]} | {o["medium"]} | {o["high"]} |')
    for group in ('minion_standard','elite_solo'):
        parts += [f'\n## Freeform Jutsu: {group}\n','Dados (média impressa; média matemática). Diferenças de 0,5 normalmente refletem arredondamento; não substituímos os dados pela média.\n','| Nível | D | C | B | A | S |\n|---:|---|---|---|---|---|']
        for o in table:
            if o['group']==group:parts.append(f'| {o["level"]} | '+' | '.join(f'{o[r]["dice"]} ({o[r]["printed_mean"]}; {o[r]["exact_mean"]:g})' for r in 'DCBAS')+' |')
    md('dano_pack1','\n'.join(parts)+'\n')

    comp=json.loads((OUT/'xlsx_complementos.json').read_text(encoding='utf-8'))
    mapping={}
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(next(ROOT.glob('*.xlsx'))) as z:
        relationships={}
        for n in z.namelist():
            m=re.fullmatch(r'xl/worksheets/_rels/sheet(\d+)\.xml\.rels',n)
            if not m:continue
            sheet=read('xlsx_meta')['sheets'][int(m[1])-1]['sheet']
            rels=list(ET.fromstring(z.read(n)))
            relationships[f'xl/worksheets/sheet{m[1]}.xml']=(sheet,{r.get('Id'):dict(r.attrib) for r in rels})
            for rel in rels:
                if rel.get('Type','').endswith('/comments'):
                    target=rel.get('Target')
                    full=target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl/worksheets',target))
                    mapping[full]=sheet
        for h in comp['hyperlinks']:
            sheet, rels=relationships.get(h['part'],('',{}))
            rel_id=h.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            h['sheet']=sheet
            h['target']=rels.get(rel_id,{}).get('Target') or h.get('location')
            h['target_mode']=rels.get(rel_id,{}).get('TargetMode')
    parts=['# Notas da planilha\n','Texto integral das 144 notas, com sua aba real obtida das relações OOXML. '
        'Essas notas contêm um retrato parcial das regras de condições e perícias; não são um substituto completo para o Shinobi Handbook.\n']
    conditions=[];skills=[]
    for c in comp['comments']:
        c['sheet']=mapping[c['part']]
        source=f'{c["sheet"]}!{c["cell"]}'
        anchor=re.sub('[^a-z0-9-]','',source.lower().replace(' ','-'))
        c['anchor']=anchor
        parts += [f'\n<a id="{anchor}"></a>\n## {source}\n',c['text']+'\n']
        if c['sheet']=='Adversary' and re.fullmatch(r'(AL|AT)(5[6-9]|6[0-9]|7[0-3])',c['cell']):conditions.append(c)
        if c['sheet']=='WeapMain' and c['cell'].startswith('N'):skills.append(c)
    save('xlsx_complementos',comp)
    save('condicoes_notas',conditions)
    save('pericias_notas',skills)
    md('notas_planilha','\n'.join(parts))

    indexed={18:['Generic Genin'],19:['Generic Chunin'],20:['Generic Jonin'],21:['Jiton Genin'],22:['Jiton Chunin'],23:['Jiton Jonin'],24:['Kaguya Genin','Kaguya Chunin'],25:['Kaguya Jonin'],26:['Sarutobi Genin','Sarutobi Chunin'],27:['Sarutobi Jonin'],28:['Uzumaki Genin','Uzumaki Chunin'],29:['Uzumaki Jonin'],30:['Ryu Martial Artist'],31:["Ryu, Dragon’s Fist"],32:['Uchiha Genin','Akimichi Defender'],33:['Chinoike Genin'],34:['Chinoike Chunin'],35:['Chinoike Jonin'],36:['Fuma Genin'],37:['Fuma Chunin'],38:['Fuma Jonin'],39:['Futton Genin','Futton Chunin'],40:['Futton Jonin'],41:['Hebi Genin','Hebi Chunin'],42:['Hebi Jonin'],43:['Inuzuka Genin','Nin-Dog Pup'],44:['Inuzuka Chunin','Nin-Dog'],45:['Inuzuka Jonin'],46:['Nin-Dog Alpha'],47:['Kashu Genin'],48:['Kashu Chunin'],49:['Kashu Jonin'],50:['Konjiki Genin'],51:['Konjiki Chunin'],52:['Konjiki Jonin'],53:['Kurama Genin','Kurama Chunin'],54:['Kurama Jonin'],55:['Yuki Genin'],56:['Yuki Chunin'],57:['Yuki Jonin'],58:['Yamanaka Genin','Yamanaka Chunin'],59:['Yamanaka Jonin'],60:['Shikigami Genin'],61:['Shikigami Chunin'],62:['Shikigami Jonin'],63:['Konan'],64:['Hidan']}
    records=[{'id':f'bingo-ficha-{p}-{i+1}', 'name':name,'pdf_page':p,'status':'exemplo legado; não certificado pelas fórmulas'} for p,names in indexed.items() for i,name in enumerate(names)]
    save('fichas_bingo',records)
    md('fichas_bingo','# Índice de fichas do Bingo Book\n\n'+f'{len(records)} fichas nas páginas 18–64, além dos modelos didáticos nas páginas 10–11, 16 e 65. '
        'Nomes foram normalizados apenas para busca; atributos continuam na fonte. Textos em duas colunas podem se intercalar na extração.\n\n'+
        '| Nome | Página PDF |\n|---|---:|\n'+'\n'.join(f'| {o["name"]} | [p. {o["pdf_page"]}](fonte_bingo.md#pdf-{o["pdf_page"]}) |' for o in records)+'\n\n'+
        'As fichas ilustram combinações, não criam regras universais. Exemplos: cães Inuzuka são entidades separadas; Hidan depende de ritual, círculo e marca; Konan tem preparação e técnica singular. '
        'As fichas de Sarutobi, Konjiki e as listas experimentais adicionam regras temáticas específicas. '
        'A extração contém `l/1`, `O/0`, `B/8`, custos lidos como `74` e títulos danificados. Antes de importar uma ficha para jogo, conferir sua imagem no PDF e recalcular cada atributo conforme o perfil escolhido.\n')
    print({'strike_rows':len(strikes),'jutsu_rows':len(table),'comments_map':mapping,'conditions':len(conditions),'skills':len(skills),'statblocks':len(records),'mean_differences_over_half':[{'group':o['group'],'level':o['level'],'rank':r,**o[r]} for o in table for r in 'DCBAS' if abs(o[r]['difference'])>.5]})


if __name__=='__main__':main()
