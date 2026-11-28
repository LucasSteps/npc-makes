"""Motor determinístico do perfil de mesa 1.0. Não executa prosa de jutsus."""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import secrets
import unicodedata
from pathlib import Path

from . import jutsus

ROOT = Path(__file__).resolve().parent.parent
ANN = ROOT / 'documentacao' / 'anexos'
PROFILE = 'mesa-1.0'
RANKS = ['D', 'C', 'B', 'A', 'S']
ROLES = ['Striker', 'Defender', 'Lurker', 'Controller', 'Supporter']
CLASSES = ['Minion', 'Standard', 'Elite', 'Solo']
ELEMENTS = ['Fogo', 'Água', 'Vento', 'Terra', 'Raio', 'Não elemental']
ATTRS = ['str', 'dex', 'con', 'int', 'wis', 'cha']
LABELS = {'Striker': 'Ofensivo', 'Defender': 'Defensor', 'Lurker': 'Infiltrador', 'Controller': 'Controlador', 'Supporter': 'Suporte', 'Solo': 'Chefe solo'}


def read(name):
    return json.loads((ANN / f'{name}.json').read_text(encoding='utf-8'))


TABLES = read('dano_pack1')
PACK_TRAITS = read('traits_pack1')
JUTSUS = jutsus.CATALOG
LEGACY_TRAITS = read('traits_planilha')
MENUS = {m['name']: [o['value'] for o in m['options']] for m in read('opcoes_planilha')}
CLANS = [str(c) for c in MENUS['Clã/tipo'] if c != 'Test']
FACTIONS = MENUS['Afiliação']
CHARTS = {c['cell']: c.get('value') for c in json.loads((ROOT / 'pesquisa/fontes/xlsx_chartsmain.json').read_text(encoding='utf-8'))['cells']}
KNOWN_CLANS = {'Uchiha': 'Fogo', 'Yuki': 'Água', 'Hozuki': 'Água', 'Hoshigaki': 'Água', 'Sarutobi': 'Fogo', 'Senju': 'Terra', 'Jiton': 'Terra', 'Konjiki': 'Terra', 'Ranton': 'Raio', 'Namikaze': 'Vento'}
# Clarificação do Pack PDF 20, repetida nos traços de Emboscada.
AMBUSH = 'Emboscada (ao acertar um ataque com vantagem, ou com um aliado a até 5 pés do alvo e sem desvantagem; apenas uma Emboscada por ataque): '
CURATED = {
    4: ('Alvo imóvel', 'Ao conjurar um jutsu que exige ataque contra uma criatura que se moveu menos de 15 pés nesta rodada, faça o ataque com vantagem.'),
    6: ('Perseguição implacável', 'Reação: quando uma criatura ao alcance usa Disengage ou se afasta voluntariamente, mova-se até metade da velocidade em sua direção, sem provocar ataques de oportunidade.'),
    7: ('Revide', 'A próxima rolagem de dano contra a última criatura que lhe causou dano tem vantagem.'),
    10: ('Postura firme', 'Enquanto você não se moveu neste turno, seus jutsus que exigem save não podem ser interrompidos por reações.'),
    11: ('Golpe em arco', 'Ao acertar um ataque corpo a corpo contra uma criatura que tem outra criatura a até 5 pés dela, ambas sofrem o dano do ataque.'),
    12: ('Jutsu de guerra', 'Sempre que conjurar um jutsu, você pode fazer um ataque com arma adicional como parte da mesma ação usada para conjurá-lo.'),
    13: ('Exposto demais', 'Na primeira vez em cada turno em que uma criatura hostil termina o turno dela dentro do alcance de seus Strikes, você pode fazer dois Strikes contra ela.'),
    14: ('Esmagador', 'Na primeira vez em cada turno em que você causa dano à mesma criatura com um Strike e com um jutsu, ela faz um save; na falha, perde a reação até o início do próximo turno dela.'),
    15: ('Imprudente', 'No início do turno, escolha vantagem nos ataques corpo a corpo ou no dano até o fim dele. Inimigos recebem o mesmo benefício contra você até seu próximo turno.'),
    16: ('Ricochete', 'Quando você erra uma rolagem de ataque à distância, pode rolar o ataque novamente (Recarga 3–4).'),
    17: ('Investida selvagem', 'Ao acertar uma criatura com um ataque corpo a corpo, você pode deslizá-la até 10 pés em qualquer direção. Se ela terminar esse movimento adjacente a terreno difícil, a um perigo ou a outra criatura hostil a você, fica Dazed.'),
    18: ('Disparo disperso', 'Ao acertar um ataque de Ninjutsu ou Genjutsu à distância, cada criatura de sua escolha a até 5 pés do alvo que a mesma rolagem de ataque também acertaria sofre o dano e os efeitos do jutsu.'),
    19: ('Conjuração em combo', 'Uma vez por turno, ao conjurar técnicas de pelo menos duas disciplinas de conjuração diferentes no mesmo turno, ganhe 1 Tenacity, mesmo sem ser Elite ou Solo. Ela pode ser gasta para conjurar um jutsu adicional no seu próximo turno na iniciativa e se perde se não for gasta até o fim desse turno.'),
    20: ('Conjuração eficiente', 'Efeitos hostis não podem aumentar o custo de chakra dos jutsus que você conjura.'),
    21: ('Conjuração potente', 'Uma vez por turno, ao causar dano com um jutsu, maximize um número de dados de dano igual ao seu rank: D 1, C 2, B 3, A 4, S 5.'),
    22: ('Fúria primitiva', 'Uma vez por turno, ao causar dano de veneno, ácido ou necrótico com um jutsu, o alvo ganha automaticamente 1 rank da condição associada: veneno, Envenomed; ácido, Corroded; necrótico, Bruised.'),
    23: ('Fúria desenfreada', 'Ao obter um acerto crítico ou acertar uma criatura por 10 ou mais acima da AC dela, faça um ataque adicional contra qualquer criatura ao alcance como parte da mesma ação.'),
    24: ('Guerra de atrito', 'Ao acertar a mesma criatura com um Strike e com um jutsu no mesmo turno, ela não pode se beneficiar da redução ou remoção de condições até o início do seu próximo turno.'),
    25: ('Quebra-foco', 'Ao acertar uma criatura com um Strike ou ataque de jutsu por 10 ou mais acima da AC dela, ela perde a concentração em qualquer jutsu que esteja mantendo.'),
    26: ('Golpe selvagem', 'Ao acertar uma criatura Dazed, Staggered ou Concussed, a AC dela é reduzida em 2 até o fim do próximo turno dela.'),
    27: ('Foco do atacante', 'Ação bônus: concentre-se. Até o fim do turno atual, se fizer um ataque com vantagem, sua margem de crítico também aumenta em +2.'),
    28: ('Conjuração transmutada', 'Ao conjurar um jutsu que impõe save de Força ou Destreza, você pode trocar um pelo outro. Ao conjurar um jutsu que impõe save de Sabedoria ou Carisma, pode trocar um pelo outro. Vale apenas para o save inicial.'),
    29: ('Palavra final', 'Ao reduzir uma criatura a 0 HP, cada criatura hostil que testemunhou isso faz um save; na falha, ganha 3 ranks de Demoralized.'),
    30: ('Nêmesis', 'Quando uma criatura hostil conjura um jutsu dentro do alcance do seu deslocamento, gaste 2 Tenacity ou sua reação para se mover até seu deslocamento total em direção a ela e fazer três Strikes. Se os três acertarem, recupere 1 Tenacity gasta ou a reação gasta, e a conjuração do jutsu é interrompida e dissipada (Interrupt e Dispel).'),
    34: ('Atacar e partir', 'Depois de causar dano a uma criatura, seu movimento não provoca ataques de oportunidade dela até o fim do turno.'),
    35: ('Explorador', 'Ignore terreno difícil, especial e penalidades de terreno ao movimento. Escale e caminhe na água ou paredes sem gastar movimento adicional.'),
    36: ('À vista de todos', 'Você pode tentar se esconder atrás de cobertura parcial ou em obscurecimento leve.'),
    37: ('Passos leves', 'Use Dash ou Disengage como ação bônus. Reação: quando um inimigo fica adjacente, afaste-se até metade de sua velocidade.'),
    39: ('Tática de matilha', 'Se um aliado seu está adjacente ao alvo, seu ataque contra esse alvo tem vantagem.'),
    41: ('Emboscada: ataque furtivo', AMBUSH + 'uma vez por turno, cause dano adicional igual a metade do seu nível em d6.'),
    42: ('Emboscada: corrente', AMBUSH + 'o alvo é puxado até 15 pés em sua direção e fica Grappled se terminar esse movimento adjacente a você. Esse agarrão não exige teste.'),
    43: ('Marca do predador: alvo vital', 'Ação bônus: marque uma criatura que você vê a até 60 pés. Quando a criatura marcada sofre dano contundente, perfurante ou cortante, rola 1d6; com 5 ou 6, ganha vulnerabilidade a esse tipo de dano até o fim do turno atual ou até sofrer esse tipo de dano novamente, o que ocorrer primeiro.'),
    44: ('Posicionamento: elevado', 'Ativo quando você ataca uma criatura estando pelo menos 10 pés acima dela. Ataques dessa posição não podem ser feitos com desvantagem, e o alvo não pode usar a reação em resposta ao ataque.'),
    45: ('Posicionamento: ponto cego', 'Ativo quando você ataca uma criatura que causou dano a um aliado seu no turno imediatamente anterior. Ataques dessa posição só são percebidos quando acertam, e o alvo não pode usar reações defensivas em resposta.'),
    46: ('Habilidade superior', 'Ao passar em um save contra uma criatura hostil, você pode fazer um ataque de oportunidade contra ela ou conjurar nela o jutsu de menor rank que conhece que exija save.'),
    47: ('Perícia superior', 'Quando você participa de um teste de perícia resistido, como parte do teste faça dois Strikes contra a criatura que o provocou, se ela estiver ao alcance.'),
    48: ('Golpe na garganta', 'Ao acertar uma criatura com um ataque corpo a corpo enquanto está escondido, o alvo não pode conjurar jutsus com componente de selos de mão (HS) nem falar até o fim do próximo turno dele.'),
    49: ('Emboscada: dano colateral', AMBUSH + 'cada criatura de sua escolha a até 10 pés do alvo sofre dano igual à metade do dano causado pelo ataque que acionou a Emboscada.'),
    50: ('Marca do predador: guarda quebrada', 'Ação bônus: marque uma criatura que você vê a até 60 pés. Enquanto estiver marcada e com menos da metade dos HP, ela sofre −2 na AC e não pode se beneficiar de jutsus que aumentariam a AC dela.'),
    51: ('Marca do predador: alvo quebrado', 'Ação bônus: marque uma criatura que você vê a até 60 pés. Enquanto ela tiver menos da metade dos HP, você ignora a DR dela.'),
    52: ('Posicionamento: alavanca', 'Ativo quando você ataca uma criatura Grappled ou Restrained. Ataques dessa posição acionam automaticamente seu traço de Emboscada, mesmo sem as condições normais dela.'),
    53: ('Fio letal', 'Ao obter um acerto crítico, faça um Strike adicional como parte da mesma ação.'),
    54: ('Sem escapatória', 'Quando uma criatura hostil engajada com você tenta usar Disengage ou se afasta mais de 5 pés de você, você pode conjurar um jutsu como reação a esse movimento.'),
    55: ('Emboscada: roubo de identidade', AMBUSH + 'o alvo perde acesso a uma característica de classe ou de clã à sua escolha até o fim do encontro, temporariamente selada. Uma criatura só pode ter uma característica selada assim por vez. Ela recupera o acesso antes se usar um efeito que remova ranks de uma condição Mental, se deixar você Dazed ou se você morrer.'),
    56: ('Marca do predador: até a morte', 'Ação bônus: marque uma criatura que você vê a até 60 pés. Enquanto ela estiver marcada e bloodied, você recupera HP iguais ao dano que causar a ela.'),
    57: ('Golpe de misericórdia', 'Ao causar dano a uma criatura com metade ou menos dos HP totais, ela não pode recuperar HP até o início do seu próximo turno.'),
    58: ('Matador', 'Ao causar dano a uma criatura com metade ou menos dos HP, sua margem de crítico aumenta em +2.'),
    59: ('Sem saída', 'Ao reduzir uma criatura a 0 HP, ela falha automaticamente em 2 saves contra a morte e faz o próximo save contra a morte com penalidade de 1d4.'),
    60: ('Caçador inevitável', 'No fim de cada um de seus turnos, você sabe automaticamente onde está cada criatura que danificou em qualquer momento deste combate, independentemente de distância, ocultação ou efeitos que normalmente impediriam a detecção. Essa percepção conta como sentido de chakra (chakra sense).'),
    61: ('Barreira: baluarte', 'Ação bônus: crie uma zona de raio 5 pés a até 30 pés. Até seu próximo turno, aliados nela não podem ser movidos contra a vontade nem sofrer redução hostil de AC. Barreira Ninjutsu/Fuinjutsu D.'),
    67: ('Marca de proteção', 'Ação bônus: marque um aliado que você vê a até 30 pés, exceto você. Ele não pode cair Prone e tem vantagem para resistir a Grappled e Restrained. Uma marca ativa; termina se transferida, se você morrer ou no fim do combate. Pode ser removida por efeitos que removem ranks de condições.'),
    68: ('Inabalável', 'Na primeira vez em que ficar abaixo de metade dos HP máximos neste combate, ganhe HP temporários iguais a duas vezes seu nível.'),
    71: ('Barreira: abrigo', 'Ação bônus: crie uma zona de raio 5 pés a até 30 pés. Até seu próximo turno, aliados nela têm vantagem nos saves contra cones e linhas. Barreira Ninjutsu/Fuinjutsu C.'),
    72: ('Barreira: reforço', 'Ação bônus: crie uma zona de raio 5 pés a até 30 pés. Até seu próximo turno, os HP temporários de aliados nela não podem ser ignorados nem reduzidos a 0 por efeitos que não causam dano. Barreira Ninjutsu/Fuinjutsu C.'),
    73: ('Interceptar: onda de choque', 'Reação: quando um aliado a até 10 pés sofreria dano de qualquer fonte, sofra todo o dano no lugar dele. Depois, cada criatura hostil a até 10 pés de você sofre dano conforme seu rank: D 10, C 15, B 20, A 25, S 30.'),
    74: ('Interceptar: redirecionar', 'Reação: quando um aliado a até 10 pés ganharia uma condição por falhar em um save, receba essa condição no lugar dele, com o rank total. Depois, reduza em 1 rank outra condição que você esteja sofrendo.'),
    75: ('Marca de proteção: resiliência', 'Ação bônus: marque um aliado que você vê a até 30 pés, exceto você. Ele tem vantagem em saves contra um tipo de condição à sua escolha: Física, Mental, Elemental ou Sensorial. A marca é permanente até ser movida, até você morrer ou até o fim do combate; mova-a para outro aliado com uma ação bônus.'),
    76: ('Marca de proteção: punição repetida', 'Ação bônus: marque uma criatura hostil que você vê a até 30 pés. Ela tem desvantagem nos ataques se atacar a mesma criatura mais de uma vez no turno. A marca dura até o início do seu próximo turno.'),
    77: ('Manter posição', 'Reação: quando um aliado a até 10 pés ganharia uma condição por falhar em um save, faça-o refazer o save com vantagem. No sucesso, reduza em 1 rank uma condição que você esteja sofrendo, exceto Prone, Grappled ou Restrained.'),
    78: ('Guardião', 'Reação: quando uma criatura hostil a até 10 pés conjura um jutsu que afeta um de seus aliados, faça dois Strikes ou conjure um jutsu contra ela. Se os dois Strikes acertarem, ou se seu jutsu acertar ou ela falhar no save contra ele, o jutsu dela é interrompido e dissipado.'),
    79: ('Marca de proteção: resistência', 'Ação bônus: marque um aliado que você vê a até 30 pés, exceto você. Ele ganha resistência a dois tipos de dano à sua escolha. A marca dura até o início do seu próximo turno.'),
    80: ('Barreira: fortaleza', 'Ação bônus: crie uma zona de raio 5 pés a até 30 pés. Até seu próximo turno, aliados nela transferem para você metade do dano que sofrem; aplique sua própria DR, resistências e imunidades a esse dano. Barreira Ninjutsu/Fuinjutsu B.'),
    81: ('Interceptar: mãos quebradas', 'Reação: quando um aliado a até 10 pés sofreria dano de qualquer fonte, sofra todo o dano no lugar dele. Se a criatura que causou o dano estiver a até 10 pés, ela faz um save; na falha, tem as mãos esmagadas e não pode formar selos de mão até o fim do próximo turno dela.'),
    82: ('Vontade de ferro', 'Ao ganhar uma condição Mental, reduza o rank dela em 1 antes de aplicá-la; se chegar a 0, ela não é aplicada. Depois de usado, este traço só pode ser usado de novo no início do seu próximo turno.'),
    83: ('Resoluto', 'Uma vez por turno, ao falhar em um save contra uma característica ou traço, role-o novamente imediatamente e use o maior resultado.'),
    84: ('Resistir', 'Na primeira vez em que você sofreria dano que o deixaria abaixo de metade dos HP máximos, o dano é reduzido para deixá-lo com exatamente metade dos HP máximos.'),
    85: ('Vanguarda', 'Aliados a até 10 pés de você podem usar seu maior bônus de save nos saves que fizerem. Um aliado que se beneficia deste traço não pode fazê-lo de novo até o fim do seu próximo turno.'),
    86: ('Defesa contra críticos', 'Enquanto seus HP estiverem acima da metade do máximo, trate acertos críticos contra você como acertos normais.'),
    87: ('Guarda soberana', 'Uma vez por turno, reação: quando um aliado a até 10 pés seria reduzido a 0 HP, mova-se imediatamente até seu deslocamento total em direção a ele sem provocar ataques de oportunidade. Se terminar adjacente a ele, todo o dano é redirecionado para você.'),
    88: ('Vigília eterna', 'Você não fica inconsciente ao ser reduzido a 0 HP: faz seu turno imediatamente com as condições Staggered, Dazed e Slowed. Ao fim desse turno, se ainda estiver com 0 HP, morre.'),
    89: ('A muralha', 'Ao conjurar um jutsu que reduz dano, aumenta a AC ou concede HP temporários, todos os aliados a até 15 pés de você recebem o mesmo benefício pela mesma duração.'),
    90: ('O mártir', 'Quando seus HP chegam a 0 e você morreria, permanece de pé, mas não pode atacar, conjurar jutsus, consumir itens, recuperar HP nem usar traços de natureza ofensiva. Mantém seu lugar na iniciativa, mas move no máximo metade do deslocamento no seu turno. Na primeira vez em cada rodada em que um aliado a até 20 pés de você sofreria dano, gaste a reação para se interpor e reduzir esse dano a 0. Se você sofrer dano igual ao seu nível, o traço é suprimido e você morre de vez.'),
    91: ('Aura: aprisionamento', 'Inimigos tratam a área da aura como terreno difícil. Quem começa o turno nela faz um save de Força; na falha, sua velocidade fica zero até o fim do turno. A escolha de Força pertence ao perfil de mesa.'),
    95: ('Distração', 'Uma criatura que falha no save contra seu jutsu sofre −1d4 nos ataques que fizer no próximo turno dela.'),
    101: ('Aura: disrupção', 'Inimigos na aura pagam +4 CP para cada componente além do primeiro ao conjurar uma técnica com vários componentes.'),
    102: ('Aura: ponto fraco', 'Criaturas hostis que terminam o turno na aura enquanto se concentram em um jutsu tratam a AC como 1 menor para cada jutsu em concentração dentro da aura.'),
    103: ('Aura: sobrecarga sensorial', 'Criaturas hostis na aura não podem se beneficiar de vantagem. Se teriam vantagem em um ataque, teste ou save, ganham 1 rank de Dazzled no lugar.'),
    104: ('Aura: sofrimento prolongado', 'Para criaturas hostis na aura, condições deixam de terminar no fim do turno de qualquer criatura. Se uma criatura com uma condição que já teria terminado encerra o turno fora da aura, a condição termina.'),
    105: ('Conversão de condição elemental', 'Reação: quando uma criatura hostil tem ranks de qualquer condição Elemental, escolha uma dessas condições e converta-a em ranks de Weakened, Shaken ou Concussed.'),
    106: ('Conversão de condição física', 'Reação: quando uma criatura hostil tem ranks de qualquer condição Física, escolha uma dessas condições e converta-a em ranks de Burned, Chilled, Shocked, Envenomed ou Concussed.'),
    107: ('Mobilidade punida', 'Quando uma criatura hostil gasta 20 pés ou mais de movimento se aproximando de você, ela provoca, uma vez, ataques de oportunidade com Strikes de todos os seus aliados.'),
    108: ('Controle manipulador', 'Uma vez por turno, quando um inimigo falha no save contra seu jutsu, mova-o até 20 pés para um espaço que você vê por uma ilusão menor.'),
    109: ('Aura: alucinação', 'Criaturas hostis que começam o turno na aura não podem escolher criaturas individuais como alvo de ataques ou jutsus até terminarem um turno fora dela. Efeitos de área deixam de distinguir aliados de inimigos e afetam todas as criaturas na área.'),
    110: ('Tempo emprestado', 'Quando você aplica uma condição a uma criatura, ela não expira sozinha nem pode ser removida por jutsu. Persiste até um aliado da criatura afetada gastar a ação bônus para assumir os efeitos da condição, até essa criatura morrer ou até o fim do combate.'),
    111: ('Escolha a dedo', 'No início do seu turno, escolha um aliado, exceto você. Até o início do seu próximo turno, ele não provoca reações de criaturas hostis a ele.'),
    112: ('Pressão implacável', 'Reação: quando uma criatura hostil a até 60 pés passa em um save contra um jutsu seu ou de um aliado, obrigue-a a rolar o save de novo imediatamente e usar o menor resultado.'),
    113: ('Drenar ímpeto', 'Reação: quando uma criatura hostil a até 60 pés usa a ação bônus para qualquer fim, faça outra criatura no mesmo alcance perder a ação bônus no próximo turno dela.'),
    114: ('Sofrimento espelhado', 'Uma vez por turno, reação: ao ganhar ranks de qualquer condição, exceto Grappled, Restrained ou Prone, escolha uma criatura que você vê. Ela faz um save e, na falha, ganha todas as condições que você tem no momento.'),
    115: ('Aura: isolamento', 'Criaturas hostis na aura não podem ser alvo de jutsus benéficos, da ação Help nem de bônus concedidos por aliados vindos de criaturas fora da aura. Efeitos já ativos quando a criatura entra na aura ficam suprimidos até ela terminar um turno fora dela.'),
    116: ('Aura: entropia', 'Criaturas hostis na aura recebem apenas metade da cura.'),
    117: ('Quebrar vontade', 'Quando uma criatura hostil a até 60 pés falha em um save contra um jutsu seu ou de um aliado, ganha uma Marca de Pressão. Com 3 marcas, usa seu menor bônus de save em todos os saves. Efeitos que removem ranks de uma condição Mental removem as marcas.'),
    118: ('Escolha dolorosa', 'Reação: quando uma criatura hostil a até 60 pés gasta a ação, escolha outra criatura; ela faz um save e, na falha, não pode realizar uma ação no turno seguinte dela. Cada criatura só pode ser alvo deste traço uma vez por combate.'),
    119: ('Sobrescrever', 'Uma vez por turno, reação: quando uma criatura hostil conjura um jutsu, ela faz um save. Na falha, o custo de chakra e o tempo de conjuração são gastos, mas, em vez dos efeitos normais, aplicam-se os efeitos de um jutsu que você conhece, à sua escolha.'),
    120: ('Malícia', 'Quando uma criatura hostil a até 60 pés falha em um save contra um jutsu seu, ganha uma Marca de Malícia. Para cada marca, ela sofre +5 de dano de seus aliados. Efeitos que removem ranks de uma condição Física removem as marcas.'),
    125: ('Encorajar', 'Ação bônus: um aliado a até 30 pés tem vantagem no próximo save até seu próximo turno. Se passar, você recupera CP iguais ao seu nível, até o máximo.'),
    127: ('Ataque coordenado', 'Ao realizar Strikes, troque um de seus ataques por um Strike imediato de um aliado a até 30 pés, fora do turno dele.'),
    128: ('Acelerar', 'Ação bônus: um aliado a até 30 pés pode repetir uma rolagem de dano e usar o maior resultado até seu próximo turno. Cada criatura só recebe esse benefício uma vez por rodada.'),
    130: ('Presença fortificante', 'Reação: quando um aliado a até 30 pés passa em um save, outro aliado recebe vantagem no próximo d20 antes do fim do próximo turno dele.'),
    131: ('Aura: celeridade', 'Aliados que começam o turno na aura ganham +20 pés de velocidade e ignoram terreno difícil.'),
    132: ('Aura de comando: tenacidade', 'Aliados na aura com menos da metade dos HP ganham um rank de Mastery em seus saves, e os ataques deles não podem ser feitos com desvantagem.'),
    133: ('Ressonância: visão compartilhada', 'Ação bônus: coloque uma Marca de Ressonância em um aliado que você vê a até 60 pés. Criaturas marcadas podem ver pelos olhos umas das outras à vontade, ignorando cegueira e ocultação entre elas. Com as três marcas ativas, elas não podem ser surpreendidas e passam automaticamente em testes de Perception para detectar criaturas escondidas.'),
    134: ('Ressonância: solidariedade', 'Ação bônus: coloque uma Marca de Ressonância em um aliado que você vê a até 60 pés. A criatura marcada ganha +1 em todos os saves. Com três criaturas marcadas, as três também ganham resistência ao último tipo de dano que atingiu qualquer uma delas, até o início da próxima rodada.'),
    135: ('Investimento: escudo', 'Ao conjurar um jutsu Defensivo em um aliado, ele ganha 1 acúmulo de investimento na mesma conjuração. Com 1 acúmulo, pode refazer um save falho uma vez por rodada. Com 2, ganha resistência a qualquer condição que ainda não tenha. Com 3, fica imune à próxima condição que lhe seria aplicada.'),
    136: ('Reposicionamento coordenado', 'Uma vez por turno, ao se mover no seu turno, escolha um aliado a até 30 pés. Ele se move imediatamente até metade do deslocamento como ação livre, pelo caminho que você escolher, terminando em qualquer espaço desocupado.'),
    137: ('Quebra de restrição', 'Ação bônus: escolha um aliado a até 30 pés afetado por uma condição que restrinja a economia de ações, como Dazed, Staggered ou Slowed. Até o fim do próximo turno dele, ele ignora as restrições de ação de uma dessas condições, agindo como se ela não existisse.'),
    138: ('Ímpeto emprestado', 'Reação: quando um aliado a até 30 pés usa a ação Dash, gaste sua reação no lugar da ação dele; ele mantém a ação para usar no turno.'),
    139: ('Aura de comando: avanço', 'Aliados na aura que conjuram um jutsu podem, logo após conjurar, mover-se até metade do deslocamento como ação livre, sem provocar ataques de oportunidade.'),
    140: ('Ressonância: fardo compartilhado', 'Ação bônus: coloque uma Marca de Ressonância em um aliado que você vê a até 60 pés. Reação: quando uma criatura marcada ganharia mais de 1 rank de uma condição, distribua esses ranks igualmente entre todas as criaturas marcadas, 1 rank para cada, até não restar nenhum, em vez de o alvo receber o total.'),
    141: ('Investimento: maré crescente', 'Uma vez por turno, ao conjurar em um aliado, exceto você, um jutsu que restaure HP, conceda algum bônus, resistências ou imunidades ou seja de apoio de outra forma, ele ganha 1 acúmulo de investimento. Com 1 acúmulo, conjura o próximo jutsu sem gastar chakra. Com 2, pode conjurar dois jutsus na mesma ação. Com 3, o próximo jutsu que conjurar não pode ser interrompido, anulado nem receber reações de forma alguma.'),
    143: ('Válvula de pressão', 'Reação: quando um aliado a até 30 pés falharia em um save, gaste metade do seu chakra restante para que ele trate a falha como sucesso.'),
    144: ('Retirada tática', 'Reação: quando um aliado a até 30 pés provocaria um ataque de oportunidade, teleporte-o até 15 pés para um espaço desocupado à sua escolha antes que os ataques das criaturas hostis sejam resolvidos.'),
    145: ('Aura de comando: ímpeto', 'Uma vez por turno, aliados na aura podem conjurar um jutsu e fazer um Strike como parte da mesma ação.'),
    146: ('Ressonância: reação em cadeia', 'Ação bônus: coloque uma Marca de Ressonância em um aliado que você vê a até 60 pés. Quando uma criatura marcada obtém um acerto crítico, cada outra criatura marcada pode fazer imediatamente um Strike ou conjurar o jutsu de menor rank que conhece.'),
    147: ('Investimento: fortaleza', 'Só pode ser escolhido com outro traço de Investimento. No lugar do efeito de 3 acúmulos desse traço, a criatura com 3 acúmulos de investimento fica imune a todas as condições enquanto durar o investimento.'),
    148: ('Último recurso', 'No início de cada rodada, antes de qualquer criatura agir, identifique a criatura hostil mais importante na iniciativa e comunique isso a todos os aliados ao mesmo tempo. Aliados que tiverem essa criatura como alvo são tratados como 2 níveis acima para calcular o dano.'),
    149: ('Apoio imortal', 'Ao ser reduzido a 0 HP, você não morre de imediato: entra em Transe de Apoio, mantendo apenas a reação e seus traços de Aura de comando, se tiver. Uma vez por rodada, pode gastar a reação para acionar um de seus traços de Supporter tendo um aliado como alvo. O transe termina, e você morre, ao sofrer qualquer dano adicional ou no fim do combate.'),
    150: ('Convergência harmônica', 'Uma vez por turno, quando um aliado seu causa dano ou impõe uma condição a uma criatura, ela ganha 1 Marca de Harmonia até o fim da rodada atual. Para cada marca, todos os seus aliados são tratados como 1 nível acima para calcular o dano contra ela.'),
}


def fold(value):
    return ''.join(c for c in unicodedata.normalize('NFD', str(value)).casefold() if not unicodedata.combining(c))


def integer(value, lo, hi, name):
    try:
        number = float(value)
    except (ValueError, TypeError):
        raise ValueError(f'{name}: informe um número inteiro.') from None
    if not math.isfinite(number) or not number.is_integer() or not lo <= number <= hi:
        raise ValueError(f'{name}: use um inteiro entre {lo} e {hi}.')
    return int(number)


def text_limit(value, length=1000):
    return str(value or '').strip()[:length]


def auto_rank(level):
    return RANKS[min((level - 1) // 4, 4)]


def metadata():
    return {'profile': PROFILE, 'clans': CLANS, 'factions': FACTIONS, 'roles': ROLES, 'classes': CLASSES,
            'elements': ELEMENTS, 'ranks': RANKS, 'labels': LABELS, 'jutsuDefaults': jutsus.DEFAULTS,
            'counts': {'jutsus': len(JUTSUS), 'traits': len(PACK_TRAITS), 'legacyTraits': len(LEGACY_TRAITS)},
            'curatedTraits': len(CURATED)}


def normalize(options, rng, randomize=False, locks=()):
    if options is not None and not isinstance(options, dict):
        raise ValueError('Configuração inválida.')
    if not isinstance(locks, (list, tuple, set)):
        raise ValueError('A lista de campos travados é inválida.')
    o = dict(options or {})
    if o.get('profile', PROFILE) != PROFILE:
        raise ValueError('Perfil não suportado. Use Mesa 1.0.')
    if randomize:
        values = {'level': lambda: rng.randint(1, 20), 'rank': lambda: 'Auto',
                  'clan': lambda: rng.choice(CLANS[:30]), 'faction': lambda: rng.choice(FACTIONS[:10]),
                  'role': lambda: rng.choice(ROLES), 'element': lambda: 'Auto',
                  'attitude': lambda: rng.choice(['Hostil', 'Neutro', 'Aliado']),
                  'armor': lambda: rng.choice(['Leve', 'Média', 'Pesada']), 'name': lambda: ''}
        for key, value in values.items():
            if key not in locks:
                o[key] = value()
        if 'class' not in locks:
            level = integer(o.get('level', 8), 1, 30, 'Nível')
            choices = ['Minion', 'Standard'] + (['Elite'] if level >= 3 else []) + (['Solo'] if level >= 5 else [])
            o['class'] = rng.choice(choices)
        if 'level' not in locks:
            o['level'] = max(int(o.get('level', 8)), {'Elite': 3, 'Solo': 5}.get(o.get('class'), 1))
        o.pop('attributes', None)
    level = integer(o.get('level', 8), 1, 30, 'Nível')
    cls = o.get('class', 'Standard')
    if cls not in CLASSES:
        raise ValueError('Classe de adversário inválida.')
    if level < {'Elite': 3, 'Solo': 5}.get(cls, 1):
        raise ValueError('Neste perfil, Elite começa no nível 3 e Solo no nível 5. Ajuste o nível ou a classe.')
    rank = o.get('rank', 'Auto')
    rank = auto_rank(level) if rank == 'Auto' else rank
    if rank not in RANKS:
        raise ValueError('Rank inválido.')
    role = o.get('role', 'Controller')
    if role == 'Aleatório': role = rng.choice(ROLES)
    if cls == 'Solo': role = 'Solo'
    elif role not in ROLES: raise ValueError('Escolha uma função tática válida.')
    clan = o.get('clan', 'Uchiha')
    if clan == 'Aleatório': clan = rng.choice(CLANS[:30])
    if clan not in CLANS: raise ValueError('Clã não encontrado no catálogo.')
    faction = o.get('faction', 'Leaf Shinobi')
    if faction == 'Aleatória': faction = rng.choice(FACTIONS[:10])
    if faction not in FACTIONS: raise ValueError('Afiliação inválida.')
    element = o.get('element', 'Auto')
    if element == 'Auto': element = KNOWN_CLANS.get(clan, rng.choice(ELEMENTS))
    if element not in ELEMENTS: raise ValueError('Natureza inválida.')
    armor = o.get('armor', 'Leve')
    if armor not in ['Leve', 'Média', 'Pesada']: raise ValueError('Armadura inválida.')
    attitude = o.get('attitude', 'Hostil')
    if attitude not in ['Hostil', 'Aliado', 'Neutro']: raise ValueError('Atitude inválida.')
    kind = o.get('kind', 'combat')
    if kind not in ['combat', 'story']: raise ValueError('Tipo de NPC inválido.')
    c = {'profile': PROFILE, 'level': level, 'rank': rank, 'class': cls, 'role': role, 'clan': clan,
         'faction': faction, 'element': element, 'armor': armor, 'attitude': attitude, 'kind': kind,
         'players': integer(o.get('players', 4), 1, 10, 'Jogadores'),
         'complexity': integer(o.get('complexity', 2), 1, 3, 'Complexidade'),
         'name': text_limit(o.get('name'), 90), 'iconic': bool(o.get('iconic', False))}
    c.update(jutsus.normalize(o))
    if isinstance(o.get('attributes'), dict):
        c['attributes'] = {a: integer(o['attributes'].get(a, 0), -5, 15, a.upper()) for a in ATTRS}
    return c


def stats(config):
    c = config; level = c['level']; cls = c['class']; role = c['role']
    elite = cls in ('Elite', 'Solo'); row = level + 6
    values = [int(CHARTS[f'{col}{row}']) for col in ('PQRSTU' if elite else 'IJKLMN')]
    priorities = {'Striker': ['str','con','dex','wis','int','cha'], 'Defender': ['con','str','dex','wis','int','cha'],
                  'Lurker': ['dex','int','con','wis','cha','str'], 'Controller': ['int','wis','con','dex','cha','str'],
                  'Supporter': ['wis','con','int','dex','cha','str'], 'Solo': ['int','con','dex','wis','str','cha']}
    attrs = dict(zip(priorities[role], sorted(values, reverse=True)))
    if 'attributes' in c: attrs = dict(c['attributes'])
    if c['iconic']:
        attrs[priorities[role][0]] += 1  # +2 score = +1 modifier; explicit profile allocation.
    pb = 3 + (level - 1) // 3
    rolemods = {'Striker': (1.3,.6,2,0,15), 'Defender':(1.4,.8,-1,1,10), 'Lurker':(.7,1.2,-2,1,25),
                'Controller':(.8,1.2,0,2,0), 'Supporter':(.8,.8,1,0,5), 'Solo':(0,0,0,0,0)}[role]
    clanmods = {'Senju':(.5,0),'Uzumaki':(0,.5),'Construct':(.5,.5),'Demon':(1,1),'Plant':(0,1),
                'Monstrosity':(1.5,0),'Sage Creature':(1,1),'Mutant':(.5,.5),'Undead':(.5,.5)}.get(c['clan'],(0,0))
    reserve = {'Minion':0,'Standard':0,'Elite':1.25,'Solo':1.5+.5*c['players']}[cls]
    avg = {'D':4,'C':5,'B':6,'A':7,'S':11}[c['rank']]
    iconic = int(c['iconic'])
    # Integer hundredths prevent binary float rounding from losing a hit point.
    def reserve_value(i):
        coefficient = 100 + round(100*rolemods[i]) + round(100*clanmods[i]) + round(100*reserve) + 100*iconic
        return 10 + attrs['con']*level + avg*level*coefficient//100
    hp = 10+level if cls=='Minion' else max(1,reserve_value(0))
    cp = 0 if cls=='Minion' else max(0,reserve_value(1))
    classbonus = {'Minion':-2,'Standard':0,'Elite':1,'Solo':2}[cls]
    defensive = RANKS.index(c['rank'])-1
    defensive = max(0,defensive)
    armorpart = {'Leve':1+attrs['dex'],'Média':4+math.floor(attrs['dex']/2),'Pesada':6}[c['armor']]
    band = 0 if level<7 else 1 if level<11 else 2 if level<14 else 3 if level<17 else 4
    ac = max(1,10+math.ceil(level/4)+armorpart+band+rolemods[2]+classbonus+iconic)
    dr = 2+defensive*{'Leve':0,'Média':1,'Pesada':2}[c['armor']]+(3 if role=='Defender' else 0)
    initiative = pb//2+attrs['dex']+{'Minion':-2,'Standard':0,'Elite':2,'Solo':3}[cls]+iconic
    speed = 30+rolemods[4]
    save_count = 2 if level<=8 else 3 if level<=16 else 4
    proficient = priorities[role][:save_count]
    saves = {a:attrs[a]+(pb if a in proficient else pb//2)+rolemods[3]+max(0,classbonus) for a in ATTRS}
    disciplines = {'Ninjutsu':'int','Genjutsu':'wis','Taijutsu':'str'}
    attacks = {d:{'attack':pb+attrs[a]+iconic,'dc':8+pb+attrs[a]+max(0,classbonus)+iconic,'attribute':a} for d,a in disciplines.items()}
    if c['clan']=='Demon':
        for x in attacks.values(): x['attack']+=1; x['dc']+=1
    if c['clan']=='Sage Creature': attacks['Ninjutsu']['attack']+=1; attacks['Taijutsu']['attack']+=2
    if c['clan'] in ('Monstrosity','Mutant'):
        for d in (['Taijutsu'] if c['clan']=='Monstrosity' else ['Taijutsu','Genjutsu']):
            attacks[d]['attack']+=1; attacks[d]['dc']+=1
    td = math.ceil(level/2) if cls=='Elite' else level if cls=='Solo' else 0
    extra = 1 if cls=='Elite' else max(c['players']-1,0) if cls=='Solo' else 0
    if c['attitude'] != 'Hostil': extra=0  # project policy: allies don't receive boss action budget.
    skilldefs = {'Striker':[('Martial Arts','str'),('Athletics','str'),('Perception','wis')],
                 'Defender':[('Athletics','str'),('Chakra Control','con'),('Insight','wis')],
                 'Lurker':[('Stealth','dex'),('Acrobatics','dex'),('Perception','wis')],
                 'Controller':[('Ninshou','int'),('Illusions','wis'),('Perception','wis')],
                 'Supporter':[('Medicine','wis'),('Chakra Control','con'),('Insight','wis')],
                 'Solo':[('Ninshou','int'),('Chakra Control','con'),('Perception','wis')]}[role]
    skills = [{'name':n,'bonus':attrs[a]+pb,'attribute':a} for n,a in skilldefs]
    traces = [
        {'name':'HP','formula':f'10 + {level}' if cls=='Minion' else f'floor(10 + {attrs["con"]} × {level} + {avg} × {level} × (1 + {rolemods[0]} + {reserve} + {clanmods[0]} + {iconic}))','result':hp,'source':'Bingo PDF 8; Pack PDF 1–5; coeficientes de role do XLSX'},
        {'name':'CP','formula':'Sem reserva — Minion' if cls=='Minion' else f'floor(10 + {attrs["con"]} × {level} + {avg} × {level} × (1 + {rolemods[1]} + {reserve} + {clanmods[1]} + {iconic}))','result':cp,'source':'Bingo PDF 8; Pack PDF 1–5'},
        {'name':'AC','formula':f'10 + {math.ceil(level/4)} + {armorpart} (armadura) + {band} (nível) + {rolemods[2]} (role) + {classbonus} (classe) + {iconic}','result':ac,'source':'Base Adversary!N8; bônus de classe/Iconic do Pack; composição Mesa 1.0'},
        {'name':'Proficiência','formula':f'3 + floor(({level} − 1) / 3)','result':pb,'source':f'ChartsMain!D{row}'},
        {'name':'Tenacity','formula':'ceil(nível / 2)' if cls=='Elite' else 'nível' if cls=='Solo' else 'Sem reserva','result':td,'source':'Pack PDF 4'},
        {'name':'Atributos','formula':'Distribuição manual' if 'attributes' in c else 'Linha da tabela, ordenada pela função tática','result':', '.join(f'{a.upper()} {attrs[a]:+}' for a in ATTRS),'source':f'ChartsMain!{"P" if elite else "I"}{row}:{"U" if elite else "N"}{row}; prioridade do perfil'},
    ]
    return {'attributes':attrs,'saves':saves,'proficientSaves':proficient,'hp':hp,'cp':cp,'ac':ac,'dr':dr,'pb':pb,
            'initiative':initiative,'speed':speed,'tenacity':td,'eliteActions':extra,
            'sharedEliteActions':max(c['players']-2,0)//2 if cls=='Elite' and c['attitude']=='Hostil' else 0,
            'attacks':attacks,'skills':skills,'passivePerception':10+attrs['wis']+(pb if any(s['name']=='Perception' for s in skills) else 0),
            'gates':[hp*60//100,hp*30//100] if cls=='Solo' else [],'autoFailSaves':cls=='Minion','traces':traces}


def highest_rank(c):
    thresholds = [1,11,20,99,99] if c['class']=='Minion' else [1,3,7,11,15] if c['class'] in ('Elite','Solo') else [1,5,9,13,17]
    index = max(i for i,t in enumerate(thresholds) if c['level']>=t)
    # Conservative profile decision: rank never exceeds adversary rank; minions capped C.
    return min(index,RANKS.index(c['rank']),1 if c['class']=='Minion' else 4)


def pool(level, rank, cls):
    if not 1<=level<=30: raise ValueError('Nível de consulta fora da tabela de dano.')
    group = 'elite_solo' if cls in ('Elite','Solo') else 'minion_standard'
    return next(r for r in TABLES['jutsu'] if r['group']==group and r['level']==level)[rank]


def actions(c, s, rng):
    cls=c['class'];level=c['level'];role=c['role'];element=c['element']
    column='low' if cls=='Minion' else 'high' if cls in ('Elite','Solo') else 'medium'
    raw=TABLES['strikes'][level-1][column]
    strike_dice=raw.split('(')[0].strip()
    count=1 if cls=='Minion' else (1 if cls=='Standard' else 2)+(level>=6)+(level>=11)
    physical=max(s['attributes']['str'],s['attributes']['dex'])+s['pb']+int(c['iconic'])
    hit=max(physical,*(x['attack'] for x in s['attacks'].values()))
    result=[{'id':'strike','name':rng.choice(['Lâmina silenciosa','Golpe preciso','Investida shinobi','Corte do crepúsculo']),
             'type':'Strike','rank':None,'activation':'Ação','cost':0,'range':'5 pés' if role in ('Striker','Defender') else '60 pés',
             'damage':strike_dice,'damageType':'Cortante','attacks':count,'attack':hit,'dc':None,
             'description':f'Faça {count} ataque(s), cada um causando {strike_dice} de dano cortante. Sem rider. Os dados são por acerto; não multiplique novamente.',
             'source':'Pack 1, PDF 7 • Freeform Strike','sourcePage':7,'review':'profile'}]
    if c['jutsuSource'] == 'jiraya':
        result[0].update(name='Ataque básico (perfil do adversário)', sourceKind='basic', sourceId='pack')
        return result
    discipline='Genjutsu' if role=='Supporter' else 'Taijutsu' if role=='Striker' else 'Ninjutsu'
    if role=='Striker':dtype='Contundente'
    elif discipline=='Genjutsu':dtype='Psíquico'
    else:dtype={'Fogo':'Fogo','Água':'Frio','Vento':'Vento','Terra':'Terra','Raio':'Elétrico','Não elemental':'Força'}[element]
    highest=highest_rank(c);rank=RANKS[highest];cost=[5,9,14,20,25][highest] if cls!='Minion' else 0
    theme={'Fogo':'brasas','Água':'marés','Vento':'vendaval','Terra':'rocha','Raio':'tempestade','Não elemental':'chakra'}[element]
    damage=pool(level,rank,cls)
    attack_based = role in ('Striker', 'Lurker', 'Solo')
    resolution = (f'Faça um ataque de {discipline}. Acerto: {damage["dice"]} de dano {dtype.lower()}; erro: nenhum dano.'
                  if attack_based else f'Um alvo faz o save indicado. Falha: {damage["dice"]} de dano {dtype.lower()}; sucesso: metade.')
    result.append({'id':'burst','name':f'Impacto de {theme}','type':discipline,'rank':rank,'activation':'Ação','cost':cost,
                   'range':'60 pés','damage':damage['dice'],'mean':damage['exact_mean'],'damageType':dtype,'attacks':1,
                   'attack':s['attacks'][discipline]['attack'] if attack_based else None,
                   'dc':None if attack_based else s['attacks'][discipline]['dc'],'save':None if attack_based else 'Sabedoria' if discipline=='Genjutsu' else 'Destreza',
                   'description':resolution+' Sem condição adicional. Instantâneo.',
                   'source':f'Pack 1, PDF 8–9 • coluna {rank}, nível {level}; custo Bingo PDF 15','sourcePage':9,'review':'profile'})
    if cls!='Minion' and level>=2 and c['complexity']>=2:
        dmg=pool(level-1,rank,cls)
        result.append({'id':'area','name':f'Círculo de {theme}','type':discipline,'rank':rank,'activation':'Ação','cost':cost,'range':'30 pés · esfera de raio 20 pés',
                       'damage':dmg['dice'],'mean':dmg['exact_mean'],'damageType':dtype,'attacks':1,'attack':None,'dc':s['attacks'][discipline]['dc'],
                       'save':'Sabedoria' if discipline=='Genjutsu' else 'Destreza',
                       'description':f'Todas as criaturas na área, inclusive aliados, fazem o save. Falha: {dmg["dice"]}; sucesso: metade. Instantâneo, sem rider. Consulta nível {level-1}: nível real −1 por área.',
                       'source':f'Pack 1, PDF 8–9 • coluna {rank}, nível {level-1}','sourcePage':8,'review':'profile'})
    if cls!='Minion':
        result.append({'id':'guard','name':'Guarda de chakra','type':'Ninjutsu','rank':'D','activation':'Reação','cost':5,'range':'Pessoal',
                       'damage':None,'attack':None,'dc':None,'description':'Ao ser alvo de um ataque, ganhe +3 AC contra esse ataque e até o início do próximo turno próprio ou da próxima Elite Action, o que vier primeiro. Timing de reação definido pelo perfil de mesa.',
                       'source':'Pack 1, PDF 10 • defesa D; gatilho definido em Mesa 1.0','sourcePage':10,'review':'profile'})
    if role=='Supporter' and cls!='Minion':
        result.append({'id':'support','name':'Pulso de confiança','type':'Genjutsu','rank':'D','activation':'Ação bônus','cost':5,'range':'30 pés · um aliado',
                       'damage':None,'attack':None,'dc':None,'description':'Um aliado recebe +1 nos ataques enquanto você mantiver concentração, até 1 minuto. Máximo de duas técnicas concentradas. Duração e alcance definidos pelo perfil; manutenção conforme a mesa.',
                       'source':'Pack 1, PDF 11 • suporte D; duração/alcance Mesa 1.0','sourcePage':11,'review':'profile'})
    release = {'Fogo':'Fire Release','Água':'Water Release','Vento':'Wind Release','Terra':'Earth Release','Raio':'Lightning Release'}
    for action in result:
        action.update(sourceKind='freeform', sourceId='pack')
        if action['type']=='Strike':
            action['keywords']=['Weapon Attack']
            continue
        action['keywords']=[action['type']]
        if action['type']=='Ninjutsu' and action['id'] in ('burst','area') and element in release:
            action['keywords'].append(release[element])
        if action['type']=='Genjutsu': action['keywords'].append('Visual')
        # Explicit project components for the freeform templates, not named-jutsu conversions.
        action['components']={'Ninjutsu':'HS, CM','Genjutsu':'CM','Taijutsu':'M'}[action['type']]
        action['description']+=f' Keywords: {", ".join(action["keywords"])}. Componentes: {action["components"]} (modelo Mesa 1.0).'
    return result


# Traits that only work with a saving-throw jutsu cast by the adversary itself.
SAVE_JUTSU_TRAITS = {10, 28, 95, 108, 120}
# Traits that only work alongside another trait: Leverage needs an Ambush; Fortress needs an Investment.
TRAIT_REQUIRES = {52: {41, 42, 49, 55}, 147: {135, 141}}


def trait_number(t):
    return int(t['id'].rsplit('-',1)[1])


def choose_traits(c, rng):
    if c['class']=='Minion' or c['kind']=='story':return []
    ids=set(CURATED)
    # These traits need a saving-throw jutsu; a simple attack-only kit can't use them.
    if c['role'] in ('Striker','Lurker','Solo') and c['complexity']==1:
        ids.difference_update(SAVE_JUTSU_TRAITS)
    # Same ceiling as the jutsus (level, class and NPC rank). Rule revised on 18/10/2026 at the GM's request.
    ceiling=highest_rank(c)
    candidates=[t for t in PACK_TRAITS if trait_number(t) in ids and RANKS.index(t['rank'])<=ceiling and (c['class']=='Solo' or t['role']==c['role'])]
    limit=min(len(candidates),c['complexity']+(1 if c['class'] in ('Elite','Solo') else 0))
    # Fill from the ceiling rank down; within each rank the seeded rng decides the order.
    ordered=[]
    for index in range(ceiling,-1,-1):
        tier=[t for t in candidates if RANKS.index(t['rank'])==index]
        rng.shuffle(tier);ordered+=tier
    picked=[];deferred=[]
    for t in ordered:
        if len(picked)==limit:break
        needs=TRAIT_REQUIRES.get(trait_number(t))
        if needs and not needs&{trait_number(x) for x in picked}:deferred.append(t);continue
        picked.append(t)
    for t in deferred:
        if len(picked)<limit and TRAIT_REQUIRES[trait_number(t)]&{trait_number(x) for x in picked}:picked.append(t)
    result=[]
    for t in picked:
        name,desc=CURATED[trait_number(t)]
        if t['nome'].startswith('AURA'):
            desc+=f' Raio da aura: {10+5*RANKS.index(c["rank"])} pés.'
        if t['id']=='pack1-trait-091':
            desc+=f' CD {max(x["dc"] for x in stats(c)["attacks"].values())} (maior CD de jutsu, decisão Mesa 1.0).'
        result.append({'id':t['id'],'name':name,'originalName':t['nome'],'rank':t['rank'],'role':t['role'],
                       'description':desc,'originalDescription':t['descricao_original'],'source':f'Pack 1, PDF {t["pdf_page"]}',
                       'sourcePage':t['pdf_page'],'review':'curated'})
    return result


def narrative(c, rng):
    first=rng.choice(['Aya','Ren','Kaori','Akira','Haru','Rei','Shin','Natsu','Kaito','Yuna','Sora','Hotaru','Riku','Mei','Daichi','Aoi','Itsuki','Nao','Rin','Hikaru','Yori','Shiori'])
    surname=c['clan'].replace('_',' ') if c['clan'] not in ['Non_Clan','Beast','Construct','Undead','Plant','Demon','Monstrosity','Sage Creature','Mutant','Aberration'] else rng.choice(['Mizuno','Tachibana','Arata','Kisaragi','Morikawa','Kurose'])
    title=rng.choice(['A sombra entre as folhas','O silêncio antes da chuva','A promessa do crepúsculo','O último eco da montanha','A lâmina sem bandeira','O guardião da travessia','A chama que não se apaga','A voz por trás da máscara'])
    occupations=['batedor de fronteira','guarda de caravana','mensageiro entre vilas','caçador de recompensas','especialista em reconhecimento','agente de inteligência'] if c['kind']=='combat' else ['boticário de uma vila pequena','mercador de pergaminhos','arquivista do posto shinobi','guia de viajantes','ferreiro de ferramentas ninja','responsável por uma hospedaria']
    goal=rng.choice(['Encontrar um companheiro que desapareceu durante uma missão que oficialmente nunca existiu.','Impedir que um antigo tratado de paz seja destruído por interesses da própria vila.','Recuperar um pergaminho de família antes que seus segredos sejam vendidos.','Quitar uma dívida com a pessoa que salvou sua vida, mesmo que isso contrarie suas ordens.','Proteger uma comunidade que foi abandonada pelos líderes da região.','Descobrir quem está usando seu nome para assinar missões clandestinas.'])
    secret=rng.choice(['Reconhece um símbolo encontrado no local da missão, mas evita explicar por quê.','Envia parte dos ganhos para alguém do outro lado da fronteira.','Possui uma ordem de missão com duas assinaturas incompatíveis.','Já encontrou o alvo da missão e sabe que a versão oficial está incompleta.','Guarda uma carta que poderia incriminar seu antigo mentor.','Há meses está investigando a mesma pessoa que contratou o grupo.'])
    hook=rng.choice(['Surge no mesmo local que os jogadores, seguindo uma pista diferente sobre o mesmo alvo.','Oferece uma passagem segura em troca de ajuda com uma entrega aparentemente simples.','É a única testemunha de um encontro que todos os demais negam ter acontecido.','Carrega um objeto que corresponde exatamente a um desenho encontrado pelo grupo.','Intercepta os jogadores com uma mensagem urgente, mas o selo parece antigo demais.'])
    appearance=rng.choice(['Um manto gasto, costurado à mão, e uma fita vermelha presa ao antebraço.','Cabelos curtos, uma cicatriz discreta no queixo e ferramentas organizadas com precisão.','Olhos atentos, luvas remendadas e um protetor de testa usado como faixa no braço.','Veste roupas de viagem claras e carrega um pequeno sino que nunca parece fazer barulho.','Uma capa escura, botas cobertas de poeira e um caderno protegido da chuva.'])
    voice=rng.choice(['Fala baixo e faz uma pausa antes de mencionar nomes.','Usa frases curtas e observa as mãos de quem conversa.','Tem um humor seco, mesmo nas situações mais tensas.','É cordial, mas responde a perguntas pessoais com outra pergunta.','Fala com calma e toca o protetor de testa quando precisa mentir.'])
    fear=rng.choice(['Repetir a decisão que custou a vida de alguém sob sua proteção.','Ser lembrado apenas pelo nome do clã, nunca por suas escolhas.','Descobrir que a pessoa em quem mais confia esconde a verdade.','Não conseguir voltar a tempo para cumprir uma promessa.'])
    return {'name':c['name'] or f'{first} {surname}','title':title,'occupation':rng.choice(occupations),'goal':goal,'secret':secret,'hook':hook,'appearance':appearance,'voice':voice,'fear':fear,
            'bond':rng.choice(['Ainda segue os conselhos de um mestre aposentado.','Deve a própria vida a uma família de civis.','Protege um aprendiz que não sabe de seu passado.','Mantém amizade com um shinobi de uma vila rival.']),
            'quote':rng.choice(['Nem toda missão termina quando a ordem é cumprida.','Antes de sacar sua arma, me diga quem você pretende proteger.','Algumas promessas pesam mais que um pergaminho.','O caminho mais curto nem sempre nos leva para casa.'])}


def generate(payload):
    if not isinstance(payload,dict):raise ValueError('Solicitação inválida.')
    seed=text_limit(payload.get('seed'),100) or secrets.token_hex(4).upper()
    rng=random.Random(int.from_bytes(hashlib.sha256(seed.encode()).digest(),'big'))
    c=normalize(payload.get('config',{}),rng,bool(payload.get('randomize')),payload.get('locks',[]))
    # Content RNG is independent of the number of random configuration choices.
    # The exported seed + resolved configuration can always reproduce the original kit.
    rng=random.Random(int.from_bytes(hashlib.sha256((seed+'|conteudo').encode()).digest(),'big'))
    s=stats(c);story=narrative(c,rng);kit=actions(c,s,rng) if c['kind']=='combat' else [];traits=choose_traits(c,rng)
    selection = None
    if c['kind'] == 'combat' and c['jutsuSource'] == 'jiraya':
        named, selection = jutsus.select(c, s, rng, RANKS[highest_rank(c)])
        kit += named
    tactics={'Striker':'Aproxime-se de um alvo vulnerável e use seus Strikes. Reserve a reação para a Guarda de chakra.',
             'Defender':'Mantenha-se junto dos aliados, controle a passagem e preserve a reação para se defender.',
             'Lurker':'Use cobertura e mobilidade para atacar um alvo exposto. Rompa a linha de visão depois de agir.',
             'Controller':'Use a técnica em área quando conseguir atingir inimigos sem expor aliados. Explore auras e mantenha distância.',
             'Supporter':'Fortaleça um aliado antes de pressionar o inimigo. Proteja sua concentração e deixe uma rota de retirada.',
             'Solo':'Alterne pressão em área e alvo único. Distribua Elite Actions entre turnos dos jogadores, acompanhando Tenacity e os gates.'}[c['role']]
    if c['jutsuSource'] == 'jiraya':
        tactics = {'Striker': 'Pressione um alvo vulnerável com ataques básicos e escolha um jutsu compatível com sua posição.',
                   'Defender': 'Proteja a passagem e os aliados. Confira quais técnicas da ficha podem ser usadas como reação.',
                   'Lurker': 'Use cobertura e mobilidade para alcançar um alvo exposto; confira alcance e componentes antes de agir.',
                   'Controller': 'Leia os alvos e os saves de cada técnica. Preserve distância e evite expor aliados a efeitos em área.',
                   'Supporter': 'Priorize a segurança dos aliados e confira quais efeitos do kit os beneficiam. Acompanhe a concentração.',
                   'Solo': 'Distribua as Elite Actions entre os turnos do grupo. Escolha os jutsus pelo alcance, custo e gatilhos descritos.'}[c['role']]
    notes = ['Base numérica: perfil de mesa Mesa 1.0; traços e ataque básico do perfil de adversários.']
    notes += ['Jutsus identificados em Jutsus-Jiraya.pdf, com texto original. Efeitos e pré-requisitos exigem leitura; a seleção não altera a dificuldade matemática do encontro.'] if c['jutsuSource'] == 'jiraya' else ['Técnicas freeform: nomes e modelos criados pelo projeto; não são jutsus identificados no Jiraya.']
    return {'schemaVersion':1,'profile':PROFILE,'seed':seed,'config':c,**story,'stats':s,'actions':kit,'traits':traits,'jutsuSelection':selection,
            'notes':'','favorite':False,'tactics':tactics,'retreat':'Tenta negociar ou recuar se o objetivo se tornar impossível; não luta até a morte sem motivo narrativo.',
            'combat':{'hp':s['hp'],'cp':s['cp'],'tenacity':s['tenacity'],'tempHp':0,'round':1,'phase':1,'conditions':[],'log':[]},
            'reviewNotes':notes+(['Atributos definidos manualmente.'] if 'attributes' in c else [])}


def recalculate(npc):
    if not isinstance(npc,dict):raise ValueError('Ficha inválida.')
    generated=generate({'seed':npc.get('seed'),'config':jutsus.existing_config(npc)})
    book_tactics = generated['tactics']
    for key in ['name','title','occupation','goal','secret','hook','appearance','voice','fear','bond','quote','notes','tactics','retreat','tags','campaign','identitySeed','favorite','id','createdAt']:
        if key in npc:generated[key]=npc[key]
    if generated['config']['jutsuSource'] == 'jiraya' and npc.get('tactics') in (
        'Aproxime-se de um alvo vulnerável e use seus Strikes. Reserve a reação para a Guarda de chakra.',
        'Use a técnica em área quando conseguir atingir inimigos sem expor aliados. Explore auras e mantenha distância.',
        'Fortaleça um aliado antes de pressionar o inimigo. Proteja sua concentração e deixe uma rota de retirada.',
        'Alterne pressão em área e alvo único. Distribua Elite Actions entre turnos dos jogadores, acompanhando Tenacity e os gates.'):
        generated['tactics'] = book_tactics
    for key in ('actions','traits'):
        manual=[jutsus.canonicalize(a, generated['config'], generated['stats']) for a in npc.get(key,[]) if a.get('review')=='manual']
        replaced={a.get('id') for a in manual if a.get('id')}
        generated[key]=[a for a in generated[key] if a.get('id') not in replaced]+manual
    return generated


def add_jutsu(payload):
    npc = payload.get('npc')
    if not isinstance(npc, dict): raise ValueError('Ficha inválida.')
    j = jutsus.BY_ID.get(payload.get('id'))
    if not j: raise ValueError('Jutsu não encontrado no Jiraya.')
    c = normalize(jutsus.existing_config(npc), random.Random(0)); s = stats(c)
    return {'action': jutsus.to_action(j, c, s, manual=True),
            'warnings': jutsus.reasons(j, c, s, RANKS[highest_rank(c)])}


def catalogue(kind, query='', rank='', group='', page=1):
    collection=JUTSUS if kind=='jutsu' else PACK_TRAITS if kind=='trait' else LEGACY_TRAITS
    q=fold(query)
    entries=[]
    for x in collection:
        r=x.get('rank_normalizado') or x.get('rank') or ''
        g=' '.join(str(x.get(k) or '') for k in ['role','classificacao_original','tipo','grupo','keywords'])
        hay=' '.join(str(x.get(k) or '') for k in ['nome','nome_pt','keywords','classificacao_original','role','grupo','tipo'])
        if (not q or q in fold(hay)) and (not rank or rank==r) and (not group or fold(group) in fold(g)):
            entries.append(x)
    page=max(1,int(page));start=(page-1)*24
    return {'items':entries[start:start+24],'total':len(entries),'page':page,'pages':max(1,math.ceil(len(entries)/24))}


def roll(expression):
    exp=str(expression).strip().lower().replace(' ','')
    if len(exp)>60 or not re.fullmatch(r'[+-]?(?:\d+d\d+|\d+)(?:[+-](?:\d+d\d+|\d+))*',exp):
        raise ValueError('Use dados simples, como 1d20+6 ou 4d8+6.')
    details=[];total=0;count=0
    for sign,number,sides,flat in re.findall(r'([+-]?)(?:(\d+)d(\d+)|(\d+))',exp):
        polarity=-1 if sign=='-' else 1
        if sides:
            n=int(number);s=int(sides);count+=n
            if not 1<=n<=100 or not 2<=s<=1000 or count>100:raise ValueError('Limite: 100 dados, com 2 a 1.000 faces.')
            values=[secrets.randbelow(s)+1 for _ in range(n)]
            total+=polarity*sum(values);details.append(f'{sign}{n}d{s}: '+', '.join(map(str,values)))
        else:
            if int(flat)>10000:raise ValueError('Modificador muito grande.')
            total+=polarity*int(flat)
    return {'expression':exp,'total':total,'details':details}
