# Bingo — Perfil Mesa 1.0

Este é o contrato de regras implementado pelo aplicativo. **Mesa 1.0 é uma composição do projeto, não uma edição oficial única de Naruto 5e.** Os originais fornecidos divergem. Este documento distingue as regras aproveitadas das escolhas necessárias para produzir fichas utilizáveis e reproduzíveis.

O motor é [engine.py](engine.py). A pesquisa completa permanece no [guia de criação](../GUIA_CRIACAO_NPCS_NARUTO_5E.md). Os quatro arquivos originais foram preservados.

Desde Bingo 2.1, novos NPCs e encontros usam jutsus nomeados do **Jutsus-Jiraya.pdf** por padrão. O contrato de seleção, extração e compatibilidade está em [JUTSUS_JIRAYA.md](JUTSUS_JIRAYA.md). As fórmulas numéricas deste documento continuam válidas; as técnicas freeform abaixo são uma opção explícita. Fichas antigas mantêm esse modo até a conversão.

## 1. Fontes e precedência

| Fonte | Uso neste perfil |
|---|---|
| Jutsus-Jiraya.pdf, 341 páginas | Fonte padrão de nomes, custos e textos de 1.413 jutsus |
| Bingo Book, PDF 8–16 | Estrutura da fórmula de reservas, custos de referência e modificadores de certos clãs/tipos |
| Planilha Adversary Builder, ChartsMain e Base Adversary | Progressão de atributos, proficiência, base de AC/DR e coeficientes de função |
| Adversaries Pack 1, PDF 1–5 | Classes, Tenacity, ações extras, Iconic, gates e lacaios |
| Adversaries Pack 1, PDF 7–11 | Freeform, Multiattack, tabelas de dano, defesa e suporte |
| Adversaries Pack 1, PDF 19–29 | Seleção de função, traços e esclarecimentos comuns |
| Kage Guide | Contexto de condução de encontros; não substitui as fórmulas adotadas |

“PDF 7” significa a sétima página do arquivo, independentemente da numeração impressa. Os links de fonte na ficha abrem o PDF original na página correspondente.

Decisões do perfil são estáveis para a versão `mesa-1.0`. Uma mudança estrutural futura deve criar outra versão e migrar as fichas explicitamente. Não usar o cache da planilha como prova de equivalência com o Pack.

## 2. Entradas e sorteio

- Níveis inteiros de 1 a 30. Elite começa no nível 3 e Solo no 5, adotando as recomendações de uso como restrições deste perfil. Não há dados High de Strike para níveis 1–2.
- Rank D, C, B, A ou S. “Pelo nível” usa D 1–4, C 5–8, B 9–12, A 13–16 e S 17–30. Essa distribuição é uma conveniência do projeto, não uma equivalência obrigatória de nível/rank.
- Classes Minion, Standard, Elite e Solo. Os nomes de interface são Lacaio, Padrão, Elite e Chefe solo.
- Funções Striker, Defender, Lurker, Controller e Supporter. Solo não tem função: acessa traços de todas as funções.
- Clãs/tipos e afiliações vêm dos menus da planilha, excluindo o marcador de teste. Variantes T7 e outras opções não recebem automaticamente regras de um livro ausente.
- Natureza, armadura, atitude, 1–10 jogadores, complexidade 1–3, identidade e Iconic.
- “Gerar NPC” respeita as escolhas. “Sortear tudo” sorteia campos destravados; não sorteia tipo narrativo/combate, número de jogadores, complexidade ou Iconic, tratados como preferências da mesa.
- O sorteio geral usa níveis 1–20, os primeiros 30 clãs do catálogo e as primeiras 10 afiliações, priorizando shinobi para uso comum. As demais opções continuam selecionáveis manualmente. A seleção de classe respeita o nível. Se classe estiver travada e nível destravado, o nível é elevado ao mínimo necessário.
- Campos travados com valor “Aleatório”, “Automática” ou “Pelo nível” preservam essa política, e não um resultado anterior.
- A semente passa por SHA-256 e inicializa um PRNG determinístico. Há um fluxo para opções e outro para conteúdo. A mesma semente e configuração resolvida reproduzem a ficha inicial. Rolagens de mesa usam aleatoriedade independente e não alteram a semente.
- A edição de narrativa não é reproduzida apenas pela semente: use a exportação JSON para preservar alterações.

## 3. Atributos, proficiência e perícias

Para nível `L`, a linha consultada é `L + 6` de ChartsMain. Standard e Minion usam I:N; Elite e Solo usam P:U. Os seis valores são modificadores, distribuídos do maior para o menor segundo esta prioridade do projeto:

| Função | Prioridade |
|---|---|
| Striker | FOR, CON, DES, SAB, INT, CAR |
| Defender | CON, FOR, DES, SAB, INT, CAR |
| Lurker | DES, INT, CON, SAB, CAR, FOR |
| Controller | INT, SAB, CON, DES, CAR, FOR |
| Supporter | SAB, CON, INT, DES, CAR, FOR |
| Solo | INT, CON, DES, SAB, FOR, CAR |

PB = `3 + floor((L − 1) / 3)`.

O usuário pode substituir os seis modificadores base, de −5 a +15. O bônus de atributo de Iconic é aplicado depois, evitando duplicação ao editar. A faixa de edição é uma limitação da ferramenta, não uma regra de progressão do sistema.

Saves proficientes: os primeiros 2 atributos da prioridade nos níveis 1–8, 3 em 9–16, 4 em 17–30. Save = modificador + PB, ou `floor(PB/2)` sem proficiência, mais bônus de função e classe. **Minions falham automaticamente nos saves**, independentemente do valor interno da fórmula.

O kit seleciona três perícias temáticas por função, sem Mastery permanente. Perícia = atributo + PB. Isto é uma simplificação explícita de construção, não o preenchimento integral dos pools sugeridos pela planilha. Os nomes originais aparecem na ficha. Percepção passiva = 10 + SAB + PB se Perception foi selecionada.

## 4. Reservas

Para cada reserva:

`floor(10 + CON × L + MédiaRank × L × (1 + Função + Classe + Clã + Iconic))`

O termo `10 + CON × L` não recebe o multiplicador. CON também alimenta chakra. A média de rank usada no snapshot é D=4, C=5, B=6, A=7, S=11. O motor calcula os coeficientes em centésimos inteiros para não perder um ponto por imprecisão de ponto flutuante. HP mínimo 1; CP mínimo 0.

| Função | Termo HP | Termo CP | AC | Saves | Velocidade adicional |
|---|---:|---:|---:|---:|---:|
| Striker | 1,3 | 0,6 | +2 | 0 | +15 pés |
| Defender | 1,4 | 0,8 | −1 | +1 | +10 pés |
| Lurker | 0,7 | 1,2 | −2 | +1 | +25 pés |
| Controller | 0,8 | 1,2 | 0 | +2 | 0 |
| Supporter | 0,8 | 0,8 | +1 | 0 | +5 pés |
| Solo, sem função | 0 | 0 | 0 | 0 | 0 |

Os coeficientes são os da tabela completa de função da planilha, incluindo o deslocamento total do Lurker. Usar zero de função para Solo é uma decisão explícita porque o Pack retira a função, mas não fornece uma nova base completa de cálculo.

Classe: Standard=0; Elite=1,25; Solo=`1,5 + 0,5 × jogadores`. Iconic soma 1 em cada reserva. Minion ignora essa fórmula: HP=`10 + L`, CP=0, sem Multiattack, sem traços automáticos neste perfil.

Clãs/tipos com ajustes numéricos adotados da prosa do Bingo, PDF 16:

| Clã/tipo | Termo HP | Termo CP | Outros ajustes |
|---|---:|---:|---|
| Senju | 0,5 | 0 | — |
| Uzumaki | 0 | 0,5 | — |
| Construct | 0,5 | 0,5 | — |
| Demon | 1 | 1 | +1 nos ataques/DCs das três disciplinas |
| Plant | 0 | 1 | — |
| Monstrosity | 1,5 | 0 | +1 ataque/DC Taijutsu |
| Sage Creature | 1 | 1 | +1 ataque Ninjutsu, +2 ataque Taijutsu |
| Mutant | 0,5 | 0,5 | +1 ataque/DC Genjutsu e Taijutsu |
| Undead | 0,5 | 0,5 | — |

Outros clãs não alteram automaticamente números. Nenhum clã recebe todas as suas habilidades apenas por ser escolhido. Afiliação também não concede um pacote mecânico automático.

## 5. Defesa, deslocamento, iniciativa e CDs

AC = `10 + ceil(L/4) + Armadura + FaixaNível + Função + Classe + Iconic`.

- Armadura: leve `1 + DES`; média `4 + floor(DES/2)`; pesada 6.
- FaixaNível: 0 em 1–6; 1 em 7–10; 2 em 11–13; 3 em 14–16; 4 em 17–30.
- Classe: Minion −2 (base legada), Standard 0, Elite +1, Solo +2. Não acumular os bônus de classe antigos da planilha com os novos do Pack.
- Iconic +1 AC; AC mínimo 1.
- DR = `2 + RankDefensivo × PesoArmadura + (3 se Defender)`. Rank defensivo D/C=0, B=1, A=2, S=3; peso leve=0, médio=1, pesado=2. Não somar duas vezes o 2 de base a partir da coluna do Defender.
- Velocidade = 30 pés + função.
- Iniciativa = `floor(PB/2) + DES + Classe + Iconic`. Classe: Minion −2, Standard 0, Elite +2, Solo +3. Iconic +1, seguindo a prosa, apesar do sinal divergente no XLSX.
- Ninjutsu usa INT, Genjutsu SAB, Taijutsu FOR. Ataque de disciplina = PB + atributo + bônus explícitos de clã/Iconic. CD = 8 + PB + atributo + classe Elite/Solo + bônus explícitos de clã/Iconic. Outras substituições condicionais de atributos são manuais.
- Freeform Strike usa o maior ataque disponível entre disciplinas e ataque físico baseado no maior FOR/DES. É uma escolha de freeform permitida pelo Pack; isso não autoriza toda arma nomeada a usar qualquer atributo.
- Iconic: +2 pontos de atributo são destinados ao atributo prioritário, equivalendo a +1 modificador; além disso, +1 ataque/DC, AC e iniciativa. Não concede velocidade.

## 6. Técnicas automáticas

Esta seção descreve o modo opcional **Freeform**, cujos nomes de ações são criação narrativa do projeto. No modo padrão **Jiraya**, apenas o ataque básico usa a tabela de Strike; as técnicas usam seus próprios nomes, custos e efeitos do PDF, conforme [JUTSUS_JIRAYA.md](JUTSUS_JIRAYA.md).

### Strike

Um único tipo de Strike, sem efeito adicional, com dados da tabela literal do Pack, PDF 7. Low para Minion; Medium para Standard; High para Elite/Solo. Cortante, 5 pés para Striker/Defender, 60 pés para os demais — escolhas de apresentação deste perfil.

| Classe | Níveis iniciais | A partir de 6 | A partir de 11 |
|---|---:|---:|---:|
| Minion | 1 | 1 | 1 |
| Standard | 1 | 2 | 3 |
| Elite/Solo | 2 | 3 | 4 |

Os dados são **por acerto**. O `x2/x3/x4` da fonte é a quantidade de ataques e não outro multiplicador de dano. O botão de dano rola um acerto; o de ataque rola um ataque. Críticos, vantagem/desvantagem e riders são resolvidos pelo mestre, usando rolagens livres quando necessário.

### Dano direto e área

Rank máximo de técnica: Standard C5/B9/A13/S17; Elite/Solo C3/B7/A11/S15; D antes disso. Minion pode chegar a C no nível 11 e nunca passa de C neste perfil conservador. Toda técnica também é limitada ao rank do adversário. São decisões operacionais diante das diferentes tabelas/orientações dos originais.

Colunas de dano: D Very Low, C Low, B Medium, A High, S Very High, tabela do Pack PDF 9. Não confundir a média impressa arredondada com a média exata dos dados.

- Alvo único: nível real, alcance 60 pés, ação, efeito instantâneo, sem condição adicional. Striker, Lurker e Solo usam ataque de jutsu (dano cheio no acerto, zero no erro); os demais usam save (dano cheio na falha, metade no sucesso).
- Área, a partir do nível 2 e complexidade 2: nível efetivo `L−1`, origem até 30 pés, esfera de raio 20 pés, afeta todas as criaturas inclusive aliados, mesma regra de save. A forma e o alcance são escolhas do projeto.
- Disciplina: Genjutsu para Supporter; Taijutsu para Striker; Ninjutsu para os demais. Save SAB para Genjutsu, DES nos outros casos. Esses são modelos de freeform, não conversões automáticas de jutsus nomeados.
- Keywords acompanham a disciplina; Ninjutsu elemental recebe Fire/Water/Wind/Earth/Lightning Release e Genjutsu recebe Visual. Componentes escolhidos para os modelos: Ninjutsu HS/CM (selos manuais e moldagem de chakra), Genjutsu CM, Taijutsu M (mobilidade). A mesa resolve restrições dos componentes e sentidos. Essas escolhas aparecem no texto das ações.
- Custo por técnica: D5/C9/B14/A20/S25 CP, referência do Bingo PDF 15. Minion tem uma técnica freeform gratuita por turno, sem reserva; o contador não fiscaliza ações por turno.
- Guarda de chakra: Ninjutsu D, reação, 5 CP, +3 AC até o próximo turno próprio ou próxima Elite Action, o que vier primeiro. Gatilho “ser alvo de ataque” e aplicação contra esse ataque são decisões do perfil.
- Pulso de confiança: Supporter recebe um Genjutsu D, ação bônus, 5 CP, aliado até 30 pés, +1 nos ataques enquanto concentrado, até 1 minuto. Duração, alvo e alcance são escolhas do perfil.
- Máximo de **duas técnicas em concentração**, não custo de manutenção de 2 CP. A manutenção segue a regra escolhida pela mesa; não é debitada automaticamente.

Complexidade 1 oferece Strike, dano direto e defesa; 2–3 adiciona área. Supporter recebe também suporte. Minion recebe apenas Strike e dano direto. Um NPC narrativo começa sem ações ou traços, com história e números de referência.

## 7. Traços

Todos os 150 traços do Pack e 899 registros da planilha podem ser consultados. O sorteio usa 117 traços resumidos em português, mantendo o texto original acessível: 23 D/C da primeira curadoria e todos os C, B, A e S das cinco funções, exceto Combat Conductor (Supporter B), cujo texto extraído perdeu o verbo que define o custo. A seleção exige função correspondente; Solo acessa todas.

**Teto de rank e prioridade (revisão de 18/10/2026, a pedido do mestre).** O teto dos traços é o mesmo dos jutsus: o maior rank liberado pelo nível e pela classe, limitado ao rank do NPC (Standard C 5, B 9, A 13, S 17; Elite/Solo C 3, B 7, A 11, S 15). O sorteio preenche primeiro com traços do rank do teto, depois um rank abaixo, e só então ranks menores se faltar opção. Dentro de cada rank, a ordem vem da semente, que continua reproduzindo a ficha. Assim, a maioria dos traços fica no teto, e nenhum fica dois ranks abaixo quando existe opção mais próxima. Antes desta revisão, o sorteio usava apenas traços D/C, limitados ao rank do NPC, sem prioridade.

Quantidade sorteada = complexidade, mais 1 para Elite/Solo, limitada ao conjunto elegível. Traços que dependem de jutsu próprio com save (Wild Stance, Transmogrified Casting, Distraction, Manipulative Control e Malice) são excluídos de Striker, Lurker e Solo com complexidade 1, porque esse kit só tem ataques. Traços com pré-requisito só entram com ele: Positioning: Leverage exige um traço de Ambush; Investment: Fortress exige outro traço de Investment. Se o pré-requisito não for sorteado, a vaga passa ao próximo traço da ordem. **Esse orçamento é do projeto.** Não representa todos os pools de traits de cada versão. Não são concedidos automaticamente Class Traits, Clan Traits, Affiliation Traits, Class Mods ou a árvore completa de poderes.

Efeitos são contextuais e não são somados aos números base. Exemplos: vantagem por posicionamento, HP temporário de Stalwart, bônus de aliados, aumento de custo por aura. A interface permite registrar os recursos depois que o mestre resolve o gatilho.

Regras comuns do Pack PDF 20 aplicadas aos selecionados: auras têm raio D10/C15/B20/A25/S30 pés conforme rank do adversário; Ambushes disparam ao acertar com vantagem, ou com aliado a até 5 pés do alvo e sem desvantagem, uma por ataque, e esse gatilho aparece no texto de cada uma; Barriers são Ninjutsu com keywords Ninjutsu/Fuinjutsu e rank do trait; Intercepts alcançam aliados a 10 pés; marcas admitem remoção por efeitos que limpam ranks de condições; quando um traço pede save, o mestre escolhe uma das CDs de jutsu da ficha. Marcas acumuláveis, acúmulos de Investment, ranks de condições e demais gatilhos são descritos fielmente, mas não automatizados: resolvem-se na mesa. Aura: Entanglement omite o atributo de save na fonte; Mesa 1.0 escolhe FOR e maior CD de jutsu, declarando isso no texto da ficha.

Adições manuais do catálogo preservam texto original, componentes, custo, duração e upcast quando presentes. Não há tradução individual revisada nem validação automática de requisitos de cada registro. IDs preservam entradas homônimas distintas. O rótulo de revisão manual permanece na ficha.

## 8. Combate e chefes

Tenacity: Elite `ceil(L/2)`, Solo `L`; demais zero. Começa cheio. Recupera 2 no início do **turno próprio na iniciativa**, 1 em qualquer d20 natural 1 ou 20 e o máximo em transição de fase. A recuperação de 1 natural é manual; o aplicativo não interpreta todo tipo de rolagem como um evento de combate.

Modo adotado: Mastery, até 3 pontos em um teste de atributo ou save; cada ponto concede um rank naquela rolagem. O valor final do benefício é resolvido conforme as regras da mesa. Não há mistura automática com a alternativa de d4. Custos de outras habilidades de Tenacity seguem seu texto e podem ser registrados separadamente.

Elite hostil: 1 Elite Action por rodada, mais um orçamento `floor(max(jogadores−2,0)/2)` **compartilhado entre todos os Elites**, não uma adição por criatura. Solo hostil: jogadores−1 por rodada. Adversários aliados ou neutros não recebem ações extras neste perfil, uma extensão conservadora da recomendação sobre aliados Iconic. As ações extras não recuperam Tenacity.

Gates automáticos apenas para Solo; o uso opcional em Elites continua manual. Limiares = `floor(60% HP máximo)` e `floor(30% HP máximo)`. HP não é restaurado e o dano excedente não é apagado. Se um golpe atravessa os dois limiares, o mestre avança uma fase por clique para conseguir resolver cada transição. Morte/derrota e a decisão de realizar uma transição a 0 HP pertencem à mesa; o botão fica indisponível a 0 HP.

Em cada gate: Tenacity volta ao máximo; se e somente se CP está em zero, recupera `floor(30% CP máximo)`. A limpeza de efeitos em curso, a descrição da transição até iniciativa 0 e mudanças de cenário são manuais. **Cada personagem jogador consciente e com no máximo metade dos próprios HP máximos pode gastar até 2 Hit Dice para se curar** (Pack PDF 5). Não se trata de curar o chefe nem de contar quantos jogadores estão conscientes.

O painel é um auxiliar, não um simulador de combate: não agenda todas as ações, não resolve alcance/linha de visão, concentração, interrupções, resistências, fraquezas, imunidades, condições, críticos ou cura de outros personagens automaticamente.

Ao informar dano, desconte DR/resistências conforme a mesa antes de digitar. A ferramenta absorve dano primeiro com HP temporário e depois HP, limitado a zero. Cura não excede o máximo. Chakra e Tenacity não ficam negativos. HP temporário novo substitui o valor anterior. “Iniciar turno próprio” incrementa o contador de rodada; em iniciativas com turnos adicionais, ajuste a condução manualmente e não use esse botão para Elite Actions.

## 9. Persistência, exportação e segurança local

- Banco SQLite em `dados/bingo.sqlite3`, com WAL e transações. Fichas persistem quando servidor e navegador fecham. Rascunho e escolhas ficam em localStorage do navegador utilizado.
- “Salvar” ou Ctrl+S grava a ficha atual. Abrir outra ficha ou gerar novamente substitui o rascunho atual; salve ou exporte antes de trocar se quiser preservá-lo.
- Exportação JSON preserva ficha e estado de combate. Markdown inclui números máximos, história, ações, traços e cálculos. Impressão/PDF usa a ficha completa, com segredos do mestre: não é uma versão pública para jogadores.
- Backup exporta todas as fichas salvas. Importação aceita ficha ou backup Mesa 1.0, valida antes de gravar e importa como cópias, sem sobrescrever personagens existentes. Limites: 12 MB, até 1.000 fichas por importação e 150 ações/traços por ficha.
- Na importação/salvamento, os números derivados são recalculados a partir da configuração; não são confiados a números arbitrários do JSON. Textos são exibidos com escape HTML. Rolagens usam um parser de dados sem execução de código.
- Servidor apenas em `127.0.0.1`, valida Host/Origin e não serve a raiz inteira do computador. Não usa APIs externas, CDN, conta ou telemetria.

## 10. Limites e evolução

Class Mods, Epic, Mobs, traits completos com efeitos automatizados, transformações, domínios, módulos sociais e Hard Mode não estão implementados como simuladores. A pesquisa desses assuntos permanece disponível e ações/notas manuais permitem registrar escolhas para uma sessão. O perfil prioriza fichas de adversários utilizáveis e regras rastreáveis dentro do escopo acima.

O orçamento REL/PAL e a geração de grupos foram implementados separadamente no [Perfil Encontros Kage 1.0](PERFIL_ENCONTROS.md), sem alterar as fórmulas desta ficha. O tier de Class Mod pode ajustar o orçamento do encontro, mas seus poderes continuam manuais.

A ferramenta não promete equivalência de dificuldade entre classes nem equilíbrio garantido contra qualquer grupo. O número de jogadores altera reservas e ações de Solo; não mede a força real da composição dos PCs. Use os critérios do Kage Guide e o contexto da campanha para ajustar encontros.

Para desenvolver outro perfil: versionar as decisões, associar cada efeito a origem/condição, testar limites e exemplos de fonte e manter as fichas antigas interpretáveis. Não transformar uma entrada de catálogo em regra executável apenas pelo nome.
