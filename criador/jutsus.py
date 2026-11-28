"""Named jutsus from the supplied Jiraya PDF; prose is never executed as rules."""
from __future__ import annotations

import json
import hashlib
import re
from copy import deepcopy
from pathlib import Path
from .resumos_jutsus import quick_summary
from .taticas_jutsus import profile as tactical_profile, assemble

ANN = Path(__file__).resolve().parent.parent / 'documentacao/anexos'
CATALOG = json.loads((ANN / 'jutsus_jiraya.json').read_text(encoding='utf-8'))
TRANSLATIONS = {x['id']:x for x in json.loads((ANN/'jutsus_jiraya_pt.json').read_text(encoding='utf-8'))} if (ANN/'jutsus_jiraya_pt.json').exists() else {}
for entry in CATALOG:
    translation = TRANSLATIONS.get(entry['id'], {})
    if translation.get('source_sha256') == hashlib.sha256(entry['texto_original'].encode()).hexdigest():
        entry.update(translation)
    entry['resumo'] = quick_summary(entry)
    entry['tactical'] = tactical_profile(entry)
BY_ID = {j['id']: j for j in CATALOG}
RANKS = 'EDCBAS'
STYLES = ('Auto', 'Ninjutsu', 'Genjutsu', 'Taijutsu', 'Bukijutsu')
RELEASES = {'Fogo': 'Fire Release', 'Água': 'Water Release', 'Vento': 'Wind Release', 'Terra': 'Earth Release', 'Raio': 'Lightning Release'}
DEFAULTS = dict(jutsuSource='jiraya', jutsuStyle='Auto', jutsuCount=0, jutsuMedical=False,
                jutsuSealing=False, jutsuWeapons=False, jutsuTools=False, jutsuAdvanced=False)
KEYS = tuple(DEFAULTS)


def normalize(options):
    c = {k: options.get(k, v) for k, v in DEFAULTS.items()}
    if c['jutsuSource'] not in ('jiraya', 'freeform'):
        raise ValueError('Fonte de jutsus inválida.')
    if c['jutsuStyle'] not in STYLES:
        raise ValueError('Disciplina de jutsus inválida.')
    value = c['jutsuCount']
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 12 or int(value) != value:
        raise ValueError('Quantidade de jutsus: use um inteiro entre 0 (automática) e 12.')
    c['jutsuCount'] = int(value)
    for key in KEYS[3:]:
        if not isinstance(c[key], bool):
            raise ValueError(f'Opção de jutsu inválida: {key}.')
    return c


def existing_config(npc):
    """Older records retain their original freeform method until explicitly converted."""
    value = npc.get('config', {})
    if not isinstance(value, dict): raise ValueError('Configuração inválida.')
    config = dict(value)
    config.setdefault('jutsuSource', 'freeform')
    return config


def reasons(j, c, s, max_rank):
    """Conservative selection filters, not proof of every prerequisite in the prose."""
    result = []
    keywords = j['keywords'].lower()
    components = j['componentes']
    if RANKS.index(j['rank']) > RANKS.index(max_rank): result.append('Rank acima do limite do perfil.')
    if c['class'] == 'Minion' and j['rank'] not in 'DC': result.append('Lacaio: seleção automática apenas D ou C.')
    if c['jutsuStyle'] != 'Auto' and c['jutsuStyle'] != j['classificacao_original']: result.append('Outra disciplina.')
    for element, release in RELEASES.items():
        if release.lower() in (j['nome'] + ' ' + keywords).lower() and c['element'] != element:
            result.append(f'Exige natureza {element}.')
    for token, option, label in [('medical', 'jutsuMedical', 'Medical'), ('fuinjutsu', 'jutsuSealing', 'Fuinjutsu')]:
        if token in keywords and not c[option]: result.append(f'{label} não incluído nas opções.')
    if re.search(r'\bW\b', components) and not c['jutsuWeapons']: result.append('Exige arma; opção de armas desativada.')
    if re.search(r'\b(?:NT|CS)\b', components) and not c['jutsuTools']: result.append('Exige ferramentas/selos; opção desativada.')
    if re.search(r'kinjutsu|finisher|combo|combination|chain', keywords) and not c['jutsuAdvanced']:
        result.append('Técnica avançada ou com combinação; opção desativada.')
    if j['tactical']['requiresSetup']:
        result.append('Exige postura ativa ou outros jutsus conhecidos: escolha manual após conferir os pré-requisitos.')
    if j['custo_numerico'] is None: result.append('Custo especial ou com recursos adicionais: escolha manual.')
    elif c['class'] != 'Minion' and j['custo_numerico'] > s['cp']: result.append('Custo maior que a reserva máxima de chakra.')
    if not re.search(r'action|reaction|full turn', j['tempo_conjuracao'], re.I):
        result.append('Conjuração demorada ou especial: escolha manual.')
    return result


def to_action(j, c, s, manual=False):
    minion = c['class'] == 'Minion' and j['rank'] in 'DC' and j['custo_numerico'] is not None
    description = j.get('descricao_pt',j['descricao'])
    description += f'\n\nCusto no livro: {j.get("custo_pt",j["custo"])}\nComponentes: {j["componentes"]}\nDuração: {j.get("duracao_pt",j["duracao"])}\nPalavras-chave: {j["keywords"]}'
    if j['upcast']: description += '\n\n' + j.get('upcast_pt',j['upcast'])
    if minion: description += '\n\nPerfil do adversário (Pack 1): um jutsu D/C gratuito por turno. O custo original acima não foi alterado no catálogo.'
    return dict(id=j['id'], catalogId=j['id'], name=j.get('nome_pt',j['nome']), originalName=j['nome'], type=j['classificacao_original'], rank=j['rank'],
                activation=j.get('tempo_conjuracao_pt',j['tempo_conjuracao']), range=j.get('alcance_pt',j['alcance']), duration=j.get('duracao_pt',j['duracao']), components=j['componentes'],
                keywords=[x.strip() for x in j['keywords'].split(',')], baseCost=j['custo'],
                cost=0 if minion else j['custo_numerico'], minionFree=minion,
                damage=None, attack=None, dc=None, description=description, quickSummary=j['resumo'],
                source=j['fonte'], sourcePage=j['pdf_page'], sourceEndPage=j['pdf_end_page'], sourceId='jiraya',
                sourceKind='book', review='manual' if manual else 'book', originalText=j['texto_original'],
                originalDescription=j['texto_original'], translationVersion='pt-1' if j.get('descricao_pt') else None,
                translationMethod='Tradução automática local com glossário; revisão pontual.')


def select(c, s, rng, max_rank):
    count = 1 if c['class'] == 'Minion' else c['jutsuCount'] or {1: 3, 2: 5, 3: 7}[c['complexity']]
    candidates = [j for j in CATALOG if not reasons(j, c, s, max_rank)]
    preferred = {'Striker': 'Taijutsu', 'Defender': 'Taijutsu', 'Lurker': 'Ninjutsu', 'Controller': 'Ninjutsu', 'Supporter': 'Genjutsu', 'Solo': 'Ninjutsu'}[c['role']]
    def weight(j):
        value = 1 + (3 if j['classificacao_original'] == preferred else 0)
        if RELEASES.get(c['element'], '\0') in j['keywords']: value += 3
        if c['role'] == 'Supporter' and 'Medical' in j['keywords']: value += 5
        return value
    kit, composition = assemble(c, s, rng, candidates, max_rank, weight, count)
    chosen = [to_action(j,c,s) for j in kit]
    return chosen, dict(source='jiraya', available=len(candidates), requested=count, selected=len(chosen), maxRank=max_rank,
                        **composition,
                        notice='Filtros de seleção do projeto. Confira pré-requisitos, armas, gatilhos, concentração e efeitos no texto original. Custos especiais e conjuração demorada ficam na escolha manual.')


def canonicalize(action, c, s):
    """Imported unmodified book entries must match the local source, not arbitrary payload text."""
    if action.get('sourceKind') != 'book': return action
    j = BY_ID.get(action.get('catalogId'))
    if not j: raise ValueError('Jutsu do Jiraya não encontrado no catálogo local.')
    return to_action(j, c, s, manual=action.get('review') == 'manual')


def localize(data):
    """Refresh book presentation in old drafts without regenerating or resetting resources."""
    if not isinstance(data,dict):raise ValueError('Ficha ou encontro inválido.')
    result=deepcopy(data)
    npcs=result.get('npcs') if result.get('entity')=='encounter' else [result]
    if not isinstance(npcs,list) or len(npcs)>24:raise ValueError('Encontro inválido.')
    for npc in npcs:
        if not isinstance(npc,dict) or not isinstance(npc.get('actions'),list) or len(npc['actions'])>150:
            raise ValueError('Ações da ficha inválidas.')
        c=existing_config(npc)
        for i,a in enumerate(npc['actions']):
            if not isinstance(a,dict):raise ValueError('Ação inválida.')
            if a.get('sourceKind')=='book':
                # Only localization fields are updated, including the read-only summary.
                fresh=canonicalize(a,c,npc.get('stats',{}))
                for key in ('name','originalName','activation','range','duration','description','originalDescription',
                            'originalText','quickSummary','translationVersion','translationMethod'):
                    a[key]=fresh[key]
    return result
