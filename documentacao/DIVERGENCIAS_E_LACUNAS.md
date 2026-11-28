# Divergências, lacunas e decisões necessárias

Complemento do [guia principal](../GUIA_CRIACAO_NPCS_NARUTO_5E.md). Este registro impede que uma diferença de versão, exemplo inconsistente ou falha de exportação vire uma regra inventada no gerador.

**Tipos:** `versão` = fontes adotam regras diferentes; `lacuna` = falta um parâmetro; `inconsistência` = texto/tabela/conta não combinam; `exportação` = problema do XLSX/OCR; `composição` = interação sem precedência definida. **“Decisão” é uma proposta para o projeto, não uma errata oficial.** Uma divergência não impede todo o projeto: impede certificar o subsistema dependente até resolvê-la.

## 1. Autoridade e versões

| ID | Tipo | Evidência | Consequência e decisão proposta |
|---|---|---|---|
| V01 | versão | Kage 3.12, Bingo 3.11, Builder 1.0.7 com toggles 3.11/3.10 e tabela de roles de fevereiro de 2026 | Fixar os quatro arquivos por hash e atribuir perfil por subsistema |
| V02 | lacuna | Pack 1 tem metadados de 2026, mas não declaração inequívoca de edição ou substituição integral | Referir-se como `Pack 1 local`; não afirmar que é o sistema oficial completo mais recente |
| V03 | lacuna | Pack começa na página impressa 6 e remete a Quick Start/base de HP ausentes | Não gerar ficha completa `pack1_local` sem selecionar origem de atributos, HP, AC, PB e demais bases |
| V04 | lacuna | SHB, classes, clãs, Class Mods/JCS/Archetypes não estão integralmente nos quatro arquivos | Subconjunto validado local ou obtenção das fontes específicas antes de habilitar dependências |
| V05 | exportação | Fichas do Bingo têm camada textual/OCR com `l/1`, `O/0`, `B/8`, colunas intercaladas | Imagem do PDF prevalece sobre OCR; nenhuma correção automática pelo contexto sem registro |
| V06 | exportação | Kage tem quadros de regras em imagens, particularmente PDF 71/72/78/81 | Incluir suplemento conferido visualmente; extração de texto simples é insuficiente |
| V07 | versão | Bingo PDF 4 declara alpha e matemática inconsistente | Tratar fichas como exemplos e auditar; o próprio autor não as certifica como padrão perfeito |

Referências: [Bingo pp. 2–4](anexos/fonte_bingo.md#pdf-2), [Kage p. 2](anexos/fonte_kage.md#pdf-2), [Pack p. 1](anexos/fonte_pack1.md#pdf-1), [inventário](../pesquisa/fontes/inventario.json), [XLSX](anexos/tabelas_planilha.md).

## 2. Estatísticas, classes e seleção

| ID | Tipo | Fonte exata e problema | Tratamento para o projeto |
|---|---|---|---|
| M01 | inconsistência declarada | Bingo PDF 7: tabela de roles marcada `INCORRECT VALUES` | Não usá-la como autoridade numérica |
| M02 | versão | Bingo PDF 8: Standard 1/2/3/4 traits nas faixas 1–10/11–15/16–25/26+; `ChartsMain!Y` usa 2/3/4 em 1–10/11–16/17+ | Escolher uma tabela conforme perfil; não tomar o maior número |
| M03 | versão | Bingo PDF 8: Minion ganha segundo trait no 11; tabela XLSX no 12 | Não corrigir por semelhança de progressão |
| M04 | versão | Bingo Elite HP/CP +1; Pack PDF 2 +1,25 | Substituição de regra de classe no perfil, sem somar ambos |
| M05 | versão | Bingo Solo +0,75×participantes; Pack PDF 3 +1,5+0,5×jogadores | Definir contagem de jogadores/aliados por regra; não usar uma variável universal `partySize` |
| M06 | versão | Iniciativa Solo +4 no Bingo; +3 no Pack | Respeitar perfil |
| M07 | versão | AC/saves/DC de Elite/Solo: Pack +1/+2; XLSX usa outras parcelas e a prosa Bingo usa DC +1/+2 | Separar fórmula completa, bônus da classe e valor já embutido |
| M08 | versão | Iconic/Epic do Bingo PDF 9 têm HP/CP, AC, velocidade, atributos e ataques diferentes do Pack PDF 5 | Pacotes versionados; não acumular benefícios homônimos |
| M09 | composição | Toggles Iconic e Epic independentes no XLSX não explicam toda combinação em cada livro | Decidir elegibilidade e composição; a UI não é prova de regra |
| M10 | lacuna | Pack PDF 1 slots Minion 1+/5+/6+ | Manter literal até errata; não trocar 6 por 10 |
| M11 | lacuna | Pack PDF 1–3 `Freeform Slots`, PDF 4 Elite Abilities com slot de trait/freeform, PDF 11 limite combinado de jutsus | Definir o que consome cada orçamento; não somar nem equiparar todas as categorias |
| M12 | lacuna | Pack PDF 4 cita tabela de Elite Abilities não incluída | Quantidade não determinada; exigir decisão para templates dependentes |
| M13 | versão | Sete roles legados; cinco no Pack; Solo do Pack não tem role | Não mapear Caster/Generalist automaticamente nem usar role para bônus de Solo Pack |
| M14 | versão | Bingo PDF 16 versus `ChartsMain!BC:BK`: Monstrosity, Sage, Mutant divergem | Clã/tipo também exige perfil, não só classe |
| M15 | lacuna | Kashu presente no Bingo PDF 47–49 e JutsuMain, ausente no menu de clãs examinado | Permitir catálogo sem template; não preencher stats por outro clã |
| M16 | composição | Variantes do Kage 70–81 substituem características; passivas adversárias do clã original têm pacote próprio | Adaptar com orçamento e origem; não conceder todo o clã original mais a variante |
| M17 | lacuna | Atributos no XLSX são linhas de modificadores, não um score único por atributo | Se gerar scores, registrar política par/ímpar e aumentos específicos |
| M18 | lacuna | Níveis negativos/zero existem nas tabelas XLSX, Pack de dano cobre 1–30 | Separar dados auxiliares de níveis suportados; não extrapolar |
| M19 | composição | Kage PDF 26 recomenda até dois traits que melhoram a mesma estatística | Tratar como recomendação de construção, não regra silenciosa de cancelamento do terceiro |

Referências: [Bingo regras](anexos/fonte_bingo.md#pdf-7), [Pack classes](anexos/fonte_pack1.md#pdf-1), [tabelas XLSX](anexos/tabelas_planilha.md).

## 3. Fórmulas e ferramenta

| ID | Tipo | Célula/parte | Constatação e implicação |
|---|---|---|---|
| X01 | exportação | Muitas fórmulas em todas as abas | `DUMMYFUNCTION` com fallback armazena resultado; abrir sem erro não comprova recálculo |
| X02 | exportação | Fórmulas OOXML compartilhadas | Células dependentes têm texto de fórmula vazio; devem usar `si`/âncora, não ser classificadas como constantes |
| X03 | exportação | `Adversary!N8`, ramo V4 | `IMPORTRANGE` externo; não há garantia de disponibilidade nem versão |
| X04 | inconsistência | `Adversary!N10` | Iconic entra como `−2*F58`, enquanto Bingo diz iniciativa +2 |
| X05 | inconsistência | `Adversary!U8`, `AA8`, notas `S12/Y12` | Multiplicadores manuais incidem sobre parcela de dados, apesar de nota descrever reserva máxima inteira |
| X06 | composição | Durable e alterações percentuais de HP versus fórmula de U8 | Identificar a parcela exigida pelo trait, não aplicar todo percentual no campo manual automaticamente |
| X07 | inconsistência | `Adversary!AA8` | Não há ramo que remova CP de Minion como existe em U8 para HP; a classe não deve receber pool só porque a fórmula o mostra |
| X08 | incompleto | `Build advice & Toggles!W5/W9` | Notas dizem WIP; U8/AA8 examinam valores médios. Não anunciar toggle de máximo como funcionalmente validado |
| X09 | incompleto | `Build advice & Toggles!W13/W20` | Opções com notas WIP e bônus embutidos; não tratá-las como regra consolidada |
| X10 | inconsistência | `Adversary!AS13:AS15` | Base 10 e bônus Elite2/Solo3 diferem da prosa e Pack base8; resolve-se pelo perfil |
| X11 | referência | `Adversary!F10:F15`, `AM13:AM15` | Consultas a `ChartsMain!B61/B71/E58/E68` não trazem valores utilizáveis no snapshot; `IFERROR` pode ocultar o problema |
| X12 | referência | Intervalo nomeado `CMTable` | Define somente `ChartsMain!BL3:BL96`, mas buscas pedem colunas 3/5/6/7/8; não confiar em bônus de Class Mod desse caminho |
| X13 | referência | `AdvrAffilChart` e buscas em `AS13:AS15`, `AM13:AM15` | Nome sugere afiliação, mas tabela é de clãs; alguns índices usam coluna de outro bônus/disciplina |
| X14 | inconsistência | `Adversary!N13` e bônus de `ChartsMain` | Defender pode receber +3 na fórmula e +2 em outra tabela de bônus; mapear a composição antes de duplicar |
| X15 | versão | `Adversary!AK19/AK23` | Passivas por nível e habilidade têm filtros de classe diferentes; Bingo limita passivas opcionais a Elite/Solo |
| X16 | inconsistência | `Adversary!N15/P15` e exibição de fase `V69` | Gates 200/100 para HP334 em um lugar, 201/100 em outro; padronizar arredondamento por política |
| X17 | versão | `Adversary!AL8` | Ataques presumidos sobem em 5/10/15/25/30; Pack usa 6/11 e classe; Bingo freeform usa faixa de dano |
| X18 | validação ausente | `Adversary!AJ9:AR11` | Menu de atributo permite Dex com Odachi no exemplo sem comprovar permissão de Finesse; validar propriedade/pré-requisito |
| X19 | dados manuais | `Adversary!F56/F57` | Skills/Elements conhecidos exibem valores manuais; não são tabelas universais de progressão |
| X20 | dados | JutsuMain linhas 539/1584, 1153/1451, 1183/1453 | OVERDRIVE, STORM, PENETRATE repetidos; IDs não podem ser apenas nomes |
| X21 | dados | JutsuMain coluna C | Rank escrito de várias formas e um registro `Art`; normalizar os reconhecidos e manter original, sem descartar Art |
| X22 | exportação | Notas de botões, randomização, roller e Homebrewery | Scripts de Google Sheets descritos não estão implementados no XLSX; fórmulas não recuperam toda a interface |
| X23 | inconsistência conhecida na nota | `Adversary!AJ101` | Roller avisa que multiplicador pode somar valor adicional ao fim; não copiar esse comportamento como aritmética correta |
| X24 | incompleto | `Adversary!AJ45` e campos WIP | Interface distingue itens codificados e não codificados; “opção disponível” não equivale a geração funcional |

Evidência completa: [fórmulas Adversary](../pesquisa/fontes/xlsx_adversary.json), [intervalos/abas](../pesquisa/fontes/xlsx_meta.json), [notas mapeadas](anexos/notas_planilha.md), [catálogo](anexos/estatisticas.json). A auditoria foi estática; não afirma qual resultado um serviço Google atualizado produziria.

## 4. Ataques, jutsus, efeitos e cura

| ID | Tipo | Fonte e conflito | Decisão necessária |
|---|---|---|---|
| J01 | lacuna conferida visualmente | Bingo PDF 10: quantidade de jutsus Elite tem faixas B incompletas, A começando em 13 e S sem nível17 | Não completar com a linha Standard/Solo automaticamente |
| J02 | sobreposição | Bingo PDF 11: Solo S diz 1 em16+, 2 em18–24, 3 em25+ | Aplicar faixa mais específica somente como política declarada |
| J03 | versão | Bingo PDF 9/14: Minion D/C; Pack PDF 8 sugere B no20, mas template do Pack restringe colunas baixas | Não habilitar B Minion sem resolver relação rank/coluna/template |
| J04 | composição | Pack PDF 1 proíbe condition enhancements em Minion; PDF 7 explica DC de rider de Minion | Bloquear riders de condições para Minion até definir qual exceção existe |
| J05 | lacuna | Pack PDF 7: rider reduz nível de tabela, mas Multiattack é por nível real e aparece também na tabela | Definir se redução atravessa limiar de ataques; não multiplicar duas vezes |
| J06 | lacuna | Pack tabelas começam no1, Strikes High1/2 são `—` | Nível de consulta fora do domínio exige revisão; não clamp silencioso nem extrapolação |
| J07 | lacuna | Pack PDF 8: preço de Tier1/2 não define toda magnitude/rank de condição | Catálogo de riders precisa de magnitude explícita, não slider ilimitado por preço fixo |
| J08 | erro textual | Pack PDF 9 repete Bleed na lista Tier1 | Manter uma entrada de Bleed com anotação; não adivinhar o termo faltante |
| J09 | lacuna | Pack PDF 10: AC D3/B4/S5 não detalha C/A | Degraus intermediários precisam de decisão |
| J10 | lacuna | Pack PDF 10: resistência e certos efeitos defensivos não têm precificação completa | Exigir parâmetro explícito em templates que os usem |
| J11 | lacuna | Pack PDF 11: bônus de ataque/save/Mastery só D/B/S | Definir tratamento C/A sem afirmar que está escrito |
| J12 | lacuna | Pack PDF 11 Burst Healing usa tabela apropriada sem fechar seleção em todo caso | Registrar grupo e coluna da consulta por template |
| J13 | lacuna | Pack PDF 11 Regeneration consulta Strike com multiplicadores de Multiattack | Definir se cura usa entrada por acerto ou pool cumulativo |
| J14 | versão | Bingo PDF 15 cura até40%/encontro; Pack apresenta outra construção | Teto legado não passa ao Pack por omissão |
| J15 | inconsistência | Bingo PDF 13 exemplo20d6 em3×6d6 perde2d6 | Preservar pool na divisão, como decisão de aritmética, anotando o exemplo |
| J16 | versão | Custos B em certas fichas diferem de14; OCR também lê14 como74 | Conferir imagem e versão; não converter todo74 em14 sem revisão |
| J17 | lacuna | General Traits/Role Traits com Recharge3–4 ou5–6 não repetem procedimento completo de recarga | Exigir dado e timing de recarga do sistema adotado |
| J18 | composição | Pack Freeform Abilities “sem dano direto”, exemplos incluem Amaterasu e dano posterior | Classificar dano direto/contínuo; não proibir todos os efeitos que causam dano |
| J19 | versão | Jutsu-like Ability do Bingo PDF65 proíbe jutsu no mesmo turno; Freeform Strike Pack tem outra definição | Não herdar proibição entre categorias distintas |
| J20 | lacuna | Lista de técnicas especializadas do Bingo PDF65 é WIP e adicional sob mestre | Não conceder todos os jutsus de uma disciplina automaticamente |
| J21 | fonte externa | Components, custos especiais, armas, naturezas e clãs de 1.820 jutsus | Preservação literal não é validação de pré-requisitos nem execução individual |

Referências: [Bingo pp. 9–15](anexos/fonte_bingo.md#pdf-9), [Pack pp. 7–12](anexos/fonte_pack1.md#pdf-7), [tabelas estruturadas](anexos/dano_pack1.md).

## 5. Ações, fases e chefes

| ID | Tipo | Evidência | Decisão/implicação |
|---|---|---|---|
| A01 | versão | Bingo antes/depois de outra criatura; fichas ao final; Pack somente após PC/aliado | Agendador depende do perfil, não de um nome genérico `legendaryAction` |
| A02 | versão | Tenacity Elite floor(L/2) no XLSX versus ceil(L/2) no Pack | Casos ímpares precisam de teste específico |
| A03 | versão | Legado d4 e recuperação por crítico/save+10; Pack Mastery, +2 turno próprio, natural1/20 | Não combinar os modos para aumentar o recurso inadvertidamente |
| A04 | composição | Pack ações extras compartilhadas entre Elites | Pool coletivo separado da ação individual de cada Elite |
| A05 | lacuna | Pack Command descreve grupo “equal to your level” sem fechar claramente tamanho/nível | Exigir ambos os parâmetros antes de gerar grupo |
| A06 | lacuna | Mob HP10N+L e perda de membro a cada10HP | HP residual ao separar, alocação de dano e níveis altos exigem decisão |
| A07 | lacuna | Mob usa menor DC, resultado crítico, dados×2/4 | Definir save, critério de crítico e tratamento de bônus fixo |
| A08 | composição | Reação coletiva de Minion Pack versus nenhuma reação do Minion Bingo | Perfil escolhe regra; não remover a reação Pack por herança automática |
| A09 | lacuna | Gates60/30, dano pode atravessar ambos de uma vez | Ordem, dano excedente e dupla transição não estão completamente definidos |
| A10 | composição | Limpeza de “ongoing effects” em transição | Definir buffs, debuffs, concentração, marcas, efeitos permanentes e Injuries; não interpretar como cura universal |
| A11 | versão | Cura de jogadores por transição: quarto do nível em Hit Dice versus2 dados no Pack | Arredondamento/limite e perfil precisam ser explícitos |
| A12 | restrição clara | Pack CP recupera30% somente quando pool está0 | Não recuperar30% em toda transição nem encher pool |
| A13 | composição | Transformação Pack dá turno completo após2 turnos aliados dos PCs e Elite Actions após PCs | Impedir recursão de turno próprio gerando novo turno/Elite Action |
| A14 | exclusão clara | Transformação e Battlefield Domain mutuamente exclusivos | Erro de validação ao escolher ambos no perfil Pack |
| A15 | inconsistência | Exemplos PDF15 dizem2 buffs e listam3; usam Discipline em custos | Usar construção geral ou registrar adaptação do exemplo; não emitir como template validado sem revisão |
| A16 | lacuna | Stability de jogadores começa0 e zero causa Stunned | Definir se efeito só ocorre ao cair a0 ou também na criação/início do ciclo |
| A17 | lacuna | Mobile Battle fronteiras até10 e10–30 | Escolher intervalos sem sobreposição; registrar distância/grade |
| A18 | versão/inconsistência | Domain Aura diz resistência na regra, imunidade em exemplos | Não transformar resistência em imunidade por preferência |
| A19 | lacuna | Domain turno após metade das criaturas | Contagem fixa ou dinâmica após morte/invocação precisa de regra |
| A20 | inconsistência | Counter de Domain orientado além de simples dano, mas Soul Flame usa pylons destrutíveis | Tratar exemplo como exceção explicitada, sem proibir o counter descrito |
| A21 | lacuna | Chains distâncias<=10,15–30,>30 | Intervalo10–15 sem efeito definido, relevante fora de grid de5 pés |
| A22 | lacuna | Phantom Legion interposição dos Minions azuis | Quantidade e resolução do efeito incompletas |
| A23 | composição | Ultimate Jutsu, Epic Jutsu, Freeform Ability, Class Mod têm recursos próprios | Tipos distintos no modelo e regras de uso próprias |

Referências: [Bingo pp. 10–12](anexos/fonte_bingo.md#pdf-10), [Pack pp. 1–18](anexos/fonte_pack1.md#pdf-1).

## 6. Traits com revisão específica

| ID | Trait/fonte | Problema a considerar |
|---|---|---|
| T01 | Shield Mark: Fortify, Pack PDF24 | Redação marca criatura hostil para THP e depois transfere a aliado; provável inversão não corrigida oficialmente no trecho |
| T02 | Suppressing Words, Pack PDF26 | Gatilho: criatura hostil concede bônus a outra hostil; efeito: suprimir penalidade/condição. As duas partes não se alinham claramente |
| T03 | Combo Casting B | Concede uso de Tenacity a classe normalmente sem pool; tratar como exceção específica, com parâmetros completos |
| T04 | Investment: Fortress A | Requer outro Investment para funcionar; filtro precisa reconhecer dependência |
| T05 | Resonance | Certos textos acionam efeito com três marcas, mas não definem um limite/duração global de três para todo o sistema |
| T06 | Rampage/Lethal Edge e semelhantes | Ataques adicionais podem acionar outros ataques; sem cap explícito não inventar “uma vez”, mas testar loops e exigir arbitragem |
| T07 | Borrowed Time | Pode depender de BA de aliado para transferir condição; grupo sem aliado capaz precisa de revisão de contrajogo |
| T08 | Marcas/Auras/Intercept/Ambush | São famílias com timings e regras próprias; não reduzir a bônus numéricos |
| T09 | Mesmo nome em XLSX/Bingo/Pack | Identidade de nome não é equivalência de efeito nem autorização para deduplicar versões |

Referência: [Role Traits PDF20–29](anexos/fonte_pack1.md#pdf-20) e [catálogo integral](anexos/traits_pack1.md).

## 7. Encontro, opções e notas de sistema

| ID | Tipo | Fonte e problema | Tratamento |
|---|---|---|---|
| O01 | arredondamento | Kage PAL exemplo (7+10+4+8)/4 mostrado7, média7,25 | Preservar média exata até uma política de arredondamento |
| O02 | intervalos | Kage REL−PAL Hard>=2, Deadly>=3, Easy<=−2 e VeryEasy<=−3; categorias intermediárias fracionárias não fechadas | Ordem de classificação e intervalos explícitos; contagem “dois Easy” aparece no item VeryEasy e requer interpretação |
| O03 | versão | Kage peso Minion0,5; Bingo4–6; Pack5 por Standard | Não tratar essas medidas como equivalências algébricas |
| O04 | composição | Solo peso4 no Kage; reservas/ações escaladas com participantes | Orçamento é estimativa; simular economia de ações separadamente |
| O05 | lacuna | Class Mod de NPC acrescenta +2/+4/+6 ao nível no cálculo de encontro | Aplicar ao nível, não ao TEL final; explicitar se o nível ajustado também determina diferença de quatro contra PAL |
| O06 | composição | Invocações/Mobs em contagem de adversários e participantes | Contar entidades/controladores/grupos conforme regra, com log |
| O07 | lacuna | Kage Haggle piso max50/metade do preço, itens abaixo50 | Não aumentar preço ao aplicar desconto; exigir regra para itens baratos |
| O08 | lacuna | Kage skill checks de grupo com pesos duplos | Esclarecer empate e denominador de sucesso |
| O09 | tabela | Kage DCs rápidas terminam em18; Bounded termina em19 | Não extrapolar automaticamente |
| O10 | inconsistência/progressão | DT por nível cai de25 no7 para24 no8 | Manter literal e registrar diferença se usar outra tabela |
| O11 | composição | Hard Mode Controller Standard recupera TD sem reserva-base | Exceção exige cap/valor inicial ou restrição de aplicação |
| O12 | composição | Hard Mode usa Caster/Generalist e Solo com role | Incompatível por omissão com roles Pack; exige adaptação |
| O13 | lacuna | Hard Mode Dying permite movimento mas detalha exaustão para outras ações | Custo do movimento não determinado |
| O14 | ambiguidade | Hard Mode massive damage ligado a50% | Não substituir por definição de D&D sem decisão |
| O15 | composição | Group Initiative permite grupos menores agir novamente | Agendador de Pack/Domain/transformações não é diretamente compatível |
| O16 | composição | Critical simplificado dobra total, Lurker Hard Mode triplica dados | Definir interação em vez de multiplicar todo dano por6 |
| O17 | fonte parcial | Notas `Adversary!AL60` Lacerated:1d6 com parêntese de intenção1d6/rank | Registrar versão editorial; não executar as duas interpretações |
| O18 | fonte parcial | Notas de condições contêm Fear→Demoralized, regras próprias de saves e morte | Não completar com condições padrão de outro jogo |
| O19 | lacuna | Notas Cat Fall listam DCs, mas não toda mitigação; Treat Wounds remete a tabela externa | Descrição não é algoritmo completo; requer SHB correspondente |
| O20 | composição | Injury não é condição; phase cleanse remove ongoing effects | Não apagar lesão permanente sem regra específica |
| O21 | erro textual | Injury Tail Lesser usa “Hindering” em vez da classificação Lesser/Greater | Mapear somente mediante interpretação anotada |
| O22 | lacuna | Ryu variante remove Hijutsu, Dragon Heir oferece jutsus Ryu C grátis | Definir se acesso depende de outra fonte; não conceder pacote de técnicas inexistente |
| O23 | erro textual | Uchiha variante Aggressive Assault cita Agile Stance | Manter referência ao original e resolver qual benefício substitui |
| O24 | erro textual conferível | Majestic Destroyer Flame, Kage PDF80, dois resultados “successful save” incompatíveis | Exigir errata/arbitragem antes de gerar técnica executável |
| O25 | composição | Despertar Sharingan variante substitui Battle States mas preserva outros recursos | Não transformar em reset de clã nem acumular ambos os estados |
| O26 | ausência intencional não suprida | Elemental Reactions tem9 pares, sem Earth+Fire | Não inventar a combinação faltante |
| O27 | probabilidade | Bounded Accuracy associa diferença10 a50% | Calcular probabilidade com regra real de empate/extremos; tabela não precisa ser “corrigida” por isso |

Referências: [Kage completo](anexos/fonte_kage.md), [notas XLSX](anexos/notas_planilha.md).

## 8. Ordem proposta de resolução antes de implementar

1. **Perfil e base numérica:** escolher de onde vêm atributos/PB, HP/CP, AC/DR, ataques/DCs e progressões.
2. **Orçamentos:** traits, passivas, Freeform Slots, jutsus e Elite Abilities.
3. **Ações:** contagem de participantes, Tenacity, turno/rodada, gates e Minions.
4. **Freeform:** magnitude de riders, níveis de consulta, multiplicadores e cura.
5. **Catálogo habilitado:** começar por recursos com pré-requisitos completos, fonte única e interpretação revisada.
6. **Opcionais:** habilitar separadamente, com patches e testes de interação.

Uma decisão de projeto deve ter ID próprio, responsável, justificativa, fontes comparadas, escopo e casos afetados. Ela não reescreve o PDF original: fica associada ao perfil e acompanha a ficha produzida.
