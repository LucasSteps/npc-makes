"""Offline, resumable PT-BR translation. Run with pesquisa/.venv-traducao.

Model: Helsinki-NLP/opus-mt-tc-big-en-pt (CC BY 4.0), converted locally to CT2.
This development script never sends the book to a translation service.
"""
from pathlib import Path
import argparse
from collections import Counter
import hashlib
import json
import os
import re
import sys
import time

ROOT=Path(__file__).resolve().parent.parent
ANN=ROOT/'documentacao/anexos'
CACHE=ROOT/'pesquisa/fontes/jiraya_traducoes_cache.json'
MODEL=ROOT/'pesquisa/modelos/opus-en-pt'
HEADERS=json.loads((ROOT/'pesquisa/fontes/jiraya_rotulos_pt.json').read_text(encoding='utf8'))
GLOSSARY={
    'Ninjutsu ability check':'teste de habilidade de Ninjutsu', 'Taijutsu ability check':'teste de habilidade de Taijutsu',
    'Genjutsu ability check':'teste de habilidade de Genjutsu',
    'Ninjutsu save DC':'CD de resistência de Ninjutsu', 'Genjutsu save DC':'CD de resistência de Genjutsu',
    'Taijutsu save DC':'CD de resistência de Taijutsu', 'Bukijutsu save DC':'CD de resistência de Bukijutsu',
    'Ninjutsu attack bonus':'bônus de ataque de Ninjutsu', 'Taijutsu attack bonus':'bônus de ataque de Taijutsu',
    'Genjutsu attack bonus':'bônus de ataque de Genjutsu',
    'Ninjutsu ability modifier':'modificador de habilidade de Ninjutsu',
    'Genjutsu ability modifier':'modificador de habilidade de Genjutsu',
    'Taijutsu ability modifier':'modificador de habilidade de Taijutsu',
    'Ninjutsu attack':'ataque de Ninjutsu', 'Genjutsu attack':'ataque de Genjutsu',
    'Taijutsu attack':'ataque de Taijutsu', 'Bukijutsu attack':'ataque de Bukijutsu',
    'Ninjutsu':'Ninjutsu', 'Genjutsu':'Genjutsu', 'Taijutsu':'Taijutsu', 'Bukijutsu':'Bukijutsu',
    'Fuinjutsu':'Fuinjutsu', 'Kinjutsu':'Kinjutsu', 'Chakra':'chakra',
    'caster':'conjurador', 'casters':'conjuradores',
    'weapons damage':'dano da arma', "weapon’s damage":'dano da arma', "weapon\'s damage":'dano da arma',
    'Fire Release':'Liberação de Fogo', 'Water Release':'Liberação de Água',
    'Earth Release':'Liberação de Terra', 'Wind Release':'Liberação de Vento',
    'Lightning Release':'Liberação de Relâmpago', 'Medical Release':'Liberação Médica',
    'At Higher Ranks':'Em ranks superiores', 'At Higher Levels':'Em níveis superiores',
    'on a failed save':'em uma falha na resistência', 'on a successful save':'em um sucesso na resistência',
    'on a success save':'em um sucesso na resistência', 'on a successful saving throw':'em um sucesso na resistência',
    'on a failed saving throw':'em uma falha na resistência',
    'saving throws':'testes de resistência', 'saving throw':'teste de resistência',
    'save DC':'CD de resistência', 'save':'resistência', 'DC':'CD',
    'temporary hit points':'pontos de vida temporários', 'hit points':'pontos de vida',
    'hit point':'ponto de vida', 'hit dice':'dados de vida', 'hit die':'dado de vida',
    'chakra dice':'dados de chakra', 'chakra die':'dado de chakra',
    'Armor Class':'Classe de Armadura', 'AC':'CA', 'damage reduction':'redução de dano',
    'damage resistance':'resistência a dano', 'damage immunity':'imunidade a dano',
    'proficiency bonus':'bônus de proficiência', 'ability modifier':'modificador de atributo',
    'attack rolls':'rolagens de ataque', 'attack roll':'rolagem de ataque',
    'ranged attack':'ataque à distância', 'melee attack':'ataque corpo a corpo',
    'weapon damage':'dano da arma', 'unarmed damage':'dano desarmado',
    'damage die':'dado de dano', 'damage dice':'dados de dano',
    'unarmed strike':'ataque desarmado', 'critical threat range':'margem de ameaça de crítico',
    'critical hit':'acerto crítico', 'critical damage':'dano crítico',
    'opportunity attacks':'ataques de oportunidade', 'opportunity attack':'ataque de oportunidade',
    'bonus action':'ação bônus', 'full turn action':'ação de turno completo',
    'action':'ação', 'reaction':'reação', 'concentration':'concentração',
    'disadvantage':'desvantagem', 'advantage':'vantagem',
    'short rest':'descanso curto', 'long rest':'descanso longo',
    'difficult terrain':'terreno difícil', 'half cover':'meia cobertura',
    'three-quarters cover':'cobertura de três quartos', 'total cover':'cobertura total',
    'line of sight':'linha de visão', 'movement speed':'velocidade de deslocamento',
    'bludgeoning damage':'dano contundente', 'piercing damage':'dano perfurante',
    'slashing damage':'dano cortante', 'fire damage':'dano de fogo',
    'cold damage':'dano de frio', 'lightning damage':'dano elétrico',
    'thunder damage':'dano trovejante', 'force damage':'dano de força',
    'poison damage':'dano de veneno', 'necrotic damage':'dano necrótico',
    'psychic damage':'dano psíquico', 'radiant damage':'dano radiante',
    'wind damage':'dano de vento', 'earth damage':'dano de terra',
    'acid damage':'dano ácido', 'damage':'dano',
    'Bleeding':'Sangramento (Bleeding)', 'Envenomed':'Intoxicado (Envenomed)',
    'Poisoned':'Envenenado (Poisoned)', 'Dazed':'Desorientado (Dazed)',
    'Weakened':'Enfraquecido (Weakened)', 'Restrained':'Restrito (Restrained)',
    'Grappled':'Agarrado (Grappled)', 'Prone':'Caído (Prone)',
    'Stunned':'Atordoado (Stunned)', 'Blinded':'Cego (Blinded)',
    'Deafened':'Surdo (Deafened)', 'Charmed':'Enfeitiçado (Charmed)',
    'Frightened':'Amedrontado (Frightened)', 'Paralyzed':'Paralisado (Paralyzed)',
    'Petrified':'Petrificado (Petrified)', 'Unconscious':'Inconsciente (Unconscious)',
    'Incapacitated':'Incapacitado (Incapacitated)', 'Invisible':'Invisível (Invisible)',
    'Exhaustion':'Exaustão (Exhaustion)', 'Chilled':'Resfriado (Chilled)',
    'Shocked':'Chocado (Shocked)', 'Slowed':'Lento (Slowed)',
    'Confused':'Confuso (Confused)', 'Burned':'Queimado (Burned)',
    'Burning condition':'condição Em Chamas (Burning)', 'Berserk':'Frenesi (Berserk)',
    'Concussed':'Concussão (Concussed)', 'Bruised':'Contundido (Bruised)',
    'on a hit':'no acerto', 'on a miss':'no erro', 'on a success':'no sucesso', 'on a failure':'na falha',
    'Strength':'Força', 'Dexterity':'Destreza', 'Constitution':'Constituição',
    'Intelligence':'Inteligência', 'Wisdom':'Sabedoria', 'Charisma':'Carisma',
    'feet':'pés', 'foot':'pé', 'pounds':'libras', 'pound':'libra',
    'ranks':'ranks', 'rank':'rank',
    'your turn':'seu turno', 'their turns':'os turnos delas', 'their turn':'o turno delas',
    'its turn':'o turno dela', 'each turn':'cada turno', 'per turn':'por turno',
    'every turn':'a cada turno', 'per round':'por rodada', 'each round':'cada rodada',
}
for attr,pt in [('Strength','Força'),('Dexterity','Destreza (REF)'),('Constitution','Constituição'),('Intelligence','Inteligência'),('Wisdom','Sabedoria'),('Charisma','Carisma')]:
    for ending in ['saving throw','save']:
        GLOSSARY[f'{attr} {ending}']=f'teste de resistência de {pt}'
        GLOSSARY[f'{attr} {ending}s']=f'testes de resistência de {pt}'
for style in ['Ninjutsu','Genjutsu','Taijutsu','Bukijutsu']:
    for en,pt in [('ranged','à distância'),('melee','corpo a corpo')]:
        GLOSSARY[f'{en} {style} attack']=f'ataque de {style} {pt}'
        GLOSSARY[f'{en} {style} attacks']=f'ataques de {style} {pt}'

# Markers protect numbers, dice, signs, rank references and the RPG glossary.
NUMBER=r'(?<!\w)[+−-]?\d+(?:d\d+)?(?:\s*[+−~–-]\s*\d+(?:d\d+)?)*(?:\.\d+)?(?:/\d+)?(?:st|nd|rd|th)?\b'
PATTERN=re.compile(r'[¼½¾]|\b[EDCBAS]-Rank\b|'+NUMBER+r'|\b(?:'+'|'.join(re.escape(k) for k in sorted(GLOSSARY,key=len,reverse=True))+r')\b',re.I)


def reflow(text):
    text=re.sub(r'([\w])[-‐]\n(?=\w)',r'\1-',text)
    return re.sub(r'\s+',' ',text).strip()


def segments(text):
    # Sentence-level translation prevents a seq2seq model from dropping whole sentences.
    text=reflow(text).replace('•','\n•')
    return [s.strip() for s in re.split(r'\n|(?<=[.!?])\s+(?=[A-Z“"(])|(?<=;)\s+',text) if s.strip()]


def protect(text):
    mapping={}
    def replace(match):
        raw=match[0];key='ZXQ'+chr(65+len(mapping)//26)+chr(65+len(mapping)%26)
        pt=next((v for k,v in GLOSSARY.items() if k.lower()==raw.lower()),None)
        if pt is None:pt=re.sub(r'([EDCBAS])-Rank',r'rank \1',raw,flags=re.I)
        mapping[key]=pt
        return key
    return PATTERN.sub(replace,text),mapping


def restore(text,mapping):
    # Tokenizers can put spaces inside a copied marker; normalize only that exact pattern.
    text=re.sub(r'Z\s*X\s*Q\s*([A-Z])\s*([A-Z])',r'ZXQ\1\2',text,flags=re.I)
    found=Counter(x.upper() for x in re.findall(r'ZXQ[A-Z]{2}',text,re.I))
    if found!=Counter(mapping.keys()):return None
    for k,v in mapping.items():text=re.sub(k,lambda m:v,text,flags=re.I)
    text=re.sub(r'\s+([,.!?:;])',r'\1',text)
    return text.strip()


def polish(value,source=''):
    """Agreement fixes caused by opaque glossary markers; no numeric edits."""
    for old,new in [('um ação','uma ação'),('seu ação','sua ação'),('um reação','uma reação'),('seu reação','sua reação'),
                    ('uma teste','um teste'),('sua teste','seu teste'),('uma ataque','um ataque'),('sua ataque','seu ataque'),
                    ('seu velocidade','sua velocidade'),('seu Força','sua Força'),('seu Destreza','sua Destreza'),
                    ('seu Constituição','sua Constituição'),('seu Sabedoria','sua Sabedoria'),('seu Inteligência','sua Inteligência'),
                    ('na rank','no rank'),('do rank rank','do rank'),('metade do em um sucesso na resistência','metade desse dano no sucesso na resistência'),
                    ('metade do em uma falha na resistência','metade desse dano na falha na resistência'),
                    ('você joga este jutsu','você conjura este jutsu'),('você lança este jutsu','você conjura este jutsu'),
                    ('seus voltas','seus turnos'),('dano morrer','dado de dano'),('seu concentração','sua concentração')]:
        value=re.sub(r'\b'+re.escape(old)+r'\b',new,value,flags=re.I)
    header=re.match(r'^(?:• )?([^:]{1,55}):\s*',source)
    if header and header[1] in HEADERS and ':' not in value:
        value=('• ' if source.startswith('•') else '')+HEADERS[header[1]]+': '+value.lstrip('• ')
    return value[:1].upper()+value[1:] if value else value


def load_model(device):
    if device=='cuda':
        paths=list((Path(sys.prefix)/'Lib/site-packages/nvidia').rglob('bin'))
        os.environ['PATH']=os.pathsep.join(map(str,paths))+os.pathsep+os.environ['PATH']
        # Keep directory handles alive for the duration of inference.
        globals()['_dlls']=[os.add_dll_directory(str(p)) for p in paths]
    import ctranslate2
    from transformers import MarianTokenizer
    tok=MarianTokenizer.from_pretrained(MODEL,local_files_only=True)
    tr=ctranslate2.Translator(str(MODEL)+'-ct2',device=device,
                            compute_type='int8_float16' if device=='cuda' else 'int8',intra_threads=6)
    return tok,tr


def run(limit=0,device='cuda'):
    records=json.loads((ANN/'jutsus_jiraya.json').read_text(encoding='utf8'))
    fields=['nome','descricao','upcast','tempo_conjuracao','alcance','duracao','custo']
    sources=list(dict.fromkeys(seg for j in records for field in fields for seg in segments(j[field])))
    cache=json.loads(CACHE.read_text(encoding='utf8')) if CACHE.exists() else {}
    revisions_file=ROOT/'pesquisa/fontes/jiraya_traducoes_revisadas.json'
    revisions=json.loads(revisions_file.read_text(encoding='utf8')) if revisions_file.exists() else []
    cache.update({r['source']:r['pt'] for r in revisions})
    pending=[s for s in sources if s not in cache]
    if limit:pending=pending[:limit]
    tok,tr=load_model(device);started=time.monotonic();failures=[]
    for start in range(0,len(pending),64):
        batch=pending[start:start+64];masked=[protect(s) for s in batch]
        tokens=[tok.convert_ids_to_tokens(tok.encode('>>pob<< '+s)) for s,_ in masked]
        if any(len(t)>480 for t in tokens):
            raise ValueError('Segmento excedeu o limite; divida explicitamente antes de traduzir.')
        results=tr.translate_batch(tokens,beam_size=4,max_batch_size=2048,batch_type='tokens',max_decoding_length=600)
        for src,(masked_text,mapping),result in zip(batch,masked,results):
            output=tok.decode(tok.convert_tokens_to_ids(result.hypotheses[0]),skip_special_tokens=True)
            header=re.match(r'^(ZXQ[A-Z]{2}):\s*',masked_text)
            if header and header[1] not in output:
                output=header[1]+': '+output
            value=restore(output,mapping)
            if value is None:
                failures.append({'source':src,'masked':masked_text,'output':output})
            else:cache[src]=value
        CACHE.write_text(json.dumps(cache,ensure_ascii=False,indent=2),encoding='utf8')
        print(json.dumps(dict(done=min(start+64,len(pending)),total=len(pending),cached=len(cache),failed=len(failures),seconds=round(time.monotonic()-started))),flush=True)
    (ROOT/'pesquisa/fontes/jiraya_traducoes_falhas.json').write_text(json.dumps(failures,ensure_ascii=False,indent=2),encoding='utf8')
    output=[];missing=[]
    for j in records:
        entry={'id':j['id'],'source_sha256':hashlib.sha256(j['texto_original'].encode()).hexdigest(),'method':'local-mt-glossary'}
        for field in fields:
            parts=segments(j[field])
            if any(s not in cache for s in parts):missing.append((j['id'],field));continue
            entry[field+'_pt']='\n\n'.join(polish(cache[s],s) for s in parts)
            if field=='nome':
                entry[field+'_pt']=entry[field+'_pt'].rstrip('.').replace('Parafuso','Projétil').replace('parafuso','projétil')
        output.append(entry)
    overrides=json.loads((ANN/'jutsus_jiraya_pt_revisoes.json').read_text(encoding='utf8'))
    titles=json.loads((ANN/'jutsus_jiraya_nomes_pt.json').read_text(encoding='utf8'))
    for entry in output:
        if entry['id'] in titles:entry['nome_pt']=titles[entry['id']]
        if entry['id'] in overrides:
            entry.update(overrides[entry['id']]);entry['reviewed_fields']=list(overrides[entry['id']])
    report={'model':'Helsinki-NLP/opus-mt-tc-big-en-pt','license':'CC BY 4.0','target':'pt-BR (>>pob<<)',
            'entries':len(output),'segments':len(sources),'cached':len(cache),'missing':missing,
            'reviewed_segments':len(revisions),'reviewed_entries':len(overrides),'reviewed_titles':len(titles),'header_glossary':len(HEADERS),
            'note':'Tradução automática local com glossário e proteção de números; revisão semântica pontual, não integral.'}
    (ANN/'jiraya_traducao_validacao.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if not missing:
        (ANN/'jutsus_jiraya_pt.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False)[:1500],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--limit',type=int,default=0);parser.add_argument('--device',default='cuda')
    args=parser.parse_args();run(args.limit,args.device)
