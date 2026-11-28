"""Linha de comando do Bingo: criar fichas a partir de uma descrição e organizá-las em sessões.

Exemplos (na pasta do projeto):
  python -m criador.cli criar npc.json --saida ficha.json --salvar --sessao "Sessão 04" --uso vai
  python -m criador.cli sessao "Sessão 04" --semente IBUKI-S04-TOMA --uso vai --nota "Cena 3"
  python -m criador.cli sessoes
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from copy import deepcopy
from pathlib import Path

from . import engine
from .server import Store, validate_npc

NARRATIVE = ('title', 'occupation', 'appearance', 'voice', 'goal', 'bond', 'secret', 'fear',
             'quote', 'hook', 'tactics', 'retreat', 'notes', 'campaign', 'tags')
TOLERATED = {'Conjuração demorada ou especial: escolha manual.'}


def build(spec, allow_warnings=False):
    """Generate a sheet from a spec: engine base, optional manual kit, authored narrative."""
    if not isinstance(spec, dict) or not isinstance(spec.get('config'), dict):
        raise ValueError('Cada ficha precisa de um objeto "config".')
    config = dict(spec['config'])
    config.setdefault('jutsuSource', 'jiraya')
    if spec.get('name'): config['name'] = spec['name']
    if not config.get('name'): raise ValueError('Informe "name" na ficha ou em "config".')
    plain = unicodedata.normalize('NFD', config['name']).encode('ascii', 'ignore').decode().upper()
    seed = spec.get('seed') or 'CLI-' + re.sub(r'[^A-Z0-9]+', '-', plain).strip('-')
    npc = engine.generate({'seed': seed, 'config': config})
    warnings = []
    if spec.get('jutsus') is not None:
        # Explicit choices replace the drawn kit; the profile's basic attack stays.
        npc['actions'] = [a for a in npc['actions'] if a.get('sourceKind') != 'book']
        for catalog_id in spec['jutsus']:
            result = engine.add_jutsu({'npc': npc, 'id': catalog_id})
            extra = [w for w in result['warnings'] if w not in TOLERATED]
            if extra: warnings.append(f"{catalog_id}: {' '.join(extra)}")
            npc['actions'].append(result['action'])
        npc.pop('jutsuSelection', None)
    if spec.get('tracos') is not None:
        wanted = list(spec['tracos'])
        found = {t['id']: t for t in npc['traits']}
        missing = [t for t in wanted if t not in found]
        if missing: raise ValueError(f"Traços fora do sorteio desta configuração: {', '.join(missing)}. Use os ids sugeridos por 'criar' sem a lista.")
        npc['traits'] = [dict(found[t], review='manual') for t in wanted]
    if warnings and not allow_warnings:
        raise ValueError('Jutsus fora dos filtros do perfil:\n  ' + '\n  '.join(warnings) + '\nAjuste a escolha ou use --permitir-avisos.')
    for key in NARRATIVE:
        if key in spec: npc[key] = spec[key]
    npc['name'] = config['name']
    npc.pop('reviewNotes', None)
    npc['combat'] = {}
    ready = validate_npc(npc)
    ready['combat'] = {}
    return ready, warnings


def specs(payload):
    return payload['npcs'] if isinstance(payload, dict) and isinstance(payload.get('npcs'), list) else [payload]


def save_by_seed(store, npc):
    """Update the sheet with the same seed instead of creating a duplicate."""
    existing = next((n for n in store.all() if n.get('seed') == npc['seed']), None)
    data = deepcopy(npc)
    if existing:
        data.update(id=existing['id'], createdAt=existing.get('createdAt'), favorite=existing.get('favorite', False))
    saved = store.save(data)
    return saved, bool(existing)


def find_session(store, label, create=False):
    number = re.search(r'\d+', label or '')
    for session in store.all_sessions():
        if ' '.join(session['name'].split()).lower() == ' '.join(label.split()).lower(): return session
        if number and session.get('number') == int(number.group()): return session
    if not create: raise ValueError(f'Sessão não encontrada: {label}. Use --criar-sessao.')
    return {'entity': 'session', 'schemaVersion': 1, 'name': label, 'number': int(number.group()) if number else None,
            'status': 'planejada', 'entries': []}


def add_to_session(store, label, npc, use, note, create):
    session = find_session(store, label, create)
    entries = [e for e in session['entries'] if e.get('seed') != npc['seed'] and e.get('npcId') != npc.get('id')]
    previous = next((e for e in session['entries'] if e.get('seed') == npc['seed'] or e.get('npcId') == npc.get('id')), {})
    entries.append({'npcId': npc.get('id'), 'seed': npc['seed'], 'use': use or previous.get('use', 'pode'),
                    'note': note if note is not None else previous.get('note', '')})
    session['entries'] = entries
    return store.save_session(session)


def summary(npc):
    c, s = npc['config'], npc['stats']
    ceiling = engine.RANKS[engine.highest_rank(c)]
    ranks = [a['rank'] for a in npc['actions'] if a.get('sourceKind') == 'book']
    kind = 'narrativa' if c['kind'] == 'story' else f"{c['class']} {c['level']}/{c['rank']} · {c['role']}"
    line = f"{npc['name']} [{npc['seed']}] · {kind} · PV {s['hp']} CP {s['cp']} CA {s['ac']}"
    if ranks: line += f" · jutsus {'/'.join(ranks)} (teto {ceiling}, {ranks.count(ceiling)} no teto)"
    if npc['traits']: line += f" · traços {', '.join(t['name'] + ' ' + str(t.get('rank', '')) for t in npc['traits'])}"
    return line


def main(argv=None):
    parser = argparse.ArgumentParser(prog='python -m criador.cli', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dados', type=Path, default=engine.ROOT / 'dados', help='Pasta do banco (padrão: dados).')
    sub = parser.add_subparsers(dest='command', required=True)
    create = sub.add_parser('criar', help='Gera fichas a partir de um JSON de descrição.')
    create.add_argument('arquivo', type=Path, help='JSON com uma ficha ou {"npcs": [...]}.')
    create.add_argument('--saida', type=Path, help='Grava {"npcs": [...]} pronto para importar.')
    create.add_argument('--salvar', action='store_true', help='Salva no banco do Bingo (atualiza a mesma semente).')
    create.add_argument('--sessao', help='Inclui as fichas nesta sessão (nome ou número).')
    create.add_argument('--uso', choices=('vai', 'pode'), help='Uso na sessão (padrão: pode).')
    create.add_argument('--nota', help='Nota da ficha na sessão.')
    create.add_argument('--criar-sessao', action='store_true', help='Cria a sessão se ela não existir.')
    create.add_argument('--permitir-avisos', action='store_true', help='Aceita jutsus fora dos filtros do perfil.')
    session = sub.add_parser('sessao', help='Inclui fichas já salvas em uma sessão.')
    session.add_argument('nome')
    session.add_argument('--semente', action='append', required=True, help='Semente da ficha; repita para várias.')
    session.add_argument('--uso', choices=('vai', 'pode'))
    session.add_argument('--nota')
    session.add_argument('--criar-sessao', action='store_true')
    sub.add_parser('sessoes', help='Lista as sessões e suas fichas.')
    args = parser.parse_args(argv)

    if args.command == 'criar':
        if args.sessao and not args.salvar: parser.error('--sessao exige --salvar: a sessão aponta para fichas do banco.')
        payload = json.loads(args.arquivo.read_text(encoding='utf-8'))
        built = [build(spec, args.permitir_avisos) for spec in specs(payload)]
        npcs = [npc for npc, _ in built]
        for npc, warnings in built:
            print('OK ' + summary(npc))
            for warning in warnings: print('   aviso: ' + warning)
        if args.saida:
            args.saida.write_text(json.dumps({'npcs': npcs}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
            print(f'Arquivo: {args.saida}')
        if args.salvar:
            store = Store(args.dados)
            for npc in npcs:
                saved, updated = save_by_seed(store, npc)
                print(f"{'Atualizada' if updated else 'Salva'} no Bingo: {saved['name']}")
                if args.sessao:
                    result = add_to_session(store, args.sessao, saved, args.uso, args.nota, args.criar_sessao)
                    print(f"   Sessão {result['name']}: {args.uso or 'pode'}")
        return 0
    store = Store(args.dados)
    if args.command == 'sessao':
        by_seed = {}
        for npc in store.all(): by_seed.setdefault(npc.get('seed'), npc)
        for seed in args.semente:
            npc = by_seed.get(seed)
            if not npc: raise SystemExit(f'Ficha não encontrada no banco: {seed}. Importe ou crie antes.')
            result = add_to_session(store, args.nome, npc, args.uso, args.nota, args.criar_sessao)
            print(f"{npc['name']} → {result['name']} ({args.uso or 'pode'})")
        return 0
    npcs = {n['id']: n for n in store.all()}
    by_seed = {n.get('seed'): n for n in npcs.values()}
    for s in store.all_sessions():
        print(f"{s['name']} (nº {s.get('number')}, {s['status']}) — {len(s['entries'])} ficha(s)")
        for e in s['entries']:
            npc = npcs.get(e['npcId']) or by_seed.get(e['seed'])
            print(f"   [{e['use']}] {npc['name'] if npc else 'FORA DO ARQUIVO ' + str(e['seed'])}{' — ' + e['note'] if e['note'] else ''}")
    return 0


if __name__ == '__main__':
    try: sys.exit(main())
    except ValueError as exc: sys.exit(f'Erro: {exc}')
