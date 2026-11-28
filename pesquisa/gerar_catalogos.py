"""Organiza o acervo local; não implementa nem recalcula regras do jogo."""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'pesquisa' / 'fontes'
OUT = ROOT / 'documentacao' / 'anexos'


def read(name):
    return json.loads((SRC / (name + '.json')).read_text(encoding='utf-8'))


def save(name, data):
    (OUT / (name+'.json')).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def md(name, body):
    (OUT / (name+'.md')).write_text(body, encoding='utf-8')


def clean(value):
    return str(value or '').replace('|', '\\|').replace('\n', '<br>')


def rows(slug):
    result = collections.defaultdict(dict)
    for c in read('xlsx_'+slug)['cells']:
        col, n = re.fullmatch(r'([A-Z]+)(\d+)', c['cell']).groups()
        result[int(n)][col] = c.get('value')
    return result


def rank(raw):
    m = re.fullmatch(r'([EDCBAS])(?:[ -]?ranks?)?', str(raw).strip(), re.I)
    return m.group(1).upper() if m else None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    OUT.mkdir(parents=True, exist_ok=True)
    stats = {}
    # Todas as páginas: texto literal + OCR separado, para não perder exceções.
    coverage = ['# Cobertura do acervo\n',
        'Leitura e síntese de regras, com extração de todas as páginas e células preenchidas. '
        'A presença de um texto neste arquivo não certifica sua correção mecânica. '
        'OCR pode repetir o texto digital e introduzir erros. As fichas do Bingo têm OCR especialmente irregular.\n',
        '| Fonte | Página PDF | Página impressa | Início do texto | Texto digital | OCR de imagens |\n|---|---:|---:|---|---:|---:|']
    for alias in ('kage', 'bingo', 'pack1'):
        data = read(alias)
        ocr = {p['pdf_page']:p['text'] for p in read(alias+'_ocr')['pages']}
        chunks = [f'# Fonte integral de consulta: {alias}\n',
            f"Arquivo: [{data['filename']}](../../{data['filename'].replace(' ', '%20')}).\n",
            'Extração de apoio; em conflitos de leitura, conferir o PDF. Blocos de OCR são independentes e não constituem erratas.\n']
        for p in data['pages']:
            n = p['pdf_page']
            chunks += [f'\n<a id="pdf-{n}"></a>\n## Página PDF {n}\n', '```text\n'+p['text'].rstrip()+'\n```\n']
            if ocr.get(n):
                chunks += ['<details><summary>OCR de imagens: conferir antes de usar</summary>\n\n```text\n'+ocr[n]+'\n```\n\n</details>\n']
            printed = str(n-1) if alias=='kage' and n>1 else str(n+5) if alias=='pack1' else '—'
            first = ' / '.join(x.strip() for x in p['text'].splitlines() if x.strip())[:95]
            coverage.append(f'| [{alias}](fonte_{alias}.md#pdf-{n}) | {n} | {printed} | {clean(first)} | {len(p["text"])} | {len(ocr.get(n,""))} |')
        md('fonte_'+alias, '\n'.join(chunks))
        stats[alias+'_pages'] = len(data['pages'])
    md('cobertura', '\n'.join(coverage)+'\n')

    # Conteúdo rico de jutsus: IDs pela fonte e linha, nunca somente pelo nome.
    fields = dict(zip('ABCDEFGHIJK', ('nome','classificacao_original','rank_original','tempo_conjuracao','alcance','duracao','componentes','custo','keywords','descricao','upcast')))
    jutsu = []
    for n, r in rows('jutsumain').items():
        if r.get('A') and r.get('J') and str(r['A']).lower() != 'name':
            obj = {'id':f'xlsx-jutsu-{n:04d}', 'fonte':f'JutsuMain!A{n}:K{n}', **{v:r.get(k) for k,v in fields.items()}, 'rank_normalizado':rank(r.get('C')), 'status':'texto_preservado; sem validação individual de execução'}
            jutsu.append(obj)
    save('jutsus', jutsu)
    parts = ['# Catálogo integral de jutsus da planilha\n',
        f'{len(jutsu)} registros. Texto e custo são os valores armazenados no XLSX local. '
        'Classificação original pode ser um clã; consulte também Keywords. Não aplicar custo normalizado de adversário sobre custo Special. '
        'Não houve revisão mecânica individual de todos os jutsus; cada registro precisa de elegibilidade e interpretação antes de entrar no gerador.\n',
        '| ID | Nome | Rank | Classificação | Fonte |\n|---|---|---|---|---|']
    for o in jutsu:
        parts.append(f'| [{o["id"]}](#{o["id"]}) | {clean(o["nome"])} | {clean(o["rank_original"])} | {clean(o["classificacao_original"])} | {o["fonte"]} |')
    for o in jutsu:
        parts += [f'\n<a id="{o["id"]}"></a>\n## {o["nome"]}\n', f'Fonte: `{o["fonte"]}`; ID: `{o["id"]}`.\n']
        for k in fields.values():
            if k != 'nome' and o.get(k) is not None:
                parts.append(f'**{k.replace("_", " ")}:** {o[k]}\n')
    md('jutsus', '\n'.join(parts))
    names = collections.defaultdict(list)
    for o in jutsu: names[o['nome']].append(o['id'])
    stats['jutsus'] = len(jutsu)
    stats['jutsu_distinct_names'] = len(names)
    stats['jutsu_duplicate_names'] = {k:v for k,v in names.items() if len(v)>1}
    stats['jutsu_ranks_normalized'] = dict(collections.Counter(o['rank_normalizado'] or 'nao_normalizado' for o in jutsu))

    traits, other = [], []
    for n,r in rows('traitsmain').items():
        if not (r.get('B') and r.get('D')): continue
        o = {'id':f'xlsx-trait-{n:04d}', 'fonte':f'TraitsMain!A{n}:J{n}', 'grupo':r.get('A'), 'nome':r.get('B'), 'rank_original':r.get('C'), 'rank_normalizado':rank(r.get('C')), 'descricao':r.get('D'), 'categoria':r.get('E'), 'tipo':r.get('F'), 'colunas_originais':r}
        if o['nome'] in ('Name', 'None') or o['descricao']=='Description' or str(o['tipo']).lower()=='none':
            o['motivo'] = 'Cabeçalho ou opção vazia; não é trait selecionável.'
            other.append(o)
        else: traits.append(o)
    save('traits_planilha', traits)
    save('traits_planilha_excluidos', other)
    parts = ['# Catálogo de traits e passivas da planilha\n',
        f'{len(traits)} registros de conteúdo; {len(other)} cabeçalhos/opções vazias mantidos no JSON de excluídos. '
        'O rank original, a descrição e o tipo são preservados. Rank não normalizado não significa automaticamente proibido: passivas e Class Mods usam outra estrutura. '
        'Não misturar estes traits com os homônimos do Pack 1 sem política de versão.\n',
        '| ID | Nome | Rank original | Grupo | Tipo |\n|---|---|---|---|---|']
    for o in traits:
        parts.append(f'| [{o["id"]}](#{o["id"]}) | {clean(o["nome"])} | {clean(o["rank_original"])} | {clean(o["grupo"])} | {clean(o["tipo"])} |')
    for o in traits:
        parts += [f'\n<a id="{o["id"]}"></a>\n## {o["nome"]}\n', f'Fonte: `{o["fonte"]}`. Grupo: {o["grupo"]}; rank: {o["rank_original"]}; tipo: {o["tipo"]}; categoria: {o["categoria"]}.\n', str(o['descricao'])+'\n']
    md('traits_planilha', '\n'.join(parts))
    stats['traits_planilha'] = len(traits)
    stats['traits_excluidos'] = len(other)
    stats['traits_por_tipo'] = dict(collections.Counter(str(o['tipo']) for o in traits))

    # Role traits no Pack: cabeçalho de nome em caixa alta, seguido por rank.
    pack = read('pack1')['pages']
    alltext, offsets = '', []
    for p in pack[19:]:
        offsets.append((len(alltext),p['pdf_page']))
        alltext += re.sub(r'^\d+\s*\n', '', p['text'])+'\n'
    pattern = re.compile(r'(?m)^([A-Z][A-Z0-9’\' :,&()\-/]+)\s*\n([DCBAS])-Rank\s*\n')
    matches = list(pattern.finditer(alltext))
    roles = ['Striker','Defender','Lurker','Controller','Supporter']
    role_headers = [(m.start(), m[1].title()) for m in re.finditer(r'(?m)^(STRIKER|DEFENDER|LURKER|CONTROLLER|SUPPORTER)\s*$', alltext)]
    packtraits = []
    for i,m in enumerate(matches):
        page = max((p for off,p in offsets if off<=m.start()))
        body = alltext[m.end():matches[i+1].start() if i+1<len(matches) else len(alltext)].strip()
        body = re.sub(r'\n(?:STRIKER|DEFENDER|LURKER|CONTROLLER|SUPPORTER)\s*$', '', body)
        # A ordem do PDF é Striker, Lurker, Defender, Controller, Supporter.
        # Usar o cabeçalho de origem evita inferir role pela função ou por índice.
        role = max((off, title) for off, title in role_headers if off < m.start())[1]
        packtraits.append({'id':f'pack1-trait-{i+1:03d}', 'nome':m[1].strip(), 'rank':m[2], 'role':role, 'pdf_page':page, 'descricao_original':body, 'status':'regra catalogada; conferir condições de seleção no guia'})
    assert len(packtraits)==150, len(packtraits)
    assert collections.Counter(o['role'] for o in packtraits)=={r:30 for r in roles}
    save('traits_pack1',packtraits)
    parts = ['# Os 150 Role Traits do Pack 1\n',
        '30 por role. Texto inglês preservado para evitar perda de exceções na tradução. '
        'Aplicação: mesmo role; Solo pode escolher de todos. A elegibilidade de Minions exige cuidado com a proibição de enhancements de condições. '
        'Consulte o guia para auras, marcas, interceptações, Ambush e conflitos de texto.\n',
        '| ID | Nome | Rank | Role | Página PDF |\n|---|---|---|---|---:|']
    for o in packtraits:
        parts.append(f'| [{o["id"]}](#{o["id"]}) | {o["nome"]} | {o["rank"]} | {o["role"]} | [p. {o["pdf_page"]}](fonte_pack1.md#pdf-{o["pdf_page"]}) |')
    for o in packtraits:
        parts += [f'\n<a id="{o["id"]}"></a>\n## {o["nome"]}\n', f'{o["role"]}; {o["rank"]}-Rank. [Pack 1, PDF p. {o["pdf_page"]}](fonte_pack1.md#pdf-{o["pdf_page"]}).\n',o['descricao_original']+'\n']
    md('traits_pack1','\n'.join(parts))
    stats['traits_pack1'] = len(packtraits)
    stats['traits_pack1_por_rank'] = dict(collections.Counter(o['rank'] for o in packtraits))

    # Todos os quadros/células auxiliares, incluindo rascunhos e conteúdo custom.
    parts = ['# Tabelas, opções e conteúdo auxiliar da planilha\n',
        'Valores armazenados, sem recálculo. Uma célula em branco, um exemplo ou um cabeçalho não é uma regra. '
        'Fórmulas e metadados completos permanecem em `pesquisa/fontes/xlsx_*.json`.\n']
    for slug in ('chartsmain','weapmain','customtraits','customjutsu','customatks_clans','customopen','build_advice_toggles','scratch_sheet'):
        parts += [f'\n## {read("xlsx_"+slug)["sheet"]}\n','| Linha | Células preenchidas |\n|---:|---|']
        for n,r in rows(slug).items():
            parts.append(f'| {n} | '+ '<br>'.join(f'**{k}{n}**: {clean(v)}' for k,v in r.items())+' |')
    md('tabelas_planilha', '\n'.join(parts))

    # Notas/hiperlinks e partes adicionais do pacote OOXML.
    ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    supplemental = {'comments':[],'hyperlinks':[], 'additional_xml_parts':[], 'drawings_text':[]}
    with zipfile.ZipFile(next(ROOT.glob('*.xlsx'))) as z:
        for name in z.namelist():
            if 'comment' in name.lower() and name.endswith('.xml'):
                root=ET.fromstring(z.read(name))
                authors=[a.text for a in root.findall('s:authors/s:author',ns)]
                for c in root.findall('s:commentList/s:comment',ns):
                    supplemental['comments'].append({'part':name, 'cell':c.get('ref'), 'author_id':c.get('authorId'), 'authors':authors, 'text':''.join(t.text or '' for t in c.findall('.//s:t',ns))})
            if name.startswith('xl/worksheets/sheet') and name.endswith('.xml'):
                root=ET.fromstring(z.read(name))
                for h in root.findall('s:hyperlinks/s:hyperlink',ns):
                    supplemental['hyperlinks'].append({'part':name,**h.attrib})
            if name.endswith('.xml') and any(w in name.lower() for w in ('drawing','comment','external')):
                supplemental['additional_xml_parts'].append({'part':name,'xml':z.read(name).decode('utf-8')})
    save('xlsx_complementos',supplemental)
    parts=['# Notas da planilha\n','Notas originais do XLSX. `sheetN.xml` identifica a N-ésima aba na ordem de `xlsx_meta.json`.\n']
    for c in supplemental['comments']:
        parts += [f'## {c["part"]} — {c["cell"]}\n',c['text']+'\n']
    md('notas_planilha','\n'.join(parts))
    stats['xlsx_comments']=len(supplemental['comments'])
    stats['xlsx_hyperlinks']=len(supplemental['hyperlinks'])
    stats['xlsx_sheets']=len(read('xlsx_meta')['sheets'])
    stats['xlsx_cells']=sum(s['cells'] for s in read('xlsx_meta')['sheets'])
    stats['xlsx_formulas']=sum(s['formulas'] for s in read('xlsx_meta')['sheets'])
    save('estatisticas',stats)
    print(json.dumps(stats, ensure_ascii=False, indent=2))


if __name__=='__main__': main()
