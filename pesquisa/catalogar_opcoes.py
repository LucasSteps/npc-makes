"""Expõe os menus observados no snapshot sem afirmar sua legalidade universal."""
from gerar_catalogos import *
from openpyxl.utils.cell import range_boundaries, coordinate_to_tuple


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    meta=read('xlsx_meta')
    named={x['name']:x['reference'] for x in meta['defined_names']}
    sheets={x['sheet']:read('xlsx_'+x['slug']) for x in meta['sheets']}

    def resolve(ref):
        if ref in named:ref=named[ref]
        if ref.startswith('"'):
            literal=''.join(re.findall(r'"([^"]*)"',ref))
            return [{'value':s,'source':'lista literal'} for s in literal.split(',')]
        if '!' not in ref:return []
        sheet,coords=ref.rsplit('!',1);sheet=sheet.strip("'")
        bounds=range_boundaries(coords.replace('$',''))
        result=[]
        for c in sheets[sheet]['cells']:
            row,col=coordinate_to_tuple(c['cell'])
            if bounds[0]<=col<=bounds[2] and bounds[1]<=row<=bounds[3] and c.get('value') not in (None,''):
                result.append({'value':c['value'],'source':sheet+'!'+c['cell']})
        return result

    menus=[]
    targets={'G4':'Tamanho','K4':'Classe de adversário','O4':'Clã/tipo','S4':'Rank de adversário','W4':'Role','AA4':'Nível','AE4':'Quantidade de participantes','AI4':'Afiliação','AO4':'Class Mod','N14':'Armadura','AJ9:AJ11 AL13:AL15':'Atributo de ataque/conjuração','AK9:AK11':'Armas','C19:C24 C101:C106':'Perícias','V92':'Grau de opção especial','AW4':'Tema visual da ficha'}
    for v in sheets['Adversary']['validations']:
        cell=v['attributes'].get('sqref')
        if cell in targets:menus.append({'name':targets[cell],'cell':'Adversary!'+cell,'reference':v['formula1'],'options':resolve(v['formula1'])})
    save('opcoes_planilha',menus)
    parts=['# Menus e opções observados na planilha\n',
        'Esta é a lista de escolhas do XLSX local, com referência de célula. '
        '**Menu não é regra de elegibilidade.** Entradas comunitárias, Test, None, conteúdo experimental e níveis auxiliares são preservados, mas não ficam automaticamente habilitados no futuro gerador. '
        'O Pack 1 possui outras regras de role/classe; consulte o guia.\n']
    for menu in menus:
        parts += [f'\n## {menu["name"]}\n',f'Campo: `{menu["cell"]}`. Origem: `{menu["reference"]}`. {len(menu["options"])} células/opções preenchidas.\n','| Opção | Fonte |\n|---|---|']
        for o in menu['options']:parts.append(f'| {clean(o["value"])} | {o["source"]} |')
    md('opcoes_planilha','\n'.join(parts)+'\n')
    print({m['name']:len(m['options']) for m in menus})


if __name__=='__main__':main()
