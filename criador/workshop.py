"""Criação em lote, identidade independente e modelos reutilizáveis."""
from copy import deepcopy
import random
from . import engine, encounters

IDENTITY = ('name', 'title', 'occupation', 'goal', 'secret', 'hook', 'appearance', 'voice', 'fear', 'bond', 'quote', 'tactics', 'retreat')


def identity(payload):
    npc=deepcopy(payload['npc'])
    section=payload.get('section','all')
    if section not in ('all','name','story','tactics'):
        raise ValueError('Seção narrativa inválida.')
    generated=engine.generate({'config':dict(npc['config'],name=''),'seed':payload.get('seed')})
    keys={'all':IDENTITY,'name':('name','title'),'story':('goal','secret','hook','appearance','voice','fear','bond','quote','occupation'),'tactics':('tactics','retreat')}[section]
    for key in keys:npc[key]=generated[key]
    npc['config']['name']=npc['name']
    npc['identitySeed']=generated['seed']
    return npc


def batch(payload):
    count=engine.integer(payload.get('count',4),1,12,'Quantidade do lote')
    seed=engine.text_limit(payload.get('seed'),100) or engine.secrets.token_hex(4).upper()
    config=payload.get('config',{})
    vary=bool(payload.get('varyRoles',True))
    npcs=[]
    for i in range(count):
        current=dict(config)
        if vary and current.get('class')!='Solo':current['role']=engine.ROLES[i%len(engine.ROLES)]
        npcs.append(engine.generate({'config':current,'seed':f'{seed}:{i+1}'}))
    encounters.unique_names(npcs)
    return dict(entity='batch',schemaVersion=1,seed=seed,npcs=npcs)


def validate_model(data):
    if not isinstance(data,dict) or data.get('entity')!='model' or data.get('kind') not in ('npc','encounter'):
        raise ValueError('Modelo incompatível.')
    if data.get('schemaVersion',1)!=1:raise ValueError('Versão do modelo incompatível.')
    name=data.get('name','')
    if not isinstance(name,str) or not 1<=len(name.strip())<=90:raise ValueError('Dê um nome de até 90 caracteres ao modelo.')
    config=data.get('config')
    if not isinstance(config,dict):raise ValueError('Configuração do modelo inválida.')
    if data['kind']=='npc':
        engine.normalize(config,random.Random(0))
        config={k:v for k,v in config.items() if k in ('name','level','rank','class','role','clan','faction','element','armor','attitude','kind','players','complexity','iconic','attributes',*engine.jutsus.KEYS)}
    else:config=encounters.normalize(config)
    locks=data.get('locks',[])
    if not isinstance(locks,list) or len(locks)>30 or any(not isinstance(k,str) or len(k)>60 for k in locks):raise ValueError('Travas do modelo inválidas.')
    result=dict(entity='model',schemaVersion=1,kind=data['kind'],name=name.strip(),config=deepcopy(config),locks=locks)
    for key in ('id','createdAt','updatedAt'):
        if key in data:result[key]=engine.text_limit(data[key],100)
    return result
