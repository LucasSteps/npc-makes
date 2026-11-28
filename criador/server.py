"""Servidor local do Bingo. Python 3.10+, sem dependências externas."""
from __future__ import annotations

import argparse
import html
import json
import mimetypes
import re
import sqlite3
import sys
import threading
import uuid
import webbrowser
from contextlib import contextmanager
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
from urllib.request import urlopen

from . import engine, encounters, workshop

ROOT = engine.ROOT
WEB = Path(__file__).parent / 'web'
PDFS = {'pack': 'Bingo Book Pack 1 - Adversaries - Class, Freeform, Roles, Role Traits.pdf',
        'bingo': 'Naruto 5e - Bingo Book - Copia.pdf', 'kage': 'Official Naruto 5e Kage Guide - Copia.pdf', 'jiraya': 'Jutsus-Jiraya.pdf'}
DOCS = {'guia': ROOT / 'GUIA_CRIACAO_NPCS_NARUTO_5E.md',
        'melhorias': ROOT / 'criador/MELHORIAS_MESTRE.md',
        'jutsus': ROOT / 'criador/JUTSUS_JIRAYA.md',
        'encontros': ROOT / 'criador/PERFIL_ENCONTROS.md',
        'perfil': ROOT / 'criador/PERFIL_MESA_1.md',
        'divergencias': ROOT / 'documentacao/DIVERGENCIAS_E_LACUNAS.md',
        'opcoes': ROOT / 'documentacao/OPCOES_DE_CAMPANHA.md'}


def now():
    return datetime.now(timezone.utc).isoformat()


def validate_npc(data):
    if not isinstance(data, dict) or data.get('schemaVersion') != 1 or data.get('profile') != engine.PROFILE:
        raise ValueError('Arquivo incompatível. Importe uma ficha ou backup do Bingo Mesa 1.0.')
    if not isinstance(data.get('name'), str) or not data['name'].strip() or len(data['name']) > 90:
        raise ValueError('A ficha precisa de um nome de até 90 caracteres.')
    config = engine.normalize(engine.jutsus.existing_config(data), __import__('random').Random(0))
    for key,limit in (('tags',250),('campaign',90)):
        if not isinstance(data.get(key,''),str) or len(data.get(key,''))>limit:raise ValueError(f'Campo inválido: {key}.')
    # Keep editable content, but bound its shape before it reaches the interface.
    for key in ('actions', 'traits'):
        if not isinstance(data.get(key), list) or len(data[key]) > 150:
            raise ValueError('A ficha excede o limite de 150 ações ou traços.')
        if any(not isinstance(x, dict) or not isinstance(x.get('name'), str) or not isinstance(x.get('description'), str) for x in data[key]):
            raise ValueError(f'Conteúdo inválido em {key}.')
        for entry in data[key]:
            for number in ('attack', 'dc', 'cost', 'attacks', 'sourcePage'):
                if entry.get(number) is not None:
                    if not isinstance(entry[number], (int, float)):
                        raise ValueError(f'Valor numérico inválido: {number}.')
                    engine.integer(entry[number], -100 if number == 'attack' else 0, 100000, number)
            if len(entry['name']) > 250 or len(entry['description']) > 100000:
                raise ValueError('Texto de ação ou traço muito extenso.')
    for key in ('title', 'occupation', 'goal', 'secret', 'hook', 'appearance', 'voice', 'fear', 'bond', 'quote', 'notes', 'tactics', 'retreat'):
        if not isinstance(data.get(key, ''), str) or len(data.get(key, '')) > 12000:
            raise ValueError(f'Texto inválido: {key}.')
    expected = engine.stats(config)
    # Derived numbers never come from an imported file.
    data = dict(data, stats=expected, config=config)
    data['actions'] = [engine.jutsus.canonicalize(a, config, expected) for a in data['actions']]
    combat = data.get('combat', {})
    if not isinstance(combat, dict): raise ValueError('Estado de combate inválido.')
    clean = {k: engine.integer(combat.get(k, default), low, high, k) for k, default, low, high in (
        ('hp', expected['hp'], 0, expected['hp']), ('cp', expected['cp'], 0, expected['cp']),
        ('tenacity', expected['tenacity'], 0, expected['tenacity']), ('tempHp', 0, 0, 100000),
        ('round', 1, 1, 9999), ('phase', 1, 1, 3))}
    conditions = combat.get('conditions', [])
    logs = combat.get('log', [])
    if not isinstance(conditions, list) or not isinstance(logs, list): raise ValueError('Registro de combate inválido.')
    clean.update(conditions=[str(x)[:60] for x in conditions[:30]], log=[str(x)[:300] for x in logs[:40]])
    data.update(combat=clean, favorite=bool(data.get('favorite')), seed=engine.text_limit(data.get('seed'), 100))
    return data


def validate_encounter(data):
    if not isinstance(data,dict) or data.get('entity')!='encounter' or data.get('schemaVersion')!=1 or data.get('profile')!=encounters.PROFILE:
        raise ValueError('Arquivo de encontro incompatível.')
    data=dict(data);data['config']=encounters.normalize(data.get('config',{}))
    for key,limit in (('tags',250),('campaign',90)):
        if not isinstance(data.get(key,''),str) or len(data.get(key,''))>limit:raise ValueError(f'Campo inválido: {key}.')
    if not isinstance(data.get('name'),str) or not data['name'].strip() or len(data['name'])>90:
        raise ValueError('O encontro precisa de um nome de até 90 caracteres.')
    if not isinstance(data.get('npcs'),list) or not 1<=len(data['npcs'])<=24:
        raise ValueError('O encontro precisa ter de 1 a 24 adversários.')
    data['npcs']=[validate_npc(n) for n in data['npcs']]
    for n in data['npcs']:
        if n['config']['players']!=len(data['config']['party']):
            raise ValueError('A quantidade de jogadores das fichas deve corresponder à do encontro.')
    for key in ('objective','terrain','twist','notes'):
        if not isinstance(data.get(key,''),str) or len(data.get(key,''))>12000:raise ValueError(f'Texto inválido: {key}.')
    data['analysis']=encounters.analyze(data['config']['party'],data['npcs'],data['config']['difficulty'])
    return data


SESSION_USES = ('vai', 'pode')
SESSION_STATUSES = ('planejada', 'jogada')


def validate_session(data):
    if not isinstance(data,dict) or data.get('entity')!='session' or data.get('schemaVersion')!=1:
        raise ValueError('Arquivo de sessão incompatível.')
    if not isinstance(data.get('name'),str) or not data['name'].strip() or len(data['name'])>90:
        raise ValueError('A sessão precisa de um nome de até 90 caracteres.')
    number=data.get('number')
    if number is not None and (isinstance(number,bool) or not isinstance(number,int) or not 0<=number<=9999):
        raise ValueError('Número de sessão inválido.')
    status=data.get('status','planejada')
    if status not in SESSION_STATUSES:raise ValueError('Situação de sessão inválida.')
    for key,limit in (('date',40),('campaign',90),('notes',12000)):
        if not isinstance(data.get(key,''),str) or len(data.get(key,''))>limit:raise ValueError(f'Campo inválido: {key}.')
    entries=data.get('entries',[])
    if not isinstance(entries,list) or len(entries)>300:raise ValueError('A sessão aceita até 300 fichas.')
    clean=[];seen=set()
    for entry in entries:
        if not isinstance(entry,dict):raise ValueError('Ficha de sessão inválida.')
        npc_id=entry.get('npcId') or None
        seed=engine.text_limit(entry.get('seed'),100) or None
        if npc_id is not None and not re.fullmatch(r'[a-f0-9-]{36}',str(npc_id)):raise ValueError('Identificador de ficha inválido.')
        if not npc_id and not seed:raise ValueError('Cada ficha da sessão precisa de identificador ou semente.')
        if entry.get('use','pode') not in SESSION_USES:raise ValueError('Uso de ficha inválido: escolha vai ou pode.')
        note=entry.get('note','')
        if not isinstance(note,str) or len(note)>500:raise ValueError('Nota de ficha muito extensa.')
        key=npc_id or f'seed:{seed}'
        if key in seen:continue
        seen.add(key);clean.append({'npcId':npc_id,'seed':seed,'use':entry.get('use','pode'),'note':note})
    return dict(data,name=data['name'].strip(),number=number,status=status,entries=clean)


class Store:
    def __init__(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        self.path = directory / 'bingo.sqlite3'
        with self.connect() as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('CREATE TABLE IF NOT EXISTS npcs (id TEXT PRIMARY KEY, body TEXT NOT NULL, updated TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS encounters (id TEXT PRIMARY KEY, body TEXT NOT NULL, updated TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS models (id TEXT PRIMARY KEY, body TEXT NOT NULL, updated TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, body TEXT NOT NULL, updated TEXT NOT NULL)')

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=10)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def all(self):
        with self.connect() as db:
            return [json.loads(r[0]) for r in db.execute('SELECT body FROM npcs ORDER BY updated DESC')]

    def get(self, ident):
        with self.connect() as db:
            row = db.execute('SELECT body FROM npcs WHERE id=?', (ident,)).fetchone()
        return json.loads(row[0]) if row else None

    def save(self, data, db=None):
        data = validate_npc(data)
        ident = data.get('id') or str(uuid.uuid4())
        if not re.fullmatch(r'[a-f0-9-]{36}', str(ident)): raise ValueError('Identificador inválido.')
        stamp = now()
        data.update(id=ident, createdAt=data.get('createdAt') or stamp, updatedAt=stamp)
        args = (ident, json.dumps(data, ensure_ascii=False), stamp)
        if db is not None:
            db.execute('INSERT INTO npcs VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body, updated=excluded.updated', args)
        else:
            with self.connect() as conn:
                conn.execute('INSERT INTO npcs VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body, updated=excluded.updated', args)
        return data

    def delete(self, ident):
        with self.connect() as db:
            return db.execute('DELETE FROM npcs WHERE id=?', (ident,)).rowcount > 0

    def all_encounters(self):
        with self.connect() as db:
            return [json.loads(row[0]) for row in db.execute('SELECT body FROM encounters ORDER BY updated DESC')]

    def save_encounter(self,data,db=None):
        data=validate_encounter(data);ident=data.get('id') or str(uuid.uuid4());stamp=now()
        if not re.fullmatch(r'[a-f0-9-]{36}',str(ident)):raise ValueError('Identificador de encontro inválido.')
        data.update(id=ident,createdAt=data.get('createdAt') or stamp,updatedAt=stamp)
        args=(ident,json.dumps(data,ensure_ascii=False),stamp)
        sql='INSERT INTO encounters VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body,updated=excluded.updated'
        if db is not None:db.execute(sql,args)
        else:
            with self.connect() as conn:conn.execute(sql,args)
        return data

    def delete_encounter(self,ident):
        with self.connect() as db:
            return db.execute('DELETE FROM encounters WHERE id=?',(ident,)).rowcount>0

    def import_bundle(self,payload):
        sessions=[]
        if isinstance(payload,dict) and payload.get('entity')=='encounter':
            npc_entries=[];encounter_entries=[payload]
        elif isinstance(payload,dict) and payload.get('entity')=='session':
            npc_entries=[];encounter_entries=[];sessions=[payload]
        elif isinstance(payload,dict) and ('encounters' in payload or 'models' in payload or 'sessions' in payload):
            npc_entries=payload.get('npcs',[]);encounter_entries=payload.get('encounters',[]);sessions=payload.get('sessions',[])
        else:return {'count':self.import_data(payload),'encounters':0}
        models=payload.get('models',[]) if isinstance(payload,dict) else []
        if not all(isinstance(x,list) for x in (npc_entries,encounter_entries,models,sessions)) or not 1<=len(npc_entries)+len(encounter_entries)+len(models)+len(sessions)<=1000:
            raise ValueError('O backup deve conter entre 1 e 1.000 registros.')
        npcs=[validate_npc(n) for n in npc_entries];encs=[validate_encounter(n) for n in encounter_entries]
        models=[workshop.validate_model(m) for m in models];sessions=[validate_session(s) for s in sessions]
        with self.connect() as db:
            imported={}
            for n in npcs:
                original=n.pop('id',None);saved=self.save(n,db)
                if original:imported[original]=saved['id']
            for n in encs:
                n.pop('id',None);self.save_encounter(n,db)
            for m in models:
                m.pop('id',None);self.save_model(m,db)
            for s in sessions:
                # Imported NPCs receive new ids; relink by the old id, then by seed.
                s['entries']=[dict(e,npcId=imported.get(e['npcId'])) if e['npcId'] else e for e in s['entries']]
                s.pop('id',None);self.save_session(s,db)
        result={'count':len(npcs),'encounters':len(encs)}
        if models:result['models']=len(models)
        if sessions:result['sessions']=len(sessions)
        return result

    def all_sessions(self):
        with self.connect() as db:
            rows=[json.loads(r[0]) for r in db.execute('SELECT body FROM sessions')]
        return sorted(rows,key=lambda s:(s.get('number') is None,-(s.get('number') or 0),s.get('name','')))

    def save_session(self,data,db=None):
        data=validate_session(data);ident=data.get('id') or str(uuid.uuid4());stamp=now()
        if not re.fullmatch(r'[a-f0-9-]{36}',str(ident)):raise ValueError('Identificador de sessão inválido.')

        def write(conn):
            npcs=[json.loads(r[0]) for r in conn.execute('SELECT body FROM npcs ORDER BY updated DESC')]
            by_id={n['id']:n for n in npcs};by_seed={}
            for n in npcs:by_seed.setdefault(n.get('seed'),n)
            for entry in data['entries']:
                found=by_id.get(entry['npcId']) or by_seed.get(entry['seed'])
                if found:entry.update(npcId=found['id'],seed=found.get('seed') or entry['seed'])
            data.update(id=ident,createdAt=data.get('createdAt') or stamp,updatedAt=stamp)
            conn.execute('INSERT INTO sessions VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body,updated=excluded.updated',
                         (ident,json.dumps(data,ensure_ascii=False),stamp))
        if db is not None:write(db)
        else:
            with self.connect() as conn:write(conn)
        return data

    def delete_session(self,ident):
        with self.connect() as db:return db.execute('DELETE FROM sessions WHERE id=?',(ident,)).rowcount>0

    def all_models(self):
        with self.connect() as db:return [json.loads(r[0]) for r in db.execute('SELECT body FROM models ORDER BY updated DESC')]

    def save_model(self,data,db=None):
        data=workshop.validate_model(data);ident=data.get('id') or str(uuid.uuid4());stamp=now()
        if not re.fullmatch(r'[a-f0-9-]{36}',str(ident)):raise ValueError('Identificador de modelo inválido.')
        data.update(id=ident,createdAt=data.get('createdAt') or stamp,updatedAt=stamp)
        args=(ident,json.dumps(data,ensure_ascii=False),stamp)
        sql='INSERT INTO models VALUES (?,?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body,updated=excluded.updated'
        if db is not None:db.execute(sql,args)
        else:
            with self.connect() as conn:conn.execute(sql,args)
        return data

    def delete_model(self,ident):
        with self.connect() as db:return db.execute('DELETE FROM models WHERE id=?',(ident,)).rowcount>0

    def import_data(self, payload):
        entries = payload.get('npcs') if isinstance(payload, dict) and 'npcs' in payload else [payload]
        if not isinstance(entries, list) or not 1 <= len(entries) <= 1000:
            raise ValueError('O backup deve conter entre 1 e 1.000 fichas.')
        # Validate every record first, and import as copies so existing work is preserved.
        validated = [validate_npc(x) for x in entries]
        with self.connect() as db:
            for data in validated:
                data.pop('id', None)
                self.save(data, db)
        return len(validated)


class Handler(BaseHTTPRequestHandler):
    server_version = 'Bingo/2.2'

    def log_message(self, fmt, *args):
        if args and str(args[1] if len(args) > 1 else '') not in ('200', '201', '304'):
            super().log_message(fmt, *args)

    def send(self, data, status=200, content_type='application/json; charset=utf-8'):
        body = json.dumps(data, ensure_ascii=False).encode() if content_type.startswith('application/json') else data
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        try: length = int(self.headers.get('Content-Length', '0'))
        except ValueError: raise ValueError('Tamanho de requisição inválido.') from None
        if not 0 < length <= 12_000_000: raise ValueError('O arquivo precisa ter até 12 MB.')
        try: return json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError): raise ValueError('JSON inválido.') from None

    def local_request(self):
        host = self.headers.get('Host', '')
        expected = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        if host not in expected: return False
        origin = self.headers.get('Origin')
        return not origin or origin in {f'http://{x}' for x in expected}

    def do_GET(self):
        try:
            if not self.local_request(): return self.send({'error': 'Acesso apenas local.'}, 403)
            url = urlparse(self.path); path = unquote(url.path)
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            if path == '/api/health': return self.send({'app': 'bingo-npc', 'version': '2.2'})
            if path == '/api/meta': return self.send(dict(engine.metadata(),encounters=encounters.metadata()))
            if path == '/api/npcs': return self.send({'npcs': [engine.jutsus.localize(n) for n in self.server.store.all()]})
            if path == '/api/encounters': return self.send({'encounters':[engine.jutsus.localize(n) for n in self.server.store.all_encounters()]})
            if path == '/api/models':return self.send({'models':self.server.store.all_models()})
            if path == '/api/sessions':return self.send({'sessions':self.server.store.all_sessions()})
            if path == '/api/backup': return self.send({'app': 'bingo-npc', 'schemaVersion': 1, 'exportedAt': now(), 'npcs': self.server.store.all(),'encounters':self.server.store.all_encounters(),'models':self.server.store.all_models(),'sessions':self.server.store.all_sessions()})
            if path.startswith('/api/npcs/'):
                found = self.server.store.get(path.rsplit('/', 1)[-1])
                return self.send(engine.jutsus.localize(found) if found else {'error': 'Ficha não encontrada.'}, 200 if found else 404)
            if path == '/api/catalog':
                kind = query.get('kind', 'jutsu')
                if kind not in ['jutsu', 'trait', 'legacy']: raise ValueError('Catálogo inválido.')
                return self.send(engine.catalogue(kind, query.get('q', '')[:200], query.get('rank', ''), query.get('group', ''), engine.integer(query.get('page', 1), 1, 10000, 'Página')))
            if path.startswith('/source/'):
                filename = PDFS.get(path.rsplit('/', 1)[-1])
                if not filename: return self.send({'error': 'Fonte não encontrada.'}, 404)
                return self.send((ROOT / filename).read_bytes(), content_type='application/pdf')
            if path.startswith('/docs/'):
                file = DOCS.get(path.rsplit('/', 1)[-1])
                if not file or not file.exists(): return self.send({'error': 'Documento não encontrado.'}, 404)
                content = '<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>'+html.escape(file.stem)+'</title><style>body{max-width:1000px;margin:40px auto;padding:20px;background:#0c1018;color:#edf2fc;font:16px/1.7 system-ui}pre{white-space:pre-wrap;overflow-wrap:anywhere}a{color:#b9a4ff}</style><a href="/">← Voltar ao Bingo</a><pre>'+html.escape(file.read_text(encoding='utf-8'))+'</pre></html>'
                return self.send(content.encode(), content_type='text/html; charset=utf-8')
            file = (WEB / (path.lstrip('/') or 'index.html')).resolve()
            if not file.is_relative_to(WEB.resolve()) or not file.is_file():
                return self.send({'error': 'Página não encontrada.'}, 404)
            mime = {'js': 'text/javascript', 'css': 'text/css', 'html': 'text/html', 'svg': 'image/svg+xml'}.get(file.suffix[1:], mimetypes.guess_type(str(file))[0] or 'application/octet-stream')
            return self.send(file.read_bytes(), content_type=mime+'; charset=utf-8')
        except ValueError as exc: self.send({'error': str(exc)}, 400)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass
        except Exception as exc:
            print(f'Erro de leitura: {exc}', file=sys.stderr)
            self.send({'error': 'Não foi possível ler os dados locais.'}, 500)

    def do_POST(self):
        try:
            if not self.local_request(): return self.send({'error': 'Acesso apenas local.'}, 403)
            path = urlparse(self.path).path; data = self.body()
            if path == '/api/generate': return self.send(engine.generate(data))
            if path == '/api/batch':return self.send(workshop.batch(data))
            if path == '/api/identity':return self.send(workshop.identity(dict(data,npc=validate_npc(data['npc']))))
            if path == '/api/models':return self.send(self.server.store.save_model(data),201)
            if path == '/api/encounter/generate':return self.send(encounters.generate(data))
            if path == '/api/encounter/revise':
                data=dict(data,encounter=validate_encounter(data['encounter']))
                if data.get('op') in ('import','replace'):data['npc']=validate_npc(data['npc'])
                return self.send(validate_encounter(encounters.revise(data)))
            if path == '/api/encounter/analyze':return self.send(encounters.analyze(data.get('party'),data.get('npcs'),data.get('difficulty','moderate')))
            if path == '/api/encounters':return self.send(self.server.store.save_encounter(data),201)
            if path == '/api/sessions':return self.send(self.server.store.save_session(data),201)
            if path == '/api/recalculate': return self.send(engine.recalculate(data))
            if path == '/api/jutsu/action': return self.send(engine.add_jutsu(data))
            if path == '/api/localize': return self.send(engine.jutsus.localize(data))
            if path == '/api/roll': return self.send(engine.roll(data.get('expression', '')))
            if path == '/api/npcs': return self.send(self.server.store.save(data), 201)
            if path == '/api/import': return self.send(self.server.store.import_bundle(data), 201)
            return self.send({'error': 'Operação não encontrada.'}, 404)
        except (ValueError, TypeError, AttributeError, KeyError) as exc:
            self.send({'error': str(exc) if isinstance(exc, ValueError) else 'Estrutura de dados inválida.'}, 400)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError): pass
        except Exception as exc:
            print(f'Erro de gravação: {exc}', file=sys.stderr)
            self.send({'error': 'Não foi possível concluir. Confira o espaço e a permissão da pasta dados.'}, 500)

    def do_DELETE(self):
        if not self.local_request(): return self.send({'error': 'Acesso apenas local.'}, 403)
        path = urlparse(self.path).path
        if path.startswith('/api/models/'):
            deleted=self.server.store.delete_model(path.rsplit('/',1)[-1])
            return self.send({'deleted':deleted},200 if deleted else 404)
        if path.startswith('/api/encounters/'):
            deleted=self.server.store.delete_encounter(path.rsplit('/',1)[-1])
            return self.send({'deleted':deleted},200 if deleted else 404)
        if path.startswith('/api/sessions/'):
            deleted=self.server.store.delete_session(path.rsplit('/',1)[-1])
            return self.send({'deleted':deleted},200 if deleted else 404)
        if not path.startswith('/api/npcs/'): return self.send({'error': 'Operação não encontrada.'}, 404)
        deleted = self.server.store.delete(path.rsplit('/', 1)[-1])
        self.send({'deleted': deleted}, 200 if deleted else 404)


def main():
    parser = argparse.ArgumentParser(description='Bingo — Criador de NPCs Naruto 5e')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--data-dir', type=Path, default=ROOT / 'dados')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    except OSError:
        try:
            with urlopen(f'http://127.0.0.1:{args.port}/api/health', timeout=2) as res:
                running = json.load(res).get('app') == 'bingo-npc'
        except Exception: running = False
        if running:
            if not args.no_browser: webbrowser.open(f'http://127.0.0.1:{args.port}')
            print('O Bingo já está aberto nesta porta.'); return
        raise SystemExit(f'Porta {args.port} ocupada. Execute python -m criador.server --port {args.port+1}.')
    server.store = Store(args.data_dir)
    url = f'http://127.0.0.1:{args.port}'
    print(f'Bingo pronto: {url}\nFichas: {server.store.path}\nMantenha esta janela aberta. Ctrl+C para encerrar.', flush=True)
    if not args.no_browser: threading.Timer(.5, lambda: webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()


if __name__ == '__main__': main()
