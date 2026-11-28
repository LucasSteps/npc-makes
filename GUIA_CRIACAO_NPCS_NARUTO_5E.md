# Criação de NPCs em Naruto 5e — guia do acervo e base para um gerador

> Atualização de 09/09/2026: o material adicional **Jutsus-Jiraya.pdf** foi catalogado e integrado ao criador. São 1.413 técnicas nas 341 páginas. Consulte [Jutsus do Jiraya](criador/JUTSUS_JIRAYA.md) para cobertura, critérios e diferenças em relação ao catálogo histórico da planilha e ao modo freeform.

**Acervo estudado:** três PDFs, 180 páginas, e uma planilha com 15 abas. **Data da pesquisa:** 8 de setembro de 2026. **Escopo:** explicar a criação e utilização de NPCs, preservar as opções fornecidas e especificar o que precisará ser resolvido antes de automatizá-las.

O material permite construir NPCs narrativos, adversários de diferentes escalas e chefes com mecânicas próprias. Contudo, **os quatro arquivos não formam uma única versão coerente de regras**. Há tabelas declaradamente incorretas, trechos incompletos, mudanças entre versões e fórmulas da planilha que divergem dos livros. Por isso, este guia identifica a origem de cada conjunto de regras e distingue regra publicada, exemplo, orientação do mestre e proposta de implementação.

Este documento e seus anexos são a memória persistente da pesquisa. A cobertura documental é integral no sentido de que todas as páginas, células preenchidas, notas e catálogos foram extraídos; isso **não equivale a certificar individualmente a execução de todos os 1.820 jutsus nem a garantir ausência de erros nas fontes**. Os pontos não determinados pelo acervo estão identificados, em vez de serem completados com regras inventadas.

## Como consultar

1. Leia as seções 1–4 para escolher o perfil e definir o NPC.
2. Use as seções 5–9 para estatísticas, ações, jutsus e chefes.
3. Use a seção 10 para o encontro e a seção 11 para conteúdo contextual.
4. Consulte [opções de campanha e regras complementares](documentacao/OPCOES_DE_CAMPANHA.md), [divergências e lacunas](documentacao/DIVERGENCIAS_E_LACUNAS.md) e [especificação do futuro gerador](documentacao/ESPECIFICACAO_GERADOR.md) antes de transformar uma regra em código.

Os nomes mecânicos em inglês foram mantidos para permitir a busca nos arquivos. `PDF p. N` sempre significa a N-ésima página do arquivo, contando a capa. No Kage Guide, a página impressa normalmente é `N−1`; no Pack 1, é `N+5`. Não confundir as duas numerações.

| Anexo | Conteúdo preservado |
|---|---|
| [Cobertura das fontes](documentacao/anexos/cobertura.md) | Todas as 180 páginas e seus pontos de consulta |
| [Jutsus](documentacao/anexos/jutsus.md) / [JSON](documentacao/anexos/jutsus.json) | 1.820 registros, incluindo custo, componentes, keywords, duração, texto e upcast |
| [Traits da planilha](documentacao/anexos/traits_planilha.md) / [JSON](documentacao/anexos/traits_planilha.json) | 899 registros de conteúdo; 15 cabeçalhos/opções vazias separados |
| [Role Traits do Pack 1](documentacao/anexos/traits_pack1.md) / [JSON](documentacao/anexos/traits_pack1.json) | 150 traits, 30 por role, com rank e página |
| [Tabelas de dano do Pack 1](documentacao/anexos/dano_pack1.md) / [JSON](documentacao/anexos/dano_pack1.json) | 30 linhas de Strikes e duas tabelas de 30 níveis de jutsus |
| [Tabelas e opções do XLSX](documentacao/anexos/tabelas_planilha.md) | Estatísticas, ranks, roles, clãs, armas, conteúdo customizado e configurações |
| [Menus de escolhas](documentacao/anexos/opcoes_planilha.md) / [JSON](documentacao/anexos/opcoes_planilha.json) | Listas completas observadas de clãs/tipos, afiliações, roles, armas, armaduras, tamanhos, perícias e Class Mods |
| [Notas da planilha](documentacao/anexos/notas_planilha.md) | As 144 notas, incluindo 31 entradas de condições e 20 entradas de perícias |
| [Índice das fichas](documentacao/anexos/fichas_bingo.md) | 57 fichas nas páginas 18–64, além de modelos didáticos em outras páginas |
| [Fonte Kage](documentacao/anexos/fonte_kage.md), [fonte Bingo](documentacao/anexos/fonte_bingo.md), [fonte Pack 1](documentacao/anexos/fonte_pack1.md) | Texto por página e OCR separado; consultar o PDF se a leitura estiver danificada |

## 1. O que cada arquivo faz

| Fonte local | Identificação constatada | Função prática | Limitação principal |
|---|---|---|---|
| **Official Naruto 5e Kage Guide - Copia.pdf** | Versão 3.12, atualização de 4 de julho de 2025; identificação no quadro da PDF p. 2 | Manual do mestre: campanha, missões, encontros, NPCs sociais, organizações, regras opcionais e variantes de clã | Não substitui o manual básico, os compêndios de classes/clãs/jutsus nem um construtor completo de adversários |
| **Naruto 5e - Bingo Book - Copia.pdf** | Versão 3.11, N5E 2025, 30/06/2025 | Procedimento de criação de adversários, classes, roles, Tenacity, fases, freeform legado, fichas e General Traits | A própria introdução avisa que está em alpha e que a matemática não está totalmente consistente |
| **Bingo Book Pack 1 - Adversaries - Class, Freeform, Roles, Role Traits.pdf** | Trecho de 29 páginas, impressas 6–34; sem declaração inequívoca de versão. Metadados apontam julho de 2026, o que não prova publicação | Revisa classes e economia de ações; desenvolve Strikes, jutsus freeform, habilidades, transformações, Domains e 150 Role Traits | Faz referência a bases/tabelas que não estão neste trecho; não fornece sozinho todas as estatísticas necessárias |
| **N5E 2025 Adversary Builder (Make a copy) - Copia.xlsx** | Interface 1.0.7; toggle matemático `V3.11 Bingo Book`, toggle de sistema `N5e V3.10 (Supported)`; `ChartsMain!AB1` menciona fevereiro de 2026 | Ferramenta de montagem, catálogos, ajustes, rastreamento de combate, busca e sorteio de jutsus | Exportação do Google Sheets com valores armazenados, funções substituídas por `DUMMYFUNCTION`, referências externas e partes WIP |

Fontes: [Kage, PDF p. 2](documentacao/anexos/fonte_kage.md#pdf-2), [Bingo, PDF pp. 2–4](documentacao/anexos/fonte_bingo.md#pdf-2), [Pack 1, PDF p. 1](documentacao/anexos/fonte_pack1.md#pdf-1), [dados completos do XLSX](pesquisa/fontes/xlsx_meta.json) e [configurações/células](documentacao/anexos/tabelas_planilha.md).

### 1.1. Perfis que devem permanecer distintos

Os identificadores abaixo são **propostas deste projeto**, não nomes oficiais dos autores:

| Perfil | O que significa | Situação |
|---|---|---|
| `bingo_3_11_literal` | Seguir a prosa do Bingo 3.11, mantendo lacunas e avisos | Útil para estudar o legado; certas escolhas exigem arbitragem |
| `builder_1_0_7_snapshot` | Reproduzir dados e cálculos observados no XLSX local | Perfil de compatibilidade; não certificado como correto pelas regras |
| `pack1_local` | Usar as revisões explicitamente descritas no Pack 1 | Incompleto para gerar uma ficha inteira sem uma base estatística externa ou escolhida |
| `hibrido_do_projeto` | Escolher explicitamente a fonte de cada subsistema | Caminho viável futuro; precisa de decisões registradas e testes |

O Kage Guide entra como contexto e módulos ativáveis. Uma regra específica pode modificar uma base, mas a existência de um arquivo com metadados posteriores não autoriza somar todos os benefícios antigos e novos. Por exemplo: o bônus de Solo do Pack substitui, dentro daquele perfil, o bônus de classe antigo; não se soma a ele.

### 1.2. Dependências não fornecidas integralmente

O acervo aponta para Shinobi Handbook, compêndios de classes, clãs e jutsus, materiais de Class Mods, Jutsu Creation System e o sistema de Archetypes que substituiu o multiclass legado. As notas do XLSX reproduzem partes de condições e perícias, e seu catálogo contém muitos jutsus, mas não garantem a mesma versão nem cobrem todos os pré-requisitos desses livros.

Para um NPC simplificado, é possível trabalhar com um subconjunto explícito das regras locais. Para reproduzir uma ficha de personagem jogador, um Class Mod completo, equipamentos especiais ou todas as interações do sistema, faltam fontes. Não preencher essa falta com D&D 5e genérico: Naruto 5e altera condições, proficiência, recursos e outros subsistemas. [Bingo, PDF p. 2](documentacao/anexos/fonte_bingo.md#pdf-2); [Kage, PDF pp. 43–46](documentacao/anexos/fonte_kage.md#pdf-43), [65–67](documentacao/anexos/fonte_kage.md#pdf-65).

## 2. Vocabulário: escolhas que não são intercambiáveis

| Campo | Significado | Exemplo |
|---|---|---|
| NPC | Qualquer personagem controlado pelo mestre | Civil, aliado, rival, chefe, criatura |
| Atitude/alinhamento no encontro | Relação atual com os jogadores | Aliado, neutro, hostil; pode mudar |
| Modelo de ficha | Quanto das regras de personagem será usado | NPC narrativo, adversário simplificado, ficha de PC |
| Nível (`L`) | Escala mecânica do indivíduo | Nível 8; não é CR de D&D |
| Rank do adversário | Categoria E/D/C/B/A/S que entra em tabelas e elegibilidade | Adversário C-Rank |
| Classe do adversário | Escala de presença no combate | Minion, Standard, Elite, Solo |
| Role | Função tática | Defender, Controller etc. |
| Classe de personagem | Classe do sistema de PCs | Ninjutsu Specialist, Hunter-Nin etc. |
| Class Mod | Subsistema especial de poder | Sage Mode, Sealed Beast, Curse Mark etc. |
| Título shinobi | Posição narrativa/institucional | Genin, Chunin, Jonin, Kage |
| Clã/espécie | Herança, tipo de criatura e acesso temático | Uchiha, Non-Clan, Beast, Construct |
| Afiliação | Vila, facção ou grupo associado a traits | Leaf Shinobi, Akatsuki etc. |
| Rank de jutsu/trait | Categoria do recurso escolhido | Jutsu B-Rank; trait C-Rank |
| Rank de missão | Categoria da tarefa e de recompensas | Missão D-Rank |
| Iconic/Epic | Ajustes adicionais de importância/poder | Elite Iconic; não uma quinta classe |

Um aliado pode usar a matemática de um adversário sem ser inimigo. Um Jonin não precisa ter exatamente o mesmo nível de todo outro Jonin. Um Solo do Pack não recebe role. Um Class Mod não é a mesma coisa que uma transformação de chefe. [Bingo, PDF pp. 5–7](documentacao/anexos/fonte_bingo.md#pdf-5); [Pack 1, PDF pp. 3–6](documentacao/anexos/fonte_pack1.md#pdf-3), [19–20](documentacao/anexos/fonte_pack1.md#pdf-19).

**Abreviações:** HP = pontos de vida; CP = chakra; THP = vida temporária; PB/Prof = bônus de proficiência; AC = classe de armadura; DR = redução de dano; DC = dificuldade; TD = Tenacity Dice no legado; PAL = nível médio dos jogadores; TEL/REL = medidas de dificuldade do encontro; DT = downtime; BA = Bonus Action. Distâncias das fontes estão em pés (`ft`); preserve a unidade original nos dados.

## 3. O que é necessário para criar um NPC

### 3.1. Começar pela função na história

Defina nome ou identificação, aparência reconhecível, modo de falar/agir, ocupação, ligação com a cena, objetivo, motivação, medo, informação que possui, recursos e relação com os jogadores. NPCs importantes precisam de algo que querem conseguir e algo que não aceitam perder; isso orienta decisões durante a sessão.

O Kage recomenda adaptar a experiência ao interesse dos jogadores: interpretação, exploração, combate, otimização, investigação e outros estilos. Defina a época, o tom e o grau de fidelidade ao universo. Um mestre, Jonin supervisor ou aliado forte precisa de motivo para deixar os PCs tomarem decisões e resolverem problemas. Traições precisam de indícios; personalidade não deve ser apenas uma justificativa para agir contra a lógica da cena. [Kage, PDF pp. 6–15](documentacao/anexos/fonte_kage.md#pdf-6), [25–28](documentacao/anexos/fonte_kage.md#pdf-25), [42](documentacao/anexos/fonte_kage.md#pdf-42).

### 3.2. Escolher o nível de detalhamento

| Necessidade | Informação suficiente |
|---|---|
| Civil ou contato de uma cena | Identidade, atitude, objetivo, informação, poucas perícias/DCs relevantes; vida apenas se houver risco |
| Rival social recorrente | O anterior, mais vínculos, recursos, perícias, resistências à coerção e consequências das negociações |
| Aliado que participa de combate | Ficha simplificada consistente, ações de apoio, sobrevivência e modo de controle |
| Inimigo de combate | Estatísticas completas de adversário, kit de ações, recursos, traits, tática e condição de derrota/fuga |
| Chefe | O anterior, mais participantes esperados, orçamento de ações, Tenacity, fases, sinais e formas de contrariar suas mecânicas |
| NPC montado como PC | Todos os pré-requisitos de classe, clã, nível, equipamentos e jutsus das fontes correspondentes |

O Bingo sugere civis geralmente de nível 4 ou menos, atributo médio 8 e poucos atributos acima de 12. É orientação narrativa, não uma proibição de civis excepcionais. Aliados podem usar regras de PC com HP/CP médios e concessões descritas pelo mestre, ou o sistema simplificado de adversários. A exceção de aliados Iconic retira ações/turnos extras dos sistemas de adversário; a ficha deve explicitar seu funcionamento. [Bingo, PDF pp. 5–6](documentacao/anexos/fonte_bingo.md#pdf-5).

### 3.3. Faixas narrativas do Bingo

Genin 1–5; Chunin 6–10; Jonin 11–14; excepcionais 14–19; Kage 16–20; lendas 20–24; Bijuu 15–22; Six Paths 24–28; Otsutsuki e Dez-Caudas 30. As faixas se sobrepõem intencionalmente e não substituem orçamento de encontro. As fichas publicadas também apresentam variações. [Bingo, PDF p. 5](documentacao/anexos/fonte_bingo.md#pdf-5).

### 3.4. Sequência de criação de adversário

1. Fixar perfil de regras e módulos opcionais.
2. Definir conceito, época, atitude e papel no encontro.
3. Definir rank, classe de adversário e nível; PAL ±2 é uma orientação inicial do Bingo, não um limite absoluto.
4. Escolher clã/tipo, afiliação e role quando aplicável.
5. Distribuir atributos, proficiências, perícias, Mastery e sentidos a partir da base escolhida.
6. Calcular HP, CP, AC, DR, PB, saves, iniciativa, velocidade, ataques e DCs.
7. Selecionar traits e passivas elegíveis; registrar cada bônus uma só vez.
8. Montar ataques, jutsus e habilidades com custos, alcance, alvos, efeitos, duração e recuperação.
9. Aplicar Iconic/Epic, Class Mod ou mecânicas de chefe conforme o perfil e suas exclusões.
10. Escrever tática de abertura, uso de reação, prioridades, cooperação e fuga/rendição.
11. Verificar dificuldade contra o grupo real e revisar a ficha completa, inclusive interações e disponibilidade de recursos.

Essa ordem organiza o procedimento do Bingo e acrescenta rastreabilidade como requisito do projeto. A fonte fecha a criação com ajustes e jogo em mesa; a ficha não termina no cálculo do HP. [Bingo, PDF pp. 6–17](documentacao/anexos/fonte_bingo.md#pdf-6).

## 4. Clãs, afiliações, roles, traits e passivas

### 4.1. Clã e afiliação

Clã pode alterar reservas, ataques/DCs, passivas e acesso a Hijutsu; afiliação pode oferecer traits e passivas temáticas. Ser afiliado narrativamente não concede automaticamente todos os traits de uma vila. O orçamento, o rank e a origem continuam necessários. Tipos como Beast, Construct, Undead ou Monstrosity aparecem junto dos clãs na ferramenta, mas o futuro modelo deve distinguir espécie de herança.

O catálogo local contém clãs do núcleo, clãs adicionais, tipos de criaturas e registros comunitários/customizados. A lista efetivamente existente está em `ChartsMain`, nas validações de `Adversary` e no catálogo de traits. Não equiparar “aparece no catálogo de jutsus” a “há template completo para esse clã”: Kashu, por exemplo, aparece nas fichas e no catálogo, mas não no menu de clãs examinado. [Bingo, PDF pp. 6–7](documentacao/anexos/fonte_bingo.md#pdf-6), [16](documentacao/anexos/fonte_bingo.md#pdf-16), [47–49](documentacao/anexos/fonte_bingo.md#pdf-47); [tabelas do XLSX](documentacao/anexos/tabelas_planilha.md).

Modificadores de reserva explicitados no Bingo, PDF p. 16: Senju HP +0,5; Uzumaki CP +0,5; Construct HP/CP +0,5; Demon HP/CP +1 e ataques/DCs +1; Sage Creature HP/CP +1 e bônus ofensivos específicos; Plant CP +1; Monstrosity HP +1,5 e Taijutsu ataque/DC +1; Mutant HP/CP +0,5 e Genjutsu/Taijutsu ataque/DC +1; Undead HP/CP +0,5. **Há divergências com `ChartsMain!BC:BK`**, especialmente Sage, Monstrosity e Mutant. Não importar uma coluna de um perfil para outro sem declarar a decisão.

### 4.2. Roles: legado versus Pack 1

O legado utiliza sete famílias: Caster, Controller, Defender, Generalist, Lurker, Striker e Supporter. Caster e Striker têm subdivisões de Ninjutsu/Genjutsu/Taijutsu na planilha. O Pack 1 apresenta cinco: Striker, Defender, Lurker, Controller e Supporter. Não há substituição automática declarada para Caster e Generalist. **Solo no Pack não escolhe role e pode selecionar Role Traits de todos eles.** [Bingo, PDF p. 7](documentacao/anexos/fonte_bingo.md#pdf-7); [Pack 1, PDF pp. 19–20](documentacao/anexos/fonte_pack1.md#pdf-19).

| Role do Pack | Função na prática | Família de efeitos a considerar |
|---|---|---|
| Striker | Pressão ofensiva | Ataques adicionais, perseguição, acúmulo ofensivo, punição por proximidade |
| Defender | Proteger e controlar acesso | Interceptar, redirecionar dano, marcas de proteção, redução e retaliação |
| Lurker | Explorar posicionamento e vulnerabilidade | Ambush, furtividade, mobilidade, alvos isolados |
| Controller | Limitar escolhas adversárias | Condições, penalidades, marcas, áreas e interferência |
| Supporter | Sustentar e melhorar aliados | Cura, buffs, transferência de efeitos, auras e coordenação |

Os 150 traits do Pack estão integralmente preservados no [catálogo específico](documentacao/anexos/traits_pack1.md): 50 D, 40 C, 30 B, 20 A, 10 S. A planilha tem outro catálogo: 123 General, 149 Role, 348 Clan, 65 Class Mod, 105 Affiliation, 108 Passives e 1 Fight. Esses números representam **registros**, não efeitos únicos nem permissões universais.

### 4.3. Regras de seleção e composição

No Bingo, escolher traits de rank compatível é uma orientação de construção e equilíbrio; a quantidade depende da classe e nível. O Kage recomenda não empilhar mais de dois traits que aumentem o mesmo atributo/estatística. Concessões do mestre precisam aparecer como concessões, com sua razão, e não como regras gerais. [Bingo, PDF p. 8](documentacao/anexos/fonte_bingo.md#pdf-8); [Kage, PDF p. 26](documentacao/anexos/fonte_kage.md#pdf-26).

No Pack, Role Traits normalmente exigem o mesmo role; Solo é a exceção explícita. Há condições internas além do rank: outro trait prévio, concentração, reação disponível, posição, arma, tipo de jutsu, Tenacity, alvo marcado ou condição já aplicada. Um nome semelhante não garante o mesmo efeito entre livros: `Revenge`, `Ricochet`, `Hold Still` e diversos outros mudaram.

**Clarificações do Pack:** auras partem do adversário e têm raio D 10/C 15/B 20/A 25/S 30 pés; Ambush exige acerto com vantagem ou aliado a 5 pés do alvo sem desvantagem, com apenas um Ambush por ataque; Barriers contam como Ninjutsu/Fuinjutsu do rank do trait; Intercept alcança aliados a 10 pés quando recebem dano; marcas podem ser limpas por remoção de ranks de condições; Strike significa Freeform Strike ou ataque de arma; a DC de um trait deve ser escolhida entre as DCs de jutsu da ficha. [Pack 1, PDF p. 20](documentacao/anexos/fonte_pack1.md#pdf-20).

### 4.4. Passivas legadas

O Bingo apresenta passivas opcionais de role para Elite/Solo nos níveis 5 e 11, e habilidade de role no nível 8; Elite/Solo também têm acesso à passiva de clã sem consumir slot de trait. A planilha não aplica todos esses filtros de classe de forma consistente. Não transformar as passivas de exemplos Standard em permissão universal. [Bingo, PDF p. 16](documentacao/anexos/fonte_bingo.md#pdf-16); `Adversary!AK17`, `AK19`, `AK23`; `TraitsMain!868:900`.

| Role legado | Passiva 1 / passiva 2 | Habilidade característica |
|---|---|---|
| Caster | Impedimentos de moldar chakra terminam ao fim do turno; depois remodela áreas ou, em Genjutsu, amplia determinados alvos | Overcharge, 2 TD: próxima técnica da disciplina não pode ser interrompida, ganha dados e pode causar Staggered |
| Controller | Restringe bônus de dados não-d20 oriundos de jutsus nos saves contra condições; depois penalidades também podem infligir Concussed | 3 TD e Action: surto a 30 pés, save Con/Wis, impede jutsus de Action/BA até o próximo turno; recarga 5 TD |
| Defender | THP igual ao nível no início do turno; depois aliados a 10 pés recebem DR 10, excluindo o próprio defensor | 2 TD e reação: Overguard, escolhendo a proteção prevista no texto |
| Generalist | Não faz checks/saves com desvantagem; depois escolhe d4 em ataques, d6 em dano ou d8 em perícias a cada turno | 2 TD: próxima técnica herda tipo de dano e condições de outra técnica conhecida, com save adicional quando necessário |
| Lurker | Não é visto por Chakra Sight; depois também não é detectado por Tremor/Thermal | 4 TD e Action: teleporte de 90 pés para cobertura total ou obscurecimento pesado |
| Striker | Nin/Tai ignoram DR 10 uma vez por turno; Gen aciona dano condicional; depois ignora THP uma vez por turno | 4 TD: Overpower, dados adicionais, penalidade d4 nos saves e melhoria de dado em crítico |
| Supporter | Vantagem para concentrar buffs de aliados; depois cura/limpeza exige interrupção de rank superior e tem limite de rank próprio | 5 TD e Full-Turn: remove 3 ranks de todas as condições dos aliados a 30 pés, incluindo si; Full-Turn para recarregar |

A tabela resume função, não substitui as durações e exceções do [catálogo de passivas](documentacao/anexos/traits_planilha.md). As versões de ficha podem modificar nomes e benefícios.

## 5. Classes, reservas, atributos e cálculos

### 5.1. Classe do adversário no Bingo 3.11

Os modificadores HP/CP abaixo entram **somados** no termo de reserva; `+1` não significa multiplicar toda a ficha por 1.

| Classe | HP/CP | Iniciativa da classe | DC da classe na prosa | XP indicado | Economia própria |
|---|---|---:|---:|---:|---|
| Minion | HP `10+L`; sem pool de CP | −2 | — | 1 | Uma técnica D/C por turno; sem reações no template legado |
| Standard | Modificador 0 | 0 | 0 | 10 | Turno normal |
| Elite | Modificador +1 | +2 | +1 | 25 | 1 Elite Action por rodada; TD até metade do nível |
| Solo | +0,75 por jogador e NPC aliado contado no início | +4 | +2 | 100 | Elite Actions = participantes−1; TD até o nível |

Grupos de quatro Minions são apresentados como equivalentes a um Standard, enquanto outro trecho diz quatro a seis. Isso não é a mesma ponderação de encontro do Kage. [Bingo, PDF pp. 9–12](documentacao/anexos/fonte_bingo.md#pdf-9).

**Quantidade de traits da prosa, sem misturar com slots do Pack:**

| Classe | Faixas e quantidade total |
|---|---|
| Minion | 1 nos níveis 1–10; 2 a partir de 11 |
| Standard | 1 em 1–10; 2 em 11–15; 3 em 16–25; 4 em 26+ |
| Elite | 4 em 1–8; 6 em 9–17; 8 em 18–25; 10 em 26+ |
| Solo | 6 em 1–8; 8 em 9–17; 10 em 18–25; 12 em 26+ |

Elite e Solo acima incluem seus números iniciais e os adicionais por faixa. A planilha diverge em Minion e Standard. [Bingo, PDF p. 8](documentacao/anexos/fonte_bingo.md#pdf-8).

### 5.2. Classe do adversário no Pack 1

| Classe | Mudança nas reservas | AC / saves / DC | Iniciativa | Uso recomendado |
|---|---|---|---:|---|
| Minion | HP `10+L`; sem pool de CP | Falha automaticamente nos saves do template | −2 | Cinco para equivaler a um Standard; ver regras próprias de grupos |
| Standard | Base não reproduzida integralmente no trecho | Sem bônus adicional indicado aqui | Base | Oponente comum; dano Low/Medium/High conforme kit |
| Elite | Modificador HP/CP +1,25 | +1 / +1 / +1 | +2 | Cerca de dois jogadores por 4–5 rodadas; desaconselhado contra PCs abaixo de nível 3 |
| Solo | Modificador HP/CP `1,5 + 0,5 × número de jogadores` | +2 / +2 / +2 | +3 | Grupo por cerca de 8–10 rodadas; desaconselhado contra PCs abaixo de nível 5 |

Essas durações são metas de desenho, não resultados garantidos. O texto da reserva de Solo fala em jogadores; a regra de ações também menciona aliados. Mantenha essas contagens separadas até decidir a interpretação. [Pack 1, PDF pp. 1–4](documentacao/anexos/fonte_pack1.md#pdf-1).

**Freeform Slots impressos no Pack:**

| Classe | Marcos de nível e slots |
|---|---|
| Minion | 1+: 1; 5+: 2; 6+: 3 |
| Standard | 1+: 2; 5+: 3; 10+: 4; 15+: 5 |
| Elite | 3+: 3; 7+: 4; 11+: 5; 15+: 6 |
| Solo | 5+: 3; 7+: 4; 11+: 5; 15+: 6; 19+: 7 |

Não corrigir o salto 5/6 do Minion para 5/10 por suposição. Não converter automaticamente esses slots em quantidade de traits: a relação com traits, Elite Abilities e o limite combinado de jutsus não está completamente fechada no trecho. [Pack 1, PDF pp. 1–3](documentacao/anexos/fonte_pack1.md#pdf-1), [4](documentacao/anexos/fonte_pack1.md#pdf-4), [11](documentacao/anexos/fonte_pack1.md#pdf-11).

### 5.3. HP e CP: fórmula legada e escopo dos bônus

Estrutura transcrita do Bingo:

```text
HP = 10 + (ConMod × L)
     + (RankDie × L) × (1 + RoleHP + ClassHP + ClanHP + TraitHP + IconicHP + EpicHP)

CP = 10 + (ConMod × L)
     + (RankDie × L) × (1 + RoleCP + ClassCP + ClanCP + TraitCP + IconicCP + EpicCP)

Exceção Minion: HP = 10 + L; não tem pool de CP.
```

Na prosa, `RankDie` depende do rank; a planilha utiliza o valor médio arredondado de sua tabela. **O termo `10 + ConMod×L` fica fora da multiplicação de modificadores.** A fórmula não equivale a multiplicar o HP inteiro pela soma dos bônus. `ConMod` é usado também em CP. O local onde um trait altera a conta precisa ser verificado individualmente. [Bingo, PDF pp. 8–9](documentacao/anexos/fonte_bingo.md#pdf-8); `Adversary!U8`, `AA8`.

| Rank | Dado de HP/CP | Valor “Avg” do XLSX | Bônus defensivo | Bônus de acerto da tabela | Bônus de DC da tabela | Bônus de dano |
|---|---|---:|---:|---:|---:|---:|
| E | d4 | 3 | 0 | −2 | −3 | 0 |
| D | d6 | 4 | 0 | −1 | −2 | 0 |
| C | d8 | 5 | 0 | 0 | −1 | 0 |
| B | d10 | 6 | 1 | 0 | 0 | 5 |
| A | d12 | 7 | 2 | 1 | 1 | 10 |
| S | d20 | 11 | 3 | 2 | 2 | 15 |

Fonte: `ChartsMain!AQ3:BB8`. Os valores “Avg” são escolhas da tabela, não médias exatas de dados: d8 tem média matemática 4,5, enquanto a tabela usa 5. A presença de um bônus na tabela não prova que todas as fórmulas da ficha o aplicam.

### 5.4. Valores de role observados na planilha

**Não usar a tabela do Bingo p. 7 como autoridade numérica:** ela contém o aviso “INCORRECT VALUES”. A tabela abaixo é especificamente o retrato de `ChartsMain!AB3:AH13`, com cabeçalho “February 2026”.

| Role | AC | Saves | Termo HP | Termo CP | Fator de dano | Velocidade |
|---|---:|---:|---:|---:|---:|---:|
| Caster Nin/Gen | −1 | +1 | 0,5 | 1,5 | 1,2 | 0 |
| Caster Tai | −1 | +1 | 1,25 | 0,75 | 1,2 | 0 |
| Controller | 0 | +2 | 0,8 | 1,2 | 0,8 | 0 |
| Defender | −1 | +1 | 1,4 | 0,8 | 0,7 | +10 |
| Lurker | −2 | +1 | 0,7 | 1,2 | 1,3 | 0 nesta tabela |
| Generalist | +1 | +1 | 1 | 1 | 1 | 0 |
| Striker Nin/Gen/Tai | +2 | 0 | 1,3 | 0,6 | 1,1 | +15 |
| Supporter | +1 | 0 | 0,8 | 0,8 | 0,5 | +5 |

Os termos de HP/CP entram somados dentro de `1 + ...` nas fórmulas locais. Existem ainda bônus em outras colunas, como velocidade de Lurker, iniciativa/perícias de Generalist e DR de Defender. A tabela sozinha não representa a ficha calculada inteira. Aplicar o bônus “de role” novamente após ler um total já calculado gera duplicação.

### 5.5. Atributos, proficiência e perícias

A planilha contém linhas de modificadores em `ChartsMain!I:N` para Minion/Standard e `P:U` para Elite/Solo, incluindo níveis negativos de uso interno e níveis 1–30. O usuário distribui a linha pelos seis atributos; `Adversary!C8` compara a distribuição. A existência de números negativos/nível zero no catálogo não cria uma regra de NPCs de nível negativo no Pack.

Para níveis 1–30, o PB armazenado segue `3 + floor((L−1)/3)`, antes de bônus. A fórmula é inferência verificada da tabela local, **não o PB de D&D 5e**. Não gerar atributos finais apenas pela soma da linha: o conjunto e a distribuição importam. O conjunto de modificadores do exemplo Elite/Solo nível 12 é `6, 4, 2, 1, 1, 0`. Se for necessário exibir scores, escolher par/ímpar a partir do modificador é uma decisão adicional; vários scores produzem o mesmo modificador.

A nota de `Adversary!H9` recomenda 2 saves proficientes em níveis 1–8, 3 em 9–16 e 4 em 17+. A planilha usa, nos saves, atributo + PB se proficiente ou metade do PB arredondada para baixo se não, mais ajustes e condições. Perícias usam atributo + PB se proficiente + bônus de Mastery e ajustes; no cálculo local, cada Mastery soma 2. Os campos sugeridos indicam quantidade de perícias a partir do PB, pool de Mastery `floor(L/4)` e limites por perícia que mudam nos níveis 7 e 12. Isso precisa ser confirmado no perfil de sistema adotado, especialmente diante de atualizações de Mastery.

### 5.6. AC, DR, iniciativa e ataque: não há uma fórmula universal entre as fontes

No ramo legado do XLSX, AC combina `10 + ceil(L/4)`, armadura, faixas adicionais de nível, ajuste por classe, Iconic/Epic, role e modificadores manuais. A parcela de armadura é Light `1+Dex`, Medium `4+floor(Dex/2)`, Heavy `6`, Chakra `1+atributo selecionado`. As faixas adicionais são 0 abaixo de 7, +1 em 7–10, +2 em 11–13, +3 em 14–16 e +4 em 17+. A classe acrescenta −2/0/+2/+4 para Minion/Standard/Elite/Solo. Este último conjunto **não é** o +1/+2 de AC do Pack.

DR no XLSX parte de 2 e considera rank defensivo por armadura, Defender e outros bônus. Iniciativa combina metade do PB, Dex, classe e ajustes; o termo Iconic está com sinal negativo na fórmula local, divergindo da prosa. Ataques de armas usam atributo selecionado e propriedades; a seleção de um atributo no menu não valida sozinha o direito de usar Dexterity com aquela arma.

No Pack, as orientações genéricas são:

```text
Ninjutsu: ataque = PB + IntMod; DC = 8 + PB + IntMod
Genjutsu: ataque = PB + WisMod; DC = 8 + PB + WisMod
Taijutsu: ataque = PB + StrMod; DC = 8 + PB + StrMod
```

Acrescentar apenas os modificadores específicos autorizados. Trocar atributo por trait/clã exige a origem da permissão. O XLSX, por sua vez, usa base 10 nas DCs e bônus de classe +2/+3 em `AS13:AS15`, distintos tanto do Pack quanto da prosa do Bingo. [Pack 1, PDF p. 9](documentacao/anexos/fonte_pack1.md#pdf-9); fórmulas `Adversary!N8:N15`, `AM13:AS15`.

### 5.7. Exemplo auditável: reproduzir o valor salvo não valida o sistema inteiro

A ficha armazenada é Solo, Generalist, Uchiha, C-Rank, nível 12, quatro participantes, sem Iconic/Epic e sem Class Mod. Sua Constituição tem modificador +2. No caminho da fórmula local:

```text
HP = floor(10 + 2×12 + 5×12×(1 + 1 + 0,75×4)) = 334
CP = 334
```

O cache mostra AC 25, PB 6, iniciativa 13, DR 2 e Tenacity 12. Os gates são 200/100 em `N15/P15`, mas outro texto de exibição arredonda o primeiro para 201. Esta é uma referência de compatibilidade do snapshot, não uma ficha homologada pelo Pack. `U12`/`AA12` multiplicam a parcela dos dados na fórmula, apesar da descrição da interface sugerir ajuste da reserva máxima inteira. [Fórmulas e valores completos](pesquisa/fontes/xlsx_adversary.json).

## 6. Ações, Minions, Tenacity e classificações especiais

### 6.1. O que precisa aparecer em cada ação

Toda ação deve declarar ativação, gatilho, alcance, alvos, rolagem, custo, dano/efeito, duração, recuperação, frequência, recarga e interações. `Uma vez por turno` difere de `uma vez por rodada`; Elite Actions e turnos adicionais tornam essa diferença relevante. Reação extra não equivale a turno extra. Movimento junto de uma ação não equivale a uma Action gratuita.

### 6.2. Elite Actions: revisão importante no Pack

No Bingo, Elite tem uma ação por rodada antes/depois de outro turno, enquanto templates de ficha dizem ao final. Opções incluem Attack, Defend para ganhar reação, Move e Transform; Defend não conta como turno. Solo tem participantes−1 ações. [Bingo, PDF pp. 10–12](documentacao/anexos/fonte_bingo.md#pdf-10).

No Pack, Elite Actions acontecem **depois de turno de PC ou aliado dos PCs**. Elite recebe uma ação individual por rodada; o conjunto dos Elites recebe ações extras compartilhadas: `floor(max(P−2,0)/2)`, usando a contagem aplicável de jogadores. Não conceder esse total extra a cada Elite. Solo recebe quantidade de participantes descritos menos 1.

Cada Elite Action inclui movimento até a velocidade e uma das opções: Attack, Freeform Cast, Command ou Trait. Command custa 1 Tenacity e convoca grupo de Minions, um para Elite e dois para Solo; a redação sobre quantidade/nível do grupo exige decisão, não preenchimento automático. Trait permite ativar a opção com o custo escrito, inclusive quando sua ativação normal é Action/BA. Condições avançam como se fosse turno; condições que negam ação até fim de turno permitem refazer o save original, ou acabam se originalmente não havia save. Isso **não limpa indiscriminadamente todas as condições**. [Pack 1, PDF p. 4](documentacao/anexos/fonte_pack1.md#pdf-4).

### 6.3. Tenacity: dois sistemas diferentes

| Aspecto | Bingo 3.11 | Pack 1 |
|---|---|---|
| Reserva Elite | Metade do nível; planilha arredonda para baixo | `ceil(L/2)` |
| Reserva Solo | Nível | Nível |
| Uso básico | Dados d4 em checks/saves; pode gastar após falhar | 1 ponto = 1 rank de Mastery, máximo 3 por rolagem |
| Variante de dados | Padrão legado | Opcional: d4 por ponto, até a reserva restante; escolher um modo |
| Recuperação normal | +1 por crítico sofrido válido; +1 por superar save de jutsu de jogador por 10 sem TD, no máximo uma vez por rodada nesse gatilho | +2 no início do próprio turno de iniciativa; +1 ao obter 1 ou 20 natural em d20; refill em transição de fase |
| Outros usos | Habilidades de role, fases, Epic Jutsu | Habilidades, Command, transformação e outros custos explícitos |

A nota legada recomenda rolar todos os dados escolhidos de uma vez, em vez de tentar um por um até passar. O máximo de Mastery do Pack não autoriza acrescentar simultaneamente os d4 da variante. [Bingo, PDF pp. 10–12](documentacao/anexos/fonte_bingo.md#pdf-10); [Pack 1, PDF p. 4](documentacao/anexos/fonte_pack1.md#pdf-4); [nota `Adversary!AD8`](documentacao/anexos/notas_planilha.md#adversaryad8).

### 6.4. Minions no Pack: três modos

Todos compartilham iniciativa do grupo, usam a mesma ficha por grupo e normalmente não mantêm concentração. Se o grupo compartilha iniciativa com Elite/Solo, pode manter coletivamente uma técnica; a morte do conjurador original não termina a concentração enquanto outro membro desse grupo viver. Sem pool de CP, cada Minion conjura um Freeform Jutsu por turno sem custo. Não recebe enhancements de condições e não ganha Multiattack. [Pack 1, PDF p. 1](documentacao/anexos/fonte_pack1.md#pdf-1).

| Modo | Funcionamento |
|---|---|
| Individual | Cada Minion tem movimento e Action. O grupo compartilha uma reação, recuperada no início da iniciativa conjunta |
| Collective Turn | Uma rolagem de ataque compartilhada é comparada aos alvos válidos escolhidos; perdas antes de agir retiram contribuição imediatamente |
| Mob | Entidade única; 5–9 membros = Large, 10+ = Huge, menos de 5 = se separa em indivíduos. Age uma vez; não ganha ações por quantidade |

Mob tem `HP = 10×N + L`, e cada 10 HP perdidos contam como um membro perdido. Huge é imune a ataques/efeitos de alvo único. Sua ação força alvos no espaço ocupado ou adjacente a fazer save contra a menor DC de jutsu; sucesso crítico = zero, sucesso = metade, falha = total, falha crítica = dobro. Large usa duas vezes os dados do Minion, Huge quatro vezes. O tipo de save, a interação entre HP residual e separação, a definição de crítico e a multiplicação de modificadores fixos precisam ser estabelecidos. O próprio template de Minion falha automaticamente em saves; não confundir com os saves **dos alvos do Mob**.

### 6.5. Iconic e Epic

| Perfil | Iconic | Epic |
|---|---|---|
| Bingo 3.11 | HP/CP +1; AC +2; velocidade +20; ataques de arma +2; iniciativa +2 | HP/CP +3; AC +3; velocidade +30; saves +2; +6 pontos de atributos |
| Pack 1 | HP/CP +1; AC +1; ataques/DCs +1; +2 pontos de atributos; iniciativa +1 | HP/CP +2; AC +2; ataques/DCs +1; +4 pontos de atributos; iniciativa +2 |

O Pack não lista o bônus de velocidade antigo. Epic é reservado a adversários hostis na orientação do Pack. Iconic aliado não herda os turnos/ações extras dos sistemas de adversário. Os dois ajustes não devem ser tratados como defaults nem acumulados entre versões. Se o projeto permitir Iconic e Epic juntos, registrar essa escolha e confirmar como o perfil os compõe; a planilha tem toggles independentes, o que não basta como regra geral. [Bingo, PDF p. 9](documentacao/anexos/fonte_bingo.md#pdf-9); [Pack 1, PDF p. 5](documentacao/anexos/fonte_pack1.md#pdf-5).

## 7. Ataques e jutsus

### 7.1. Três coisas diferentes no Pack

**Freeform Strike:** ataque básico, normalmente tratado como arma, sem gasto de chakra. Pode contar como Nin/Gen/Tai por decisão de construção.

**Freeform Jutsu:** técnica com rank, keywords, chakra e efeitos configurados. Tem tabelas próprias de dano e requisitos de recuperação.

**Freeform Ability:** recurso especial normalmente alimentado por Tenacity, reservado a Elite/Solo. A apresentação diz que muda a luta sem dano direto; os exemplos incluem efeitos que causam dano posterior, portanto não transformar isso em uma proibição de todo efeito danoso. [Pack 1, PDF pp. 7–12](documentacao/anexos/fonte_pack1.md#pdf-7).

Jutsu nomeado, Jutsu-like Ability experimental do Bingo, Epic Jutsu de Solo, Ultimate Jutsu do Kage e Freeform Ability são categorias distintas. Não usar o mesmo campo booleano para todas.

### 7.2. Freeform Strike do Pack

1. Escolher melee com alcance adequado à criatura ou ranged 60 pés.
2. Usar normalmente o maior bônus de ataque; declarar a classificação do ataque.
3. Escolher o dado na tabela do nível: Minion Low, Standard Medium, Elite/Solo High.
4. Se houver rider Tier 1, consultar dano como nível−2; Tier 2, nível−3. Definir save coerente; DC menor para Minion, mediana para Standard, maior para Elite/Solo.
5. Definir tipo de dano, nome e descrição visual.

**Multiattack:** Minion sempre 1; Standard 1, passa a 2 no nível 6 e 3 no 11; Elite/Solo 2, passa a 3 no 6 e 4 no 11. Pode condensar todos em um ataque com dano cumulativo. Recomenda-se não ultrapassar três Strikes diferentes sem motivo especial.

A tabela contém multiplicadores `(x2)`, `(x3)`, `(x4)` e High indisponível em níveis 1–2. Se um rider reduzir o nível de consulta atravessando 6 ou 11, o texto não esclarece totalmente se o multiplicador da nova linha substitui a quantidade do nível real. Resolver isso antes de automatizar, assim como níveis de consulta abaixo de 1. Minions têm conflito entre a menção a rider nesta seção e a proibição de enhancements no template. [Pack 1, PDF p. 7](documentacao/anexos/fonte_pack1.md#pdf-7); [tabela integral](documentacao/anexos/dano_pack1.md).

### 7.3. Freeform Jutsu ofensivo do Pack

| Rank | Coluna de dano | Standard: nível sugerido de acesso | Elite/Solo: nível sugerido | Minion: marcos explicitados |
|---|---|---:|---:|---:|
| D | Very Low | Inicial, conforme template | Inicial, conforme template | Inicial, conforme template |
| C | Low | 5 | 3 | 11 |
| B | Medium | 9 | 7 | 20 |
| A | High | 13 | 11 | Não indicado |
| S | Very High | 17 | 15 | Não indicado |

A fonte chama os níveis de sugestões. A tabela de dano ter uma coluna S para nível 1 não significa que um NPC nível 1 possa conjurar S. Minion/Standard compartilham uma tabela de dados; Elite/Solo compartilham outra. [Pack 1, PDF pp. 8–9](documentacao/anexos/fonte_pack1.md#pdf-8).

Escolher rank, keywords e disciplina, alcance, alvos/forma, resolução por ataque ou save, efeito principal e até dois efeitos adicionais. Dano é normalmente o efeito principal; mais de três efeitos torna a técnica difícil de administrar.

```text
nível de consulta = nível real
  −1 se área
  −1 por efeito Tier 1
  −2 por efeito Tier 2
  +1 se sucesso no save não causa dano/efeitos
  +1 se exige usar o menor bônus de ataque
  +1 se exige pré-condição Tier 1
  +2 se exige pré-condição Tier 2
```

Os ajustes se acumulam. Uma pré-condição deve existir **antes** de escolher o alvo; não pode ser concedida pela própria técnica para ganhar desconto sem restrição real. Vários ataques dividem o pool final de dano; não recebem o pool inteiro cada um. No Damage on Save exige resolução por save. Escolher menor bônus de ataque exige de fato usar esse bônus. Não aplicar “desconto de ataque menor” a uma técnica sem ataque.

Alcances de referência: toque 5, próximo 30, longo 60+ pés. Formas: linha 5×60; esfera raio 20; cone 30; cilindro largura 15 e altura 30; cubo 30. As formas modificadas pelas passivas legadas de Caster são outras e não substituem silenciosamente estas.

| Tier | Efeitos apresentados |
|---|---|
| 1 | Bruised/Bleed/Shaken/Weakened; aflições elementais; Envenomed; Concussed/Demoralized/Sealed; Dazzled/Deafened; Grappled/Prone; penalidade de AC/DR/velocidade; penalidade em ataques/saves/checks/DCs; push/pull |
| 2 | Dispel/interrupção; desvantagem em ataques/saves/checks; Compelled por Berserk/Charm/Confused; Blinded/Slowed/Stunned/Exhaustion; Dazed/Staggered/Restrained; negação de Action/BA/Reaction |

A linha original repete `Bleed` duas vezes; não inferir um efeito novo para a repetição. Magnitude e ranks de certas penalidades não recebem um preço completo. Para qualquer condição, escrever como o alvo se recupera: ação, novo save ou duração curta, normalmente 1–2 rodadas. [Pack 1, PDF pp. 8–9](documentacao/anexos/fonte_pack1.md#pdf-8).

**Exemplo de consulta, sem inventar ficha completa:** Standard nível 10, jutsu B de área e um efeito Tier 1, sem bônus compensatórios: consulta nível `10−1−1=8`, tabela Minion/Standard, coluna B: `4d8+6`, média 24. Se exigir sucesso no save sem dano/efeitos, consulta 9: `4d8+8`, média 26. A DC vem da ficha e o efeito precisa de recuperação explícita. Isso não demonstra a validade de qualquer magnitude arbitrária de condição.

### 7.4. Jutsus defensivos do Pack

O texto oferece bônus de AC D +3, B +4, S +5; não explicita diretamente C e A. Outros efeitos são DR, resistência, imunidade e THP. AC/DR/resistência/imunidade duram até o próximo turno próprio ou próxima Elite Action, conforme o texto; THP duram até serem consumidos/removidos.

| Classe | D | C | B | A | S |
|---|---|---|---|---|---|
| Minion DR | 2 | 4 | — | — | — |
| Standard DR | 2 | 4 | 6 | 8 | 10 |
| Elite DR | 1d4+2 | 1d6+3 | 1d8+4 | 1d10+5 | 1d12+6 |
| Solo DR | 1d6+2 | 1d8+3 | 1d10+4 | 1d12+5 | 2d6+6 |

THP estão reservados a Elite/Solo nesse método: consultar a tabela de jutsu Minion/Standard no nível `ceil(L/4)`, coluna do rank. Imunidade requer A ou mais e protege contra um tipo. Resistência e certos efeitos secundários não têm todos os parâmetros fechados. Não generalizar a sugestão de um rider para uma tabela de preços que não existe. [Pack 1, PDF p. 10](documentacao/anexos/fonte_pack1.md#pdf-10).

### 7.5. Jutsus de suporte do Pack

Normalmente usam BA, afetam aliados e requerem concentração, exceto Burst Healing. Opções:

| Efeito | Regra descrita |
|---|---|
| Bônus de ataque ou save | D +1, B +2, S +3; degraus intermediários precisam de interpretação explícita |
| Mastery em check | D 1, B 2, S 3 |
| AC | +1 em D, +1 por rank superior |
| Dano | Em C, tratar nível de dano +1; em A, +2 |
| Velocidade | +10 pés, aumentando +10 por rank |
| Burst Healing | Cura a partir da tabela de jutsu em `ceil(L/2)`; grupo de tabela aplicável requer explicitação |
| Regeneration | Consulta Strike em `ceil(L/4)`; Standard Low, Elite Medium, Solo High; início de turno ou Elite Action conforme texto |
| Resistência | Um tipo; dois em B; três em S |

A regeneração interagindo com multiplicadores de Multiattack precisa de decisão. Cura do Pack não herda automaticamente o teto de 40% do sistema freeform legado. [Pack 1, PDF p. 11](documentacao/anexos/fonte_pack1.md#pdf-11).

### 7.6. Jutsus nomeados: seleção, custos e quantidades

No método legado, os custos simplificados são D 5, C 9, B 14, A 20 e S 25 CP, mantendo o custo real de técnicas `Special`. O adversário pode manter concentração em **até duas técnicas/efeitos simultaneamente**; esse número não é um custo de 2 CP. E aparece a custo 2 em fichas, mas não na mesma lista principal de custos. Não substituir automaticamente custos de Class Mods, habilidades especiais e recursos alternativos. [Bingo, PDF p. 15](documentacao/anexos/fonte_bingo.md#pdf-15).

**Quantidades conhecidas do Bingo:**

| Classe | D | C | B | A | S |
|---|---|---|---|---|---|
| Minion | 1 em 1–5; 2 em 6+ | 1 em 8–12; 2 em 13+ | — | — | — |
| Standard | 2 em 1–4; 3 em 5–12; 4 em 13+ | 1 em 5–8; 2 em 9–12; 3 em 13–16; 4 em 17+ | 1 em 9–12; 2 em 13–16; 3 em 17+ | 1 em 13–18; 2 em 19+ | 1 em 18–24; 2 em 25+ |
| Elite | 2 em 1–4; 3 em 5–12; 4 em 13+ | 2 em 5–8; 3 em 9–15; 5 em 16+ | 1 em 6–8; 2 em 9–12; restante não definido | 3 em 13–16; 4 em 17+; faixa anterior ausente | 1 em 13–16; 2 em 18–24; 3 em 25+; nível 17 ausente |
| Solo | 2 em 1–4; 4 em 5–12; 6 em 13+ | 2 em 5–8; 3 em 9–15; 5 em 16+ | 1 em 6–8; 2 em 9–12; restante não definido | 1 em 9–12; 2 em 13–16; 3 em 17+ | 1 em 16+; 2 em 18–24; 3 em 25+, com faixas sobrepostas |

As lacunas da linha Elite foram conferidas na imagem do PDF; não são apenas erro da extração. As faixas de Solo S exigem aplicar a faixa mais específica, se essa for a arbitragem escolhida. [Bingo, PDF pp. 9–11](documentacao/anexos/fonte_bingo.md#pdf-9).

O Pack apresenta limite **combinado de jutsus nomeados e freeform**: 4 em níveis 1–6, 6 em 7–13, 8 em 14–20, 10 em 21+. Apresenta também seleção temática por rank de adversário: D escolhe D/C; C escolhe D/C/B; B escolhe C/B/A; A escolhe B/A/S; S escolhe A/S. Isso convive com os níveis sugeridos de acesso e com a tabela de Freeform Slots, sem resolver inteiramente sua relação. É necessário escolher uma política explícita para quantidade e rank; não somar todos os limites. [Pack 1, PDF p. 11](documentacao/anexos/fonte_pack1.md#pdf-11).

Para selecionar uma técnica, verificar classificação, keywords, natureza, clã/Hijutsu, atributo, arma/componentes, rank, nível, ação, custo real, concentração, alvos, alcance, resistência e pré-requisitos. Ao montar a ficha, incluir pelo menos uma ação principal, uma opção de BA e uma reação quando a classe permite; as opções precisam caber no recurso do NPC. [Kage, PDF p. 25](documentacao/anexos/fonte_kage.md#pdf-25).

### 7.7. Freeform legado e experiências do Bingo

O freeform do Bingo usa `dano base do nível × fator de role + bônus de rank`. Converte o pool para dados pela média do dado e arredonda a quantidade para baixo. Multiattack é orientado pelo dano: 0–19 = 1; 20–39 = 2; 40–59 = 3; 60+ = 4. Dividir o pool precisa preservar os dados; o exemplo de 20d6 dividido em três ataques de 6d6 perde dois dados e não deve ser copiado sem comentário.

Condição/rank adicional reduz um dado se o pool tiver 1–5, ou dois se tiver 6+. Área reduz o pool em um quarto, arredondando a redução para baixo; não causar dano no save bem-sucedido acrescenta dois dados. Movimento forçado costuma ser 10–30 pés. Existem efeitos de drenar chakra, dados de recurso, HP, exaustão, death saves e outros recursos, mas exigem propósito e recuperação claros. Cura é rara/dedicada e sugerida até 40% do máximo do alvo por encontro nesse método. [Bingo, PDF pp. 13–15](documentacao/anexos/fonte_bingo.md#pdf-13).

Na PDF p. 65, listas de especialista oferecem jutsus adicionais por natureza/disciplina e rank, sob decisão do mestre. A Jutsu-like Ability experimental conta como jutsu para interações, não pode receber upcast e não pode ser usada no mesmo turno de outro jutsu, nos dois sentidos. Esse experimento não é automaticamente a definição do Freeform Strike do Pack. [Bingo, PDF p. 65](documentacao/anexos/fonte_bingo.md#pdf-65).

## 8. Habilidades, fases, transformações e Domains

### 8.1. Freeform Abilities e Elite Abilities

Freeform Abilities usam Tenacity, normalmente só em Elite/Solo. Custo 1: ajuste pequeno/repetível de uma ferramenta existente. Custo 2: benefício maior e menor, normalmente limitado por turno, inclusive de outras criaturas. Custo 3: habilidade definidora, executada no turno próprio e com custo de ação definido. Não converter a descrição em licença para efeitos ilimitados. Elite Abilities podem ocupar slot de trait ou freeform, mas a tabela citada de quantidades não está no Pack fornecido. [Pack 1, PDF pp. 4](documentacao/anexos/fonte_pack1.md#pdf-4), [11–12](documentacao/anexos/fonte_pack1.md#pdf-11).

Os nove exemplos são: Dirty Fighting (1/D), Shuriken Trick (1/C), Range Extension (1/B), Bloodless (2/D), Resistance Is Futile (2/C), Wrathful Presence (2/B), Rejuvenate (3/B), Shinra Tensei (3/A, com alternativa de custo 4) e Amaterasu (3/S). Seus efeitos completos estão nas páginas 11–12; incluem cegueira após manobras, área para shuriken, expansão de técnica, limpeza de Bleed, interferência em Compelled, pressão mental, redução de condições, repulsão e fogo persistente. Preserve requisito, tipo de ação, exceção e recuperação de cada um.

### 8.2. Fases por HP

Os gates de referência são 60% e 30%. Cruzar um gate limpa efeitos em andamento e muda a fase; **não concede automaticamente HP completo nem três barras independentes**. No legado, a transição é cinematográfica e não comporta ações hostis, terminando na iniciativa 0; permite recuperação limitada de jogadores conscientes e bloodied, até um quarto do nível em Hit Dice. Solo recupera 2 TD por turno após a primeira transição e 3 após a segunda, conforme o texto. [Bingo, PDF pp. 11–12](documentacao/anexos/fonte_bingo.md#pdf-11).

No Pack, transição recarrega Tenacity por completo, restaura 30% do CP máximo **somente se CP estiver em zero**, e permite até dois Hit Dice aos jogadores conscientes com no máximo metade do HP. As fases não autorizam apagar dano excedente. O acervo não determina completamente arredondamento, dois gates atravessados por um único golpe, ordem de efeitos simultâneos e o que exatamente “ongoing effects” inclui. Essas decisões devem ser explícitas. [Pack 1, PDF pp. 5–6](documentacao/anexos/fonte_pack1.md#pdf-5).

### 8.3. Transformação de chefe no Pack

**Transformação e Battlefield Domain são mutuamente exclusivos.** São ferramentas normalmente de Solo, com exceções para Elite. Transformação pode ser acionada no próprio turno por 5 Tenacity ou na primeira/segunda transição. A iniciativa passa a 99, e o adversário ganha **um turno completo adicional após cada dois turnos de PCs/criaturas aliadas especificadas**. Elite Actions continuam seguindo turnos dos jogadores; não se acionam recursivamente após o próprio turno extra. [Pack 1, PDF pp. 6](documentacao/anexos/fonte_pack1.md#pdf-6), [13](documentacao/anexos/fonte_pack1.md#pdf-13).

Escolher 2–3 benefícios: nível de dano/cura +2 Elite ou +4 Solo; 1–2 sentidos; AC +1/+2 e DR +2/+4; tamanho +1 e benefícios específicos de Large/Huge; duas resistências e uma vulnerabilidade ou imunidade e vulnerabilidade; movimento novo; manifestar criaturas mais fracas; ou Rule Break. Manifestações devem ficar pelo menos quatro níveis abaixo, com HP arredondados para baixo ao múltiplo de 10, e agir em uma Elite Action do adversário. Normalmente são até duas; para cada criatura além de duas, reduzir em dois o nível de todas as manifestações. Incluir habilidade exclusiva que aproveite a transformação e, opcionalmente, uma forma de contrariá-la.

Rule Breaks fornecidos:

| Opção | Mecânica central | Pontos que a ficha precisa explicitar |
|---|---|---|
| Stamina | Elite usa d8, Solo d12, começando no máximo; Action custa 2, BA/reação 1; recupera 2 no turno próprio; crítico/vulnerabilidade pode retirar 1 | Stamina zero causa Staggered/Incapacitated; ordem do gasto, duração e recuperação |
| Stability | Jogadores têm limite 10 e ganho d6 na iniciativa 99; adversário 20 e +2 em seus turnos; dano HP/CP retira estabilidade; cura/THP/limpeza recupera | Valor inicial zero dos jogadores e gatilho de Stunned precisam de ordenação explícita |
| Mobile Battle | Anéis: além de 30, 10–30 e até 10 pés; zona central perigosa e zona intermediária de ataque; movimento obrigatório; rolagem na iniciativa 99 pode trocar efeitos | Fronteiras de 10 pés, movimento impossível, frequência e definição das zonas |
| Mirror | Na iniciativa 99, copia defesas melhores de PC sorteado e torna-se imune aos tipos/condições primários previstos | Registrar tipos primários antes do combate e como jogadores identificam a mecânica |

Exemplos completos: Tailed Beast Cloak, Might Gates, Curse Mark e Earth Grudge Fear. Alguns dizem “dois benefícios” mas listam três, ou usam “Discipline” onde o capítulo usa Tenacity; isso está registrado como problema da fonte, não corrigido tacitamente. [Pack 1, PDF pp. 14–15](documentacao/anexos/fonte_pack1.md#pdf-14).

### 8.4. Battlefield Domain

O Domain age duas vezes: na iniciativa 99 e após `floor(total de criaturas/2)` turnos de criaturas. Seu encerramento depende do adversário vinculado ser derrotado. A Aura de base fornece **resistência**, inclusive à aplicação de condições elementais, mentais e físicas, exceto pela forma de contrariar o Domain; alguns exemplos usam “imunidade”, criando conflito. Não promover resistência a imunidade automaticamente.

O efeito de campo pode alterar alcance/alvos normais. Identificação revela um aspecto por teste apropriado; o mestre define DC, perícia, jutsu ou nível aplicável. Cumprir o counter normalmente desliga Aura e efeitos até a próxima iniciativa 99. O counter precisa ser perceptível e executável pelo grupo; não basta descrever o boss como invulnerável. [Pack 1, PDF p. 16](documentacao/anexos/fonte_pack1.md#pdf-16).

| Exemplo | Ciclo e counter |
|---|---|
| Soul Flame | Marca duas criaturas; proximidade espalha dano aos outros, isolamento provoca explosão muito forte. Destruir dois pylons de 10% do HP máximo do boss contraria o campo |
| Tsukyomi Domain | Fases lunares alteram punições ligadas a piscinas escuras; Release/limpeza mental pode criar piscina. Concussed/Dazzled no boss funciona como counter |
| Chains of Binding | Pares aleatórios transferem custo de chakra em dano no aliado; distância altera dano e Weakened; criatura sem par fica excluída. Anchor de Fuinjutsu e teste apropiado são o counter |
| Echoes of Disaster | Marcas vermelha/azul passam a aliado adjacente disposto por BA; depois explodem em dano/Weakened e bônus ao boss. Limpeza B+ lançada no boss e save correspondente podem contrariar |
| Phantom Legion | Minions vermelhos/azuis são preparados e consumidos para cura ou condições. Destruir todos contraria o ciclo |

Os exemplos têm parâmetros incompletos: intervalo de distância 10–15 em Chains, valor de interposição de certos Minions e contradição entre a orientação de counter e pylons destruídos por dano. Consulte as páginas e o registro de lacunas antes de transformar os exemplos em templates automáticos. [Pack 1, PDF pp. 16–18](documentacao/anexos/fonte_pack1.md#pdf-16).

## 9. Condições, perícias e comportamento durante o combate

As notas do XLSX incluem 31 entradas de condições e 20 entradas de perícias. Elas são parte do acervo e estão preservadas em [notas completas](documentacao/anexos/notas_planilha.md), [condições JSON](documentacao/anexos/condicoes_notas.json) e [perícias JSON](documentacao/anexos/pericias_notas.json). Não basta modelar condição como nome: algumas têm ranks, escalonamento, dano acionado por movimento/reação, interferência em concentração e conversão ao sexto rank.

Exemplos do snapshot: Bleed no início do turno, sexto rank gerando Lacerated; Bruised aumentando dano bludgeoning/earth e sexto rank gerando Staggered; Burned prejudicando concentração; Chilled punindo movimento voluntário; Shocked punindo reação; Sealed aumentando custos e reduzindo DC; Slowed limitando ataques/jutsus por turno; Exhaustion reduzindo diversos números e matando acima de dez ranks. **A regra de Lacerated na nota contém uma intenção de correção editorial para dano por rank.** Não escolher silenciosamente uma interpretação.

Condições podem substituir outras, impedir acúmulo ou compartilhar imunidades. Resistência a dano e resistência à condição não são sempre intercambiáveis; apenas aplicar a ligação onde a regra a declara. Duração específica de uma habilidade pode interagir com duração padrão de condição, o que exige precedência registrada. A limpeza de uma marca do Pack também precisa ser distinguida da limpeza de uma condição geral.

Ações de perícia relevantes incluem Trip, Grapple, Shove, Disarm, Feint, Read the Enemy, Identify Jutsu, Maintain Focus, Suppress Chakra, Draw Reserves, Search, Hide, Sneak, Sense Motive, medicina e interação social. Proficiência e Expertise abrem ações diferentes; elas não são apenas bônus numéricos. As notas trazem regras próprias de Naruto 5e, como estado Observed/Hidden/Undetected e supressão de assinatura de chakra. Algumas ações citam tabelas do SHB ausente, como resultado completo de Treat Wounds e mitigação de Cat Fall.

Uma ficha utilizável deve permitir ao mestre perceber rapidamente: sua melhor ação, reação disponível, custo do próximo jutsu, efeito mantido, fase, recurso e saída tática. NPCs não precisam lutar até morrer: missão concluída, refém perdido, líder derrotado, reserva baixa, lealdade e medo podem provocar fuga, negociação ou rendição. Isso deve ser determinado pelo conceito e contexto, não por uma porcentagem universal inventada. [Bingo, PDF p. 17](documentacao/anexos/fonte_bingo.md#pdf-17); [Kage, PDF pp. 25–28](documentacao/anexos/fonte_kage.md#pdf-25).

## 10. Construir o encontro, não apenas a ficha

### 10.1. PAL, TEL e REL do Kage

```text
PAL = soma dos níveis dos jogadores / quantidade de jogadores

peso de classe: Minion 0,5; Standard 1; Elite 2; Solo 4
ajuste de nível por Class Mod: 2 / 4 / 6 conforme tier
nível para o orçamento = nível + ajuste de Class Mod, quando aplicável
contribuição base de inimigo = nível para o orçamento × peso de classe
```

Para a comparação de dificuldade, inimigos quatro ou mais níveis acima do PAL têm contribuição dobrada; quatro ou mais abaixo, reduzida à metade. Se houver mais adversários que jogadores, o multiplicador de quantidade aumenta 0,5 a cada dois adversários excedentes. Somar e dividir pelo número de jogadores para a comparação de REL com PAL. A fonte coloca o bônus de Class Mod no nível, não como um prêmio fixo após somar o TEL; a implementação deve explicitar se usa esse nível ajustado também ao comparar com PAL. [Kage, PDF p. 19](documentacao/anexos/fonte_kage.md#pdf-19).

| Diferença REL−PAL descrita | Dificuldade |
|---|---|
| −3 ou menos | Very Easy |
| −2 ou menos | Easy |
| Entre −1 e +1 | Moderate |
| +2 ou mais | Hard |
| +3 ou mais | Deadly |

Os rótulos se sobrepõem: avaliar Deadly antes de Hard e Very Easy antes de Easy é uma **proposta operacional**, não uma nova frase da fonte. Como PAL/REL podem ser fracionários, os intervalos entre categorias também exigem política. O exemplo do Kage mostra PAL 7 para níveis 7, 10, 4 e 8, mas a média exata é 7,25; não há arredondamento geral suficientemente claro para aplicar automaticamente. O texto também diz que dois Easy contam como um encontro dentro do item de Very Easy, deixando ambígua a intenção dessa contagem.

**Exemplo sem ambiguidades de arredondamento:** quatro PCs nível 8 contra quatro Standards nível 8, sem mods: TEL 32; nenhum ajuste por diferença/quantidade; REL 8; diferença zero, Moderate. Trocar por um Solo nível 8 mantém peso base 32, mas suas ações e reservas dependem de outro subsistema; essa igualdade de orçamento não prova equivalência real em mesa.

O peso 0,5 de Minion no Kage não equivale a quatro/cinco Minions por Standard dos outros livros. O peso 4 de Solo é fixo nessa tabela; a reserva e ações podem escalar com participantes. Invocações e Mobs exigem política para contagem; não converter cada entidade em peso extra sem declarar como ela entra.

### 10.2. Missão, recursos, terreno e recompensas

Ranks sugeridos de missão: D níveis 1–4, C 5–8, B 9–12, A 13–16, S 17–20, S+ 21+. Objetivos principais incluem romper, capturar, escoltar, matar, guardar e roubar; objetivos secundários e reviravoltas mudam a dificuldade sem exigir aumentar todos os atributos.

A orientação parte de três encontros sem descanso; short/long/full rest acrescentam capacidade estimada de um/dois/três encontros. Hard deve ser compensado por um Easy, Deadly por dois, dentro da proposta de missão. Isso é planejamento de recursos, não uma regra para somar XP por criatura e converter em dificuldade. [Kage, PDF pp. 16–20](documentacao/anexos/fonte_kage.md#pdf-16).

Escolta/guarda de criatura usa HP `10×PAL` e regras de proteção por aliado a 5 pés; a criatura pode seguir ordens, mas não sacrifica automaticamente a vida. Estrutura de objetivo de guarda usa `20×PAL`, como regra da missão, distinta das estruturas físicas gerais. Definir alvo do encontro, rota, cobertura, verticalidade, informação e alternativas é tão importante quanto a ficha inimiga. [Kage, PDF pp. 17–18](documentacao/anexos/fonte_kage.md#pdf-17).

Recompensas envolvem Ryo, DT, itens, seals e objetivos secundários, com tabelas próprias nas PDF pp. 20–24. Recompensas por nível não devem ser tratadas como cumulativas sem indicação. Trivialidade/extremo e Hard Mode têm ajustes próprios. O catálogo de itens foi preservado na [fonte integral](documentacao/anexos/fonte_kage.md#pdf-20); não usar o XP de 1/10/25/100 da ficha como uma conversão universal para Ryo ou DT.

### 10.3. Revisão de equilíbrio

Verificar o grupo médio, não apenas o personagem mais otimizado. O Kage recomenda atenção quando a chance de acerto já fica abaixo de 50% antes de reações: elevar defesas para conter um único PC pode excluir os demais. Medir dano por rodada, chance de ação útil, controle, recuperação, capacidade de contrajogo e duração do encontro, incluindo turnos extras e invocações. [Kage, PDF pp. 44–46](documentacao/anexos/fonte_kage.md#pdf-44); [Bingo, PDF p. 17](documentacao/anexos/fonte_bingo.md#pdf-17).

## 11. Conteúdo complementar que influencia NPCs

As regras abaixo foram estudadas e estão detalhadas no [documento de opções de campanha](documentacao/OPCOES_DE_CAMPANHA.md), com referência às páginas e aos textos completos. Sua aplicação depende da campanha e do tipo de NPC.

| Subsistema | Consequência para a criação |
|---|---|
| Campanha e sessão inicial | Época, tom, limites de conteúdo e objetivos dos jogadores orientam quais NPCs fazem sentido |
| Social, infiltração, perseguição e armadilhas | Exigem atitude, perícias, percepção, informação, mobilidade e DCs; nem todo obstáculo é combate |
| Organizações | Reputação, deveres, hierarquia e benefícios; não se confundem com slots de Affiliation Traits |
| Class Mods | Podem mudar muito o poder; dependem de fontes adicionais e alteram orçamento de encontro |
| Combate subaquático, flanqueamento e crítico simplificado | Alteram cenário, acerto, elementos e dano; precisam de flags explícitas |
| Wills e Hard Mode | Alteram recursos, duração, progressão, ações e adversários; não são base universal |
| Injuries e prosthetics | Ferimentos persistentes, locais anatômicos, recuperação, próteses e transplantes exigem dados próprios |
| Elemental Reactions | Interações entre naturezas; não equivalem a ter vários tipos de dano no mesmo campo |
| Estruturas e materiais | Objetos têm HP/DR e regras de colapso distintas de criaturas e objetivos de missão |
| Ultimate Jutsu e Team Attacks | Recursos e coordenação de técnicas; não equivalem a Freeform Abilities ou Elite Actions |
| Multiclass legado, Latent Elements e Group Initiative | Regras opcionais/legadas/experimentais que não devem entrar silenciosamente no gerador |
| Bounded Accuracy experimental | Limita números totais incluindo vários bônus; não é uma simples redução do PB |
| Variantes Ryu, Senju, Uzumaki, Uchiha | Substituem características específicas e preservam as demais; não são novos pacotes para acumular com o original |

## 12. O que a planilha realmente oferece

| Aba | Função observada |
|---|---|
| Front Page | Apresentação, instruções e links |
| Build advice & Toggles | Versão, recomendações e configurações matemáticas/experimentais |
| Encounter Tracker | HP/CP/TD em combate, condições, adversários/aliados, grupos de Minions |
| Adversary | Montagem e apresentação da ficha, atributos, equipamentos, traits, jutsus e ajustes |
| CustomTraits | Inserção de traits locais |
| CustomJutsu, oculta | Estrutura/exemplo para jutsus customizados |
| CustomAtks&Clans | Ataques e clãs personalizados |
| CustomOpen, oculta | Bônus e conteúdo adicional por nome/categoria |
| TraitsMain | Catálogo de traits, passivas, afiliações e Class Mods |
| JutsuMain | Catálogo principal dos 1.820 registros |
| ChartsMain | Tabelas de estatísticas, níveis, ranks, classes, roles, clãs e bônus |
| WeapMain, oculta | Armas, ferramentas auxiliares e notas extensas de perícias |
| Jutsu Lookup | Busca filtrada |
| Jutsu Randomizer | Seleção/sorteio filtrado |
| Scratch Sheet, oculta | Rascunho e ajustes; não é autoridade de regras |

Foram preservadas 52.978 células com conteúdo e 42.073 células com fórmula. Muitos conteúdos são fórmulas importadas com cache. Há fórmulas compartilhadas cujo texto só aparece na célula inicial; os atributos OOXML foram guardados e não devem ser interpretados como “fórmula vazia”. Não houve recálculo funcional da planilha em Excel/Google Sheets.

A exportação usa `IFERROR(__xludf.DUMMYFUNCTION(...), valor_salvo)` para funções do Google Sheets e arrays. Isso pode mostrar uma ficha aparentemente normal enquanto usa apenas um valor antigo. Existem ainda `IMPORTRANGE`, consultas, referências a tabelas ausentes, colunas de Class Mods fora do intervalo nomeado e botões dependentes do ambiente original. Os scripts de interface mencionados nas notas não são uma implementação disponível dentro deste XLSX.

Os toggles de máximo HP/CP e outros recursos têm notas `WIP`; o ramo de HP/CP examinado usa valores médios. O modo `V4.0 Test Material` contém outra matemática e referência externa; não corresponde automaticamente ao Pack 1. A marca visual “campo verde” é um auxílio de interface e não demonstra compatibilidade de todas as regras.

Na busca de jutsus, as notas dizem: `-Lw` inclui ranks inferiores; keywords usam todos os termos indicados; componentes aceitam qualquer um dos listados, com limite de cinco entradas descrito; campos vazios podem desativar filtros. Não trocar AND/OR ao replicar a busca. IDs precisam incluir a linha/fonte: `OVERDRIVE`, `STORM` e `PENETRATE` aparecem duas vezes cada. O rank `Art` não foi convertido em S nem descartado. [Notas completas](documentacao/anexos/notas_planilha.md); [estatísticas do acervo](documentacao/anexos/estatisticas.json).

## 13. Requisitos para o futuro gerador

O primeiro produto deve ser um **gerador de ficha com perfil explícito e explicação de cálculo**. Um simulador de combate é outro nível de trabalho, pois exige interpretar o texto dos efeitos e seus timings. Sorteio de nomes e jutsus, sozinho, não produz um NPC legal nem equilibrado.

O sistema deverá:

1. Registrar fonte, versão, página/célula e estado de revisão de cada regra.
2. Separar escolhas narrativas, mecânica da criatura e contexto do encontro.
3. Filtrar opções por perfil, classe, role, rank, nível, clã, natureza, pré-requisitos e recursos.
4. Distinguir proibição, recomendação e exceção concedida pelo mestre.
5. Calcular estatísticas por dependências, mostrando parcelas e arredondamentos.
6. Evitar duplicar bônus, passivas e efeitos já incorporados à ficha.
7. Respeitar custo e economia de ações, inclusive fases, turnos extras e grupos.
8. Rejeitar geração “validada” quando uma regra essencial estiver ausente/ambígua; permitir rascunho claramente identificado.
9. Gerar tática e contrajogo a partir do kit real, não prometer ações que o NPC não possui.
10. Manter geração reproduzível com seed, decisões e versão do catálogo.

Os campos, validações, casos de referência e etapas propostas estão na [especificação detalhada](documentacao/ESPECIFICACAO_GERADOR.md). As decisões pendentes estão em [divergências e lacunas](documentacao/DIVERGENCIAS_E_LACUNAS.md). Nenhum desses documentos implementa o gerador ainda; eles tornam a próxima etapa concreta e auditável.

O [relatório de validação documental](documentacao/anexos/validacao.json) registra hashes, contagens, IDs, tabelas, exemplos matemáticos e links conferidos. Ele não é uma certificação funcional da planilha nem um teste de todas as interações do sistema.

## 14. Fontes, preservação e limites da pesquisa

As fontes de autoridade deste guia são os **arquivos locais fornecidos**, identificados por hash no [inventário](pesquisa/fontes/inventario.json). Os originais não foram alterados. A extração de texto, células, fórmulas, validações, intervalos nomeados, hiperlinks e notas está em `pesquisa/fontes` e `documentacao/anexos`. OCR foi usado para localizar texto embutido em imagens; quadros importantes do Kage nas páginas 2, 71, 72, 78 e 81 foram conferidos visualmente.

| Fonte | Caminho local |
|---|---|
| Kage Guide | [PDF original](Official%20Naruto%205e%20Kage%20Guide%20-%20Copia.pdf) |
| Bingo Book | [PDF original](Naruto%205e%20-%20Bingo%20Book%20-%20Copia.pdf) |
| Pack 1 | [PDF original](Bingo%20Book%20Pack%201%20-%20Adversaries%20-%20Class,%20Freeform,%20Roles,%20Role%20Traits.pdf) |
| Builder | [XLSX original](N5E%202025%20Adversary%20Builder%20(Make%20a%20copy)%20-%20Copia.xlsx) |

Links externos indicados nas próprias fontes, **não verificados como versões atuais**: [Shinobi Handbook](https://drive.google.com/file/d/1lSqTKAbzWptSUhov9iHsslxk8H-B3W5b/view), [classes](https://drive.google.com/file/d/1Q_VwNvOs1ry6Zw9SW9DLqWnbZyNHSZdu/view), [clãs](https://drive.google.com/file/d/19cqLmA1fXgtaVFufdw8iSVVw3vrSlzk-/view), [jutsus](https://drive.google.com/file/d/1wOsPeLLN85kQ2knL9slxyoZCL6VepR22/view). Tentativas de abrir os dois builders Google Sheets referenciados foram bloqueadas pela ferramenta de navegação; nenhum conteúdo remoto desses builders foi usado como evidência. Não afirmamos que o snapshot local é a edição atual do sistema.

**Critério de conclusão desta pesquisa:** o acervo foi mapeado, suas regras de criação foram sintetizadas, catálogos e exceções foram preservados, e os pontos que impedem uma automação fiel foram expostos. A próxima criação de NPC deve informar qual perfil usar; a próxima implementação deve primeiro resolver as lacunas dos subsistemas que pretende habilitar.
