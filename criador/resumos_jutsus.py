"""Conservative reading aids from base text, separate from executable combat values."""
import re

SAVE_LABELS = {'strength': ('FOR','Força'), 'dexterity': ('REF','Destreza'),
               'constitution': ('CON','Constituição'), 'intelligence': ('INT','Inteligência'),
               'wisdom': ('SAB','Sabedoria'), 'charisma': ('CAR','Carisma')}
DICE = r'\b\d+d\d+(?:\s*[+−-]\s*\d+(?!\s*d\d))?\b'

# Reviewed directly against the original. Complex effects should prefer a broad label
# over inventing a single roll. Keys are source names, not translated aliases.
OVERRIDES = {
    'Fire Release: Fireball': ('4d6+4 - REF','4d6+4 de fogo; resistência de Destreza (REF), metade no sucesso. Área: esfera de 15 pés de raio.'),
    'Fire Release: Flame Bolt': ('3d10+3 - Ataque','Ataque de Ninjutsu à distância; 3d10+3 de fogo no acerto.'),
    'Medical Release: Healing Elixir': ('Cura 4d6+6','Recupera 4d6+6 PV e remove 2 ranks de Sangramento ou Intoxicado (Envenomed). Consulte as condições e o upcast.'),
    'Brutal Block': ('Reduz arma + 3d6','Reduz a primeira instância de dano de cada turno pelo dano da arma + 3d6; também modifica a margem de crítico.'),
    'Chakra Tentacles': ('3d6 - FOR · recorrente','3d6 contundente e Restrained na falha em resistência de Força; causa dano novamente no início dos turnos da criatura presa.'),
    'Chakra Hands': ('Utilidade · manipulação','Mão espectral para manipular objetos; não pode atacar. Limites e alcance na descrição.'),
    'Water Release: Heavenly Mirror of Hope': ('Reflexão · teste de Ninjutsu','Pode refletir um jutsu após um teste de Ninjutsu. CD e custo são variáveis; consulte a fórmula no texto.'),
}


def quick_summary(j):
    text = re.sub(r'\s+',' ',j['descricao']).strip()
    low = text.lower()
    saves=[]
    for match in re.finditer(r'\b(strength|dexterity|constitution|intelligence|wisdom|charisma)\s+(?:saving\s+throws?|saves?)\b', low):
        code=SAVE_LABELS[match[1]][0]
        if code not in saves:saves.append(code)
    save_text='/'.join(saves)
    suffix = f' - {save_text}' if save_text else ''
    attack = bool(re.search(r'(?:make|making)\s+(?:a|an|one|two|three|four|\d+)\s+(?:\w+[ -]){0,4}attack\b',low))
    # Only base description is consulted. Never use the upcast's first or largest die.
    sentences = re.split(r'(?<=[.!?;])\s+',text)
    damage=[];healing=[];reduction=[];evidence=[]
    conditional=False;recurring=False;multiple=False;modifier=False
    for sentence in sentences:
        lower=sentence.lower()
        dice=[re.sub(r'\s+','',d).replace('−','-').lower() for d in re.findall(DICE,lower)]
        if not dice:continue
        if re.search(r'reduce|reduction|prevent|subtract',lower) and 'damage' in lower:
            reduction.extend(dice);continue
        if re.search(r'regain|recover|restore|heal',lower) and re.search(r'hit points?|health',lower):
            healing.extend(dice);evidence.append(sentence);continue
        if 'damage' in lower and re.search(r'\b(?:deals?|dealing|takes?|taking|suffers?|inflicts?)\b',lower):
            if len(dice)>1:multiple=True
            if re.search(r'\+\s*(?:your|the)|plus (?:your|the).*modifier',lower):modifier=True
            # Self-cost, damage bonuses and weapon replacements are not standalone damage rolls.
            if re.search(r'you (?:also |then |instead )?(?:take|suffer)|additional|extra|bonus|increase|instead|weapon.s? damage|unarmed damage|critical hit',lower):
                conditional=True;continue
            damage.extend(dice);evidence.append(sentence)
            if re.search(r'\bif\b|when|each|every|start|beginning|end of',lower):conditional=True
            if re.search(r'each|every|start|beginning|end of',lower):recurring=True
    damage=list(dict.fromkeys(damage));healing=list(dict.fromkeys(healing))
    if j['nome'] in OVERRIDES:
        label,detail=OVERRIDES[j['nome']];method='reviewed'
    else:
        method='assisted'
        mixed=bool(healing and (damage or 'damage' in low))
        complex_text=bool(re.search(r'choose one|following (?:effects|options)|roll a d\d|roll \d+d\d|random|depending on|for each|per (?:rank|level|round)',low))
        if len(damage)==1 and not healing and not conditional and not complex_text and not multiple and len(saves)<=1:
            label=damage[0]+(' + mod.' if modifier else '')
            label+=(' - Ataque'+(' + '+save_text if save_text else '')) if attack else suffix or ' · dano'
        elif damage:
            label=('Dano recorrente' if recurring else 'Dano condicional' if conditional else 'Danos variáveis')+(suffix if len(saves)<=2 else '')
        elif len(healing)==1 and not mixed and not complex_text:
            label='Cura '+healing[0]
        elif healing:label='Cura / outros efeitos' if mixed else 'Cura variável'
        elif reduction:label='Redução de dano'
        elif attack:label='Ataque'+suffix
        elif saves:label='Efeito'+suffix
        elif re.search(r'teleport|speed|movement|flying|climb|swim',low):label='Mobilidade'
        elif re.search(r'armor class|\b ac\b|resistance|temporary hit points',low):label='Proteção'
        elif re.search(r'advantage|bonus|increase',low):label='Suporte / melhoria'
        else:label='Utilidade'
        detail='Resumo de leitura do efeito base. Consulte a descrição para alvos, duração, gatilhos, dano de arma e modificadores. Ataque e resistência podem resolver efeitos diferentes.'
    return {'label':label, 'detail':detail, 'method':method, 'saves':saves,
            'note':'REF = Destreza; FOR = Força; CON = Constituição; INT = Inteligência; SAB = Sabedoria; CAR = Carisma. O resumo não executa o efeito.'}
