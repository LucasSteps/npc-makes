"""Assisted tactical tags and kit composition; never execute a book effect."""
from collections import Counter
import re

RANKS = 'EDCBAS'
ROLE_LABELS = {'attack':'Ataque', 'defense':'Defesa', 'mobility':'Mobilidade',
               'control':'Controle', 'support':'Suporte', 'healing':'Cura', 'utility':'Utilidade'}
SPECIALTIES = {'Striker':'attack', 'Defender':'defense', 'Lurker':'attack',
               'Controller':'control', 'Supporter':'support', 'Solo':'attack'}
EXTRAS = {'Striker':('mobility','control','attack','utility'),
          'Defender':('control','support','mobility','attack'),
          'Lurker':('mobility','utility','control','attack'),
          'Controller':('control','mobility','utility','attack'),
          'Supporter':('support','mobility','control','attack'),
          'Solo':('control','mobility','defense','attack')}
SUPPORTING_ROLES = ('mobility','utility')
FALLBACKS = {'attack':('control','support','utility'), 'defense':('mobility','support','utility'),
             'mobility':('utility','control','defense'), 'control':('attack','utility','mobility'),
             'support':('healing','defense','utility'), 'healing':('support','defense','utility'),
             'utility':('mobility','control','support')}

# Reviewed against the original base effects, including misleading counters/heals.
REVIEWED = {
    'Substitution Technique':('defense','mobility'),
    'Chakra Shield':('defense',),
    'Body Flicker':('mobility',),
    'Chakra Hands':('utility',),
    'Chakra Tentacles':('attack','control'),
    'Brutal Block':('defense',),
    'Wind Release: Counter breeze':('defense',),
    'Water Release: Heavenly Mirror of Hope':('defense',),
    'Water Release: Hidden Mist':('control','utility'),
    'Water Release: Hiding in Mist':('defense','mobility','utility'),
    'Medical Release: Healing Elixir':('healing','support'),
    'Medical Release: Adept Healing':('healing','support'),
    'Medical Release: Healing Wave':('healing','support','defense'),
    'Water Release: Healing Waters':('healing','support'),
    'Medical Release: Twisted Healing':('control',),
    'Counter-Strike':('attack',),
    'Counter Shot':('attack',),
    'Effortless Paralysis':('control',),
    'Closing In':('attack','control'),
    'Misleading Duplicate':('utility',),
    'Semblance of Dread':('control',),
    'Medical Release: Heal':('healing','support'),
}


def profile(j):
    """Classify positive base effects; enemy immunities and reaction triggers aren't defense."""
    text = re.sub(r'\s+', ' ', j['descricao']).lower()
    roles = set()
    damage_pattern = (r'\b(?:target\w*|creature\w*|they|enemy|enemies)\b[^.!?]{0,90}\b(?:takes?|taking|suffers?) '
                      r'(?=\d|your |an? additional |extra |damage equal)[^.!?]{0,70}\bdamage\b|'
                      r'\b(?:you deal|dealing|deals) (?=\d|your |twice |\[|an? additional )[^.!?]{0,65}\bdamage\b')
    if re.search(r'\b(?:make|making) (?:a|an|one|two|three|four|\d+) (?:\w+[ -]){0,4}attack\b', text) or re.search(damage_pattern, text):
        roles.add('attack')
    if re.search(
        r'\b(?:increase|raise|bonus to) (?:your|their|its) (?:ac|armor class)\b|'
        r'\byou (?:gain|have|are granted) [^.!?]{0,35}\b(?:temporary hit points|resistance to|immunity to)\b|'
        r'\b(?:reduce|prevent|negate) (?:the |all |any )?(?:incoming |triggering |first instance of incoming )?damage\b|'
        r'\breduce (?:the )?damage (?:you|they|the target|that you) (?:take|would take)\b|'
        r'\b(?:you|allies|friendly creatures) [^.!?]{0,35}\b(?:gain|have) advantage on (?:all |\w+ )?saving throws\b', text):
        roles.add('defense')
    if re.search(
        r'\byou (?:can |may |also |immediately )?(?:teleport|disengage|dash)\b|'
        r'\byou (?:can |may )?move (?:up to|an additional)\b|'
        r'\bincrease your (?:\w+ )?speed\b|\byou gain (?:a |an )?(?:\w+ )?(?:flying|swimming|climbing) speed\b', text):
        roles.add('mobility')
    if re.search(
        r'\b(?:target\w*|creature\w*|they|enemy|enemies)\b[^.!?]{0,85}\b(?:restrained|grappled|stunned|incapacitated|slowed|blinded|frightened|paralyzed|prone|fear|sealed)\b|'
        r'\b(?:push|pull|grapple) (?:the |a |each |an )?(?:target|creature|enemy)\b|'
        r'\b(?:becomes?|is|as) difficult terrain\b', text):
        roles.add('control')
    if re.search(r'\b(?:regains?|recovers?|restores?) (?:\w+[ +,-]){0,10}hit points\b|\byou heal\b', text):
        if not re.search(r'\b(?:cannot|can.t|prevent|reduce) [^.!?]{0,65}(?:regain|heal|hit points)', text):
            roles.add('healing')
    if re.search(r'\b(?:allies|ally|willing creature|friendly creatures?|creatures? of your choice)\b[^.!?]{0,100}\b(?:gain|bonus|advantage|regain|increase)\b', text):
        roles.add('support')
    if re.search(r'\b(?:you|your allies) [^.!?]{0,35}\b(?:invisible|advantage on stealth|see invisible|sense chakra)\b|\b(?:manipulate an object|create a light|communicate telepathically)\b', text):
        roles.add('utility')
    if 'healing' in roles and re.search(r'\b(?:creature|target|allies|ally|drinker)\b', text):
        roles.add('support')
    if j['nome'] in REVIEWED:
        roles = set(REVIEWED[j['nome']])
    activation = j['tempo_conjuracao'].lower()
    activation = 'reaction' if 'reaction' in activation else 'bonus' if 'bonus' in activation else 'full' if 'full' in activation else 'action'
    concentration = 'concentration' in j['duracao'].lower()
    setup = bool(re.search(r'\bmust (?:currently )?be (?:under|in)\b[^.!?]{0,100}\b(?:effects?|stance)\b|'
                          r'\bmust (?:currently )?have\b[^.!?]{0,150}\b(?:known jutsu|jutsu list|taijutsu|bukijutsu|ninjutsu|genjutsu)\b', text))
    limited = bool(re.search(r'\b(?:once|until)\b[^.!?]{0,100}\b(?:rest|per day)\b',text))
    self_cost = bool(re.search(r'\byou (?:take|suffer|sacrifice)\b[^.!?]{0,80}\b(?:damage|health|hit points)\b',text))
    regular_damage = bool(re.search(damage_pattern,re.split(r'critical failure:',text)[0]))
    return {'roles':sorted(roles), 'activation':activation,
            'concentration':concentration, 'requiresSetup':setup,
            'routineAttack':'attack' in roles and regular_damage and activation in ('action','bonus') and not (concentration or limited or self_cost or setup),
            'reliableDefense':'defense' in roles and not re.search(r'\b(?:on a hit|each time you successfully hit)\b',text),
            'method':'reviewed' if j['nome'] in REVIEWED else 'assisted'}


def plan(c, count):
    specialty = 'healing' if c['role']=='Supporter' and c['jutsuMedical'] else SPECIALTIES[c['role']]
    if count == 1:
        return [{'role':specialty, 'band':'high', 'purpose':'Técnica principal'}]
    roles = ['attack','defense'] + ([specialty] if count >= 3 else [])
    extras = EXTRAS[c['role']]
    roles += [extras[i % len(extras)] for i in range(max(0,count-3))]
    # Core functions use the rank ceiling; positioning and utility stay one rank below.
    bands = ['middle' if role in SUPPORTING_ROLES else 'high' for role in roles]
    return [{'role':role, 'band':band, 'purpose':('Ataque econômico' if i==0 else 'Defesa' if i==1 else 'Técnica de destaque' if i==2 else ROLE_LABELS[role])}
            for i,(role,band) in enumerate(zip(roles,bands))]


def assemble(c, s, rng, candidates, max_rank, weight, count):
    """Meet tactical needs first, then rank targets (ceiling for core roles), with explicit unmet goals."""
    slots = plan(c,count)
    highest = max((RANKS.index(x['rank']) for x in candidates),default=RANKS.index(max_rank))
    targets = {'high':highest, 'middle':max(1,highest-1), 'low':max(1,highest-2)}
    remaining = candidates[:]
    chosen = {}
    warnings = []
    # Reserve defense before spending the attack budget or consuming a dual-purpose option.
    order = ([1,0] + list(range(2,count))) if count>1 else [0]
    for index in order:
        if not remaining: break
        slot = slots[index]
        floor = highest-1
        pools = [[x for x in remaining if role in x['tactical']['roles']] for role in (slot['role'],*FALLBACKS[slot['role']])]
        # Prefer the first function that still has an option near the target rank.
        near = next((p for p in pools if any(RANKS.index(x['rank'])>=floor for x in p)),None)
        pool = near or next((p for p in pools if p),[]) or remaining
        if slot['role'] not in ('utility','mobility','support'):
            ranked = [x for x in pool if x['rank']!='E']
            if ranked: pool = ranked
        # Don't spend the only option for a later core function when another fits.
        for later in order[order.index(index)+1:]:
            needed = slots[later]['role']
            options = [x for x in remaining if needed in x['tactical']['roles']]
            if len(options)==1:
                alternatives = [x for x in pool if x['id']!=options[0]['id']]
                if alternatives: pool = alternatives
        if slot['role']=='mobility':
            mobile = [x for x in pool if x['tactical']['activation'] in ('action','bonus')]
            if mobile: pool = mobile
        if index == 1 and count > 1:
            reliable = [x for x in pool if x['tactical']['reliableDefense']]
            if reliable: pool = reliable
            affordable = [x for x in pool if x['custo_numerico']<=s['cp']/3]
            if affordable: pool = affordable
        if index == 0 and count > 1:
            defense_cost = chosen[1]['custo_numerico'] if 1 in chosen else 0
            affordable = [x for x in pool if x['tactical']['routineAttack'] and
                          (c['class']=='Minion' or 2*x['custo_numerico']+defense_cost<=s['cp'])]
            if affordable: pool = affordable
        concentration = sum(x['tactical']['concentration'] for x in chosen.values())
        reactions = sum(x['tactical']['activation']=='reaction' for x in chosen.values())
        usable = [x for x in pool if (concentration<2 or not x['tactical']['concentration']) and
                  (reactions<2 or x['tactical']['activation']!='reaction')]
        if usable: pool = usable
        # Never two ranks below the ceiling while a related function offers something closer;
        # the economic attack and the defense keep their chakra and reliability filters.
        if not (count>1 and index in (0,1)) and not any(RANKS.index(x['rank'])>=floor for x in pool):
            wider = [x for p in pools for x in p if RANKS.index(x['rank'])>=floor and
                     (concentration<2 or not x['tactical']['concentration']) and
                     (reactions<2 or x['tactical']['activation']!='reaction')]
            if wider: pool = list({x['id']:x for x in wider}.values())
        target = targets[slot['band']]
        if slot['band']=='low' and any(RANKS.index(x['rank'])<=target for x in pool):
            pool = [x for x in pool if RANKS.index(x['rank'])<=target]
        else:
            distance = min(abs(RANKS.index(x['rank'])-target) for x in pool)
            pool = [x for x in pool if abs(RANKS.index(x['rank'])-target)==distance]
        ranks = Counter(x['rank'] for x in pool)
        seen_roles = {role for x in chosen.values() for role in x['tactical']['roles']}
        has_bonus = any(x['tactical']['activation']=='bonus' for x in chosen.values())
        def kit_weight(x):
            value = weight(x) / ranks[x['rank']]  # Catalogue size must not favor D.
            value *= .5 ** abs(RANKS.index(x['rank'])-target)
            if slot['band']=='low': value *= 1/(1+x['custo_numerico']/5)
            if set(x['tactical']['roles'])-seen_roles: value *= 1.5
            if count>=5 and not has_bonus and x['tactical']['activation']=='bonus': value *= 2
            return value
        entry = rng.choices(pool,weights=[kit_weight(x) for x in pool],k=1)[0]
        chosen[index] = entry
        remaining.remove(entry)
    assignments = []
    for index,slot in enumerate(slots):
        entry = chosen.get(index)
        met = bool(entry and slot['role'] in entry['tactical']['roles'])
        if not met:
            warnings.append(f"{slot['purpose']}: não foi possível reservar uma técnica de {ROLE_LABELS[slot['role']].lower()} com os filtros atuais.")
        assignments.append(dict(slot,catalogId=entry['id'] if entry else None,
                                rank=entry['rank'] if entry else None, targetRank=RANKS[min(targets[slot['band']],highest)], met=met))
    kit = [chosen[i] for i in sorted(chosen)]
    if count>1 and 0 in chosen:
        attack = chosen[0]
        defense_cost = chosen[1]['custo_numerico'] if 1 in chosen else 0
        if (not attack['tactical']['routineAttack'] or
                2*attack['custo_numerico']+defense_cost>s['cp']):
            warnings.append('Não foi possível garantir dois usos do ataque econômico e uma defesa com a reserva de chakra e os filtros atuais.')
    if count>1 and 1 in chosen and not chosen[1]['tactical']['reliableDefense']:
        warnings.append('A defesa reservada depende de condições adicionais; confira o gatilho no texto da técnica.')
    for index,entry in chosen.items():
        if slots[index]['role']=='mobility' and entry['tactical']['activation'] not in ('action','bonus'):
            warnings.append('A mobilidade reservada depende de um gatilho; não é uma opção livre de reposicionamento.')
    if sum(x['tactical']['concentration'] for x in kit)>2:
        warnings.append('O kit tem mais de duas técnicas de concentração; escolha quais manter durante o combate.')
    if sum(x['tactical']['activation']=='reaction' for x in kit)>2:
        warnings.append('O kit tem mais de duas reações por falta de alternativas para as funções pedidas.')
    below = sum(slots[i]['band']=='high' and RANKS.index(x['rank'])<highest for i,x in chosen.items())
    if below:
        warnings.append(f'{below} técnica(s) principal(is) abaixo do rank máximo por falta de opção compatível com a função e os filtros.')
    return kit, {'strategy':'balanced-1', 'slots':assignments, 'warnings':warnings,
                 'rankCounts':dict(Counter(x['rank'] for x in kit)),
                 'roleCounts':{ROLE_LABELS[role]:sum(role in x['tactical']['roles'] for x in kit)
                               for role in ROLE_LABELS if any(role in x['tactical']['roles'] for x in kit)},
                 'highestAvailableRank':RANKS[highest] if candidates else None}
