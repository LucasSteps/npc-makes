"""Encontros Kage 1.0: orçamento rastreável e busca determinística de composição."""
import hashlib
import math
import random
from copy import deepcopy
from . import engine as e

PROFILE = 'encontro-kage-1.0'
DIFFICULTIES = ['very_easy', 'easy', 'moderate', 'hard', 'deadly']
LABELS = dict(zip(DIFFICULTIES, ['Muito fácil', 'Fácil', 'Moderado', 'Difícil', 'Mortal']))
COMPOSITIONS = {'mixed':'Grupo equilibrado', 'squad':'Esquadrão', 'elite':'Elite e subordinados', 'boss':'Chefe solo', 'horde':'Grupo de lacaios'}
WEIGHTS = {'Minion':2, 'Standard':4, 'Elite':8, 'Solo':16}  # quarters of TEL
TERRAINS = {
    'forest':('Floresta de bambu','Trilhas estreitas, troncos para cobertura e uma rota elevada entre os galhos.'),
    'village':('Vila ao anoitecer','Telhados acessíveis, civis próximos e ruelas que permitem contornar o confronto.'),
    'ruins':('Ruínas de um santuário','Pilares quebrados, um pátio central exposto e passagens laterais parcialmente obstruídas.'),
    'mountain':('Passagem na montanha','Uma ponte estreita, plataformas em alturas diferentes e vento que encobre sons distantes.'),
    'river':('Travessia do rio','Margens cobertas, pedras no leito e uma travessia que pode ser defendida por ambos os lados.'),
}
OBJECTIVES = {
    'capture':('Capturar o líder','Capture o comandante com vida e descubra quem enviou o grupo.'),
    'protect':('Proteger a passagem','Mantenha a rota segura até que a caravana consiga atravessar.'),
    'recover':('Recuperar o pergaminho','Recupere um pergaminho roubado antes que os adversários escapem com ele.'),
    'escape':('Romper o cerco','Abra uma passagem para que o grupo alcance a saída com todos os seus integrantes.'),
    'defeat':('Neutralizar a ameaça','Impeça que os adversários concluam a missão; fuga ou rendição também podem encerrar o confronto.'),
}

def metadata():
    return {'profile':PROFILE,'difficulties':LABELS,'compositions':COMPOSITIONS,
            'terrains':{k:v[0] for k,v in TERRAINS.items()},'objectives':{k:v[0] for k,v in OBJECTIVES.items()}}

def normalize(data):
    if not isinstance(data,dict): raise ValueError('Configuração de encontro inválida.')
    party=data.get('party')
    if not isinstance(party,list) or not 1<=len(party)<=10: raise ValueError('Defina entre 1 e 10 jogadores.')
    clean=[]
    for i,p in enumerate(party):
        if not isinstance(p,dict): raise ValueError('Jogador inválido.')
        clean.append({'name':e.text_limit(p.get('name'),60) or f'Jogador {i+1}',
                      'level':e.integer(p.get('level',8),1,30,'Nível do jogador')})
    result={'party':clean,'enemyCount':e.integer(data.get('enemyCount',0),0,24,'Quantidade de inimigos'),
            'complexity':e.integer(data.get('complexity',2),1,3,'Complexidade'),
            'name':e.text_limit(data.get('name'),90)}
    enums={'difficulty':(DIFFICULTIES,'moderate'),'composition':(COMPOSITIONS,'mixed'),
           'terrain':(TERRAINS,'forest'),'objective':(OBJECTIVES,'recover'),
           'clan':(['Aleatório',*e.CLANS],'Aleatório'),'faction':(['Aleatória',*e.FACTIONS],'Leaf Shinobi'),
           'element':(['Auto',*e.ELEMENTS],'Auto')}
    for key,(values,default) in enums.items():
        value=data.get(key,default)
        if value not in values: raise ValueError(f'Opção de encontro inválida: {key}.')
        result[key]=value
    result.update(e.jutsus.normalize(data))
    return result

def rounded_difference(numerator,denominator):
    """Nearest integer, ties away from zero; exact integer arithmetic."""
    return (1 if numerator>=0 else -1)*((2*abs(numerator)+denominator)//(2*denominator))

def category(rounded):
    return 'very_easy' if rounded<=-3 else 'easy' if rounded==-2 else 'moderate' if rounded<=1 else 'hard' if rounded==2 else 'deadly'

def contribution(level,cls,total_levels,players,mod=0):
    adjusted=level+2*mod
    base=adjusted*WEIGHTS[cls]
    delta=adjusted*players-total_levels
    factor=2 if delta>=4*players else .5 if delta<=-4*players else 1
    return base,int(base*factor),factor,adjusted

def analyze(party,npcs,requested='moderate'):
    config=normalize({'party':party,'difficulty':requested})
    if not isinstance(npcs,list) or not 1<=len(npcs)<=24: raise ValueError('O encontro precisa ter de 1 a 24 adversários.')
    players=len(party);total=sum(p['level'] for p in config['party']);base_sum=0;adjusted_sum=0;rows=[]
    for i,n in enumerate(npcs):
        if not isinstance(n,dict) or not isinstance(n.get('config'),dict): raise ValueError('Adversário inválido.')
        c=n['config'];level=e.integer(c.get('level'),1,30,'Nível do adversário');cls=c.get('class')
        if cls not in WEIGHTS: raise ValueError('Classe de adversário inválida.')
        mod=e.integer(n.get('encounterModTier',0),0,3,'Tier de Class Mod')
        base,adjusted,factor,budget_level=contribution(level,cls,total,players,mod)
        base_sum+=base;adjusted_sum+=adjusted
        rows.append({'index':i,'name':e.text_limit(n.get('name'),90),'class':cls,'level':level,'budgetLevel':budget_level,
                     'weight':WEIGHTS[cls]/4,'levelFactor':factor,'base':base/4,'adjusted':adjusted/4,'modTier':mod})
    quantity_twice=2+max(len(npcs)-players,0)//2
    denominator=8*players;numerator=adjusted_sum*quantity_twice-8*total
    rounded=rounded_difference(numerator,denominator);actual=category(rounded)
    warnings=[]
    if actual!=requested: warnings.append(f'Dificuldade calculada: {LABELS[actual]}. O grupo atual não atingiu a dificuldade pedida ({LABELS[requested]}).')
    if max(p['level'] for p in config['party'])-min(p['level'] for p in config['party'])>=4:
        warnings.append('Os níveis dos jogadores variam bastante. A média pode esconder riscos para os personagens de nível mais baixo.')
    if any(r['levelFactor']!=1 for r in rows): warnings.append('Há adversários a pelo menos 4 níveis da média do grupo; o orçamento inclui o ajuste de nível do Kage Guide.')
    if any(r['modTier'] for r in rows): warnings.append('Class Mod altera apenas o orçamento aqui. Seus poderes e modificadores de ficha devem ser aplicados manualmente.')
    return {'players':players,'pal':total/players,'tel':base_sum/4,'adjustedTel':adjusted_sum/4,
            'quantityMultiplier':quantity_twice/2,'rel':adjusted_sum*quantity_twice/denominator,
            'delta':numerator/denominator,'roundedDelta':rounded,'difficulty':actual,'label':LABELS[actual],
            'requested':requested,'matched':actual==requested,'enemyCount':len(npcs),'rows':rows,'warnings':warnings,
            'source':'Kage Guide, PDF 19; intervalos fracionários definidos no perfil Encontros Kage 1.0.'}

def templates(c):
    p=len(c['party']);forced=c['enemyCount'];mode=c['composition']
    if mode=='boss':
        yield ['Solo']+['Minion']*(max(1,forced)-1)
        return
    limit=24 if forced else min(18,p+8) if mode=='horde' else min(16,p+5)
    for count in ([forced] if forced else range(1,limit+1)):
        if mode=='squad':yield ['Standard']*count
        elif mode=='horde':yield ['Minion']*count
        elif mode=='elite':
            for minions in sorted({0,(count-1)//2,count-1}):
                yield ['Elite']+['Standard']*(count-1-minions)+['Minion']*minions
        else:
            yield ['Standard']*count
            for elite in (1,2):
                if elite>count:continue
                for minions in sorted({0,(count-elite)//2,count-elite}):
                    yield ['Elite']*elite+['Standard']*(count-elite-minions)+['Minion']*minions

def plan(c,rng):
    p=len(c['party']);total=sum(x['level'] for x in c['party']);pal=total/p
    target=pal+{'very_easy':-3.25,'easy':-2,'moderate':0,'hard':2,'deadly':3.25}[c['difficulty']]
    desired_index=DIFFICULTIES.index(c['difficulty']);best_score=None;best=[];seen=set()
    for classes in templates(c):
        qty_twice=2+max(len(classes)-p,0)//2
        for level in range(1,31):
            for variant in (0,1,2):
                levels=[max(1,min(30,level+(1 if cls in ('Elite','Solo') and variant else -1 if cls=='Minion' and variant else (i%3)-1 if variant==2 else 0))) for i,cls in enumerate(classes)]
                if any(l<{'Elite':3,'Solo':5}.get(cls,1) for l,cls in zip(levels,classes)):continue
                signature=tuple(zip(classes,levels))
                if signature in seen:continue
                seen.add(signature)
                adjusted=sum(contribution(l,cls,total,p)[1] for cls,l in signature)
                rel=adjusted*qty_twice/(8*p)
                actual=category(rounded_difference(adjusted*qty_twice-8*total,8*p))
                # First achieve the requested band, then approximate its center.
                score=(abs(DIFFICULTIES.index(actual)-desired_index),round(abs(rel-target),5),
                       round(sum(max(0,abs(l-pal)-3) for l in levels),3),
                       abs(len(classes)-(p+3 if c['composition']=='horde' else max(1,p-1) if c['composition']=='elite' else p)))
                if best_score is None or score<best_score:best_score=score;best=[signature]
                elif score==best_score:best.append(signature)
    if not best:raise ValueError('Não foi possível montar uma composição válida com estas opções.')
    return rng.choice(best)

def generate(payload):
    if not isinstance(payload,dict):raise ValueError('Solicitação de encontro inválida.')
    c=normalize(payload.get('config',{}));seed=e.text_limit(payload.get('seed'),100) or e.secrets.token_hex(4).upper()
    rng=random.Random(int.from_bytes(hashlib.sha256(seed.encode()).digest(),'big'))
    composition=plan(c,rng);faction=rng.choice(e.FACTIONS[:10]) if c['faction']=='Aleatória' else c['faction']
    roles=['Defender','Striker','Controller','Lurker','Supporter'];rng.shuffle(roles)
    npcs=[]
    for i,(cls,level) in enumerate(composition):
        config={'level':level,'rank':'Auto','class':cls,'role':roles[i%len(roles)],'clan':c['clan'],'faction':faction,
                'element':c['element'],'players':len(c['party']),'complexity':c['complexity'],'attitude':'Hostil',
                'armor':'Pesada' if roles[i%len(roles)]=='Defender' else 'Leve'}
        config.update({k:c[k] for k in e.jutsus.KEYS})
        n=e.generate({'seed':f'{seed}:{i+1}','config':config});n['encounterModTier']=0;npcs.append(n)
    unique_names(npcs)
    objective=OBJECTIVES[c['objective']];terrain=TERRAINS[c['terrain']]
    result={'entity':'encounter','schemaVersion':1,'profile':PROFILE,'seed':seed,'config':c,
            'name':c['name'] or f'{objective[0]} · {terrain[0]}','objective':objective[1],
            'terrain':terrain[1],'twist':rng.choice(['O adversário também procura uma pessoa desaparecida nesta região.','Uma terceira parte pretende recuperar o objetivo durante o confronto.','O comandante recebeu informações falsas sobre os jogadores.','Uma rota de fuga pode virar uma oportunidade de negociação.']),
            'notes':'','npcs':npcs}
    result['analysis']=analyze(c['party'],npcs,c['difficulty'])
    return result

def unique_names(npcs):
    used=set()
    for npc in npcs:
        base=npc['name'];candidate=base;ordinal=1
        while e.fold(candidate) in used:
            ordinal+=1;candidate=f'{base[:82]} ({ordinal})'
        npc['name']=candidate;used.add(e.fold(candidate))

def revise(payload):
    if not isinstance(payload,dict) or not isinstance(payload.get('encounter'),dict):raise ValueError('Encontro inválido.')
    result=deepcopy(payload['encounter']);c=normalize(result.get('config',{}))
    npcs=result.get('npcs');analyze(c['party'],npcs,c['difficulty'])
    op=payload.get('op');index=e.integer(payload.get('index',0),0,len(npcs)-1,'Adversário')
    if op=='jutsus':
        settings = e.jutsus.normalize(payload.get('settings', {}))
        c.update(settings); result['config'] = c
        for i, npc in enumerate(npcs):
            npc['config'].update(settings)
            mod = npc.get('encounterModTier', 0)
            npcs[i] = e.recalculate(npc); npcs[i]['encounterModTier'] = mod
    elif op=='remove':
        if len(npcs)<=1:raise ValueError('Mantenha pelo menos um adversário no encontro.')
        npcs.pop(index)
    elif op=='duplicate':
        if len(npcs)>=24:raise ValueError('Limite de 24 adversários por encontro.')
        duplicate=deepcopy(npcs[index]);duplicate.pop('id',None);npcs.insert(index+1,duplicate)
    elif op in ('import','replace'):
        if op=='import' and len(npcs)>=24:raise ValueError('Limite de 24 adversários por encontro.')
        imported=deepcopy(payload['npc']);imported.pop('id',None)
        imported['config']['players']=len(c['party'])
        imported=e.recalculate(imported);imported['encounterModTier']=0
        if op=='replace':npcs[index]=imported
        else:npcs.append(imported)
    elif op=='levels':
        delta=e.integer(payload.get('delta'),-5,5,'Ajuste de nível')
        for i,npc in enumerate(npcs):
            level=npc['config']['level']+delta
            minimum={'Elite':3,'Solo':5}.get(npc['config']['class'],1)
            if not minimum<=level<=30:raise ValueError(f"{npc['name']}: o ajuste deve manter nível entre {minimum} e 30.")
            npc['config']['level']=level;npc['config']['rank']='Auto'
            mod=npc.get('encounterModTier',0);npcs[i]=e.recalculate(npc);npcs[i]['encounterModTier']=mod
    elif op in ('update','reroll'):
        n=npcs[index];changes=payload.get('changes',{})
        if not isinstance(changes,dict):raise ValueError('Alterações inválidas.')
        for key in ('level','class','role'):
            if key in changes:n['config'][key]=changes[key]
        if n['config']['class']!='Solo' and n['config']['role']=='Solo':n['config']['role']='Controller'
        n['config']['players']=len(c['party']);n['config']['rank']='Auto'
        mod=e.integer(changes.get('modTier',n.get('encounterModTier',0)),0,3,'Class Mod')
        if op=='reroll':
            n=e.generate({'config':dict(n['config'],name='',clan=c['clan'])})
        else:n=e.recalculate(n)
        n['encounterModTier']=mod;npcs[index]=n
    elif op=='add':
        if len(npcs)>=24:raise ValueError('Limite de 24 adversários por encontro.')
        npc_config={'level':max(1,round(sum(p['level'] for p in c['party'])/len(c['party']))),'class':'Standard',
                    'role':'Striker','clan':c['clan'],'faction':npcs[0]['config']['faction'],'players':len(c['party']),
                    'complexity':c['complexity'],'element':c['element']}
        npc_config.update({k:c[k] for k in e.jutsus.KEYS})
        npcs.append(e.generate({'config':npc_config}))
    else:raise ValueError('Operação de encontro inválida.')
    unique_names(npcs)
    result['analysis']=analyze(c['party'],npcs,c['difficulty'])
    return result
