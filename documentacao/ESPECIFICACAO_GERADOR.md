# Base de especificação para o futuro gerador automático de NPCs

Este documento transforma a pesquisa do [guia principal](../GUIA_CRIACAO_NPCS_NARUTO_5E.md) em requisitos de produto e dados. **É uma proposta de implementação, não regra oficial de Naruto 5e e não um gerador já implementado.** As divergências que condicionam essas decisões estão no [registro de lacunas](DIVERGENCIAS_E_LACUNAS.md).

**Atualização de implementação:** a aplicação local [Bingo](../README.md) já implementa um recorte desta proposta. Consulte o [Perfil Mesa 1.0](../criador/PERFIL_MESA_1.md) para saber exatamente o que é calculado e o que continua manual. Os requisitos amplos abaixo permanecem como referência de evolução.

A versão 1.1 também inclui criação, edição e persistência de composições, com orçamento definido no [Perfil Encontros Kage 1.0](../criador/PERFIL_ENCONTROS.md).

## 1. Resultado que o produto precisa produzir

Uma ficha deve responder, de forma legível: quem é o NPC, o que quer, como age, quais números usa, quais ações realmente pode executar e quais regras foram adotadas. Para chefes, também deve explicar fases, recursos, gatilhos, contrajogo e quantidade esperada de participantes.

Três modos iniciais propostos:

| Modo | Entrega | Dependência |
|---|---|---|
| NPC narrativo | Identidade, motivação, atitude, vínculo, informação, perícias/DCs relevantes | Campanha e módulo social |
| Adversário de combate | Estatísticas, traits, ataques/jutsus, custos e tática | Um perfil numérico e de ações completo |
| Chefe | Ficha de adversário mais fases e mecânica especial | Tenacity, agendador, counters e subsistemas de chefe revisados |

NPC como personagem jogador deve ser um modo posterior, pois exige fontes completas de classes/clãs/progressão. O usuário pode ajustar qualquer rascunho; ajustes incompatíveis devem produzir exceção identificada, não uma ficha falsamente marcada como validada.

## 2. Entradas mínimas

**Campanha:** época, local, tom, limites narrativos, perfil de sistema, módulos opcionais, natureza da missão, tamanho e níveis do grupo. Detalhes sensíveis de narrativa são preferências da mesa, não inferências sobre jogadores reais.

**NPC:** propósito, importância, atitude, modelo de ficha, nível, rank, classe de adversário, role quando permitido, clã/tipo, afiliação, natureza(s), foco tático, complexidade desejada e equipamento relevante.

**Encontro:** PCs, aliados controlados pelo mestre, invocações, adversários, grupos, terreno, objetivos, descanso disponível e duração desejada. Manter IDs de entidades e grupos separados, porque “quatro jogadores” não equivale sempre a “quatro criaturas aliadas”.

**Controle da geração:** seed, catálogo habilitado, recursos proibidos/preferidos, decisões de arbitragem e opção entre resultado estrito ou rascunho. Perguntas ao usuário só são necessárias quando faltarem decisões materiais; o sistema pode oferecer um perfil já definido e explicar suas escolhas.

## 3. Modelo de fontes e proveniência

Cada dado precisa de identidade estável e origem. Campos propostos:

```json
{
  "sourceId": "pack1_local",
  "fileHash": "sha256 do arquivo local",
  "declaredVersion": null,
  "pdfPage": 7,
  "printedPage": 12,
  "sheet": null,
  "cell": null,
  "ruleId": "freeform.strike.multiattack",
  "ruleKind": "explicit_rule",
  "reviewStatus": "reviewed",
  "conflictIds": ["J05"],
  "decisionIds": []
}
```

`ruleKind` deve distinguir regra explícita, sugestão, exemplo, opcional, legado, experimental, valor em cache, nota editorial e decisão do projeto. `reviewStatus` deve distinguir texto extraído, transcrição conferida, interpretação revisada, cálculo verificado e execução testada. Ter o texto de uma técnica não significa que ela esteja pronta para simulação.

Guardar `originalName`, `normalizedName`, `originalRank`, `normalizedRank` e texto literal. IDs como `xlsx-jutsu-0539` evitam colisão com outro OVERDRIVE. Em atualização da fonte, fazer migração por comparação de conteúdo/proveniência, não sobrescrever todo recurso de mesmo nome.

## 4. Perfis de regras

Um perfil deve selecionar explicitamente as fontes dos subsistemas:

```text
perfil
  base de atributos e proficiência
  HP/CP e regra de arredondamento
  armadura/DR/saves/iniciativa
  ataques/DCs
  roles e modifiers de clã
  traits/passivas e orçamento
  jutsus conhecidos/rank/custo
  Freeform Strike/Jutsu/Ability
  ações, reações e Tenacity
  fases/transformação/Domain
  dificuldade de encontro
  condições, perícias e descanso
  módulos opcionais e decisões de compatibilidade
```

Um perfil híbrido precisa ser nomeado como tal. Exemplo de decisão futura: usar base estatística revisada pelo projeto e ações/freeform do Pack. Isso só vira perfil utilizável depois de fixar coeficientes, orçamentos e interações; copiar algumas fórmulas do XLSX não o completa automaticamente.

Regra de precedência proposta: regra específica explicitamente autorizada substitui a base dentro de seu escopo; patch do módulo altera apenas o recurso indicado; decisão do projeto resolve lacuna sem apagar a origem; conflitos não resolvidos impedem o selo de validação. Não existe “último PDF sempre vence” por padrão.

## 5. Separar ficha base, derivados e estado de combate

| Camada | Exemplos | Motivo |
|---|---|---|
| Identidade | Nome, aparência, objetivo, medo, afiliação narrativa | Pode mudar sem recalcular todos os números |
| Escolhas de construção | Nível, rank, classe, role, atributos, equipamentos, traits | Entradas que explicam a ficha |
| Estatísticas derivadas | HP/CP máximo, PB, AC, DR, saves, ataques/DCs | Recalculáveis com rastreio |
| Plano tático | Abertura, prioridades, reação, retirada | Derivado do kit e conceito, sujeito a revisão |
| Estado de combate | HP/CP atuais, TD, THP, condições, concentração, usos gastos | Não pode alterar o template original silenciosamente |
| Contexto de encontro | Participantes, iniciativa, grupos, terreno e objetivos | Pode mudar ações/reservas conforme regra específica |
| Histórico | Geração, ajustes, decisões, migrações | Permite reproduzir e revisar |

Não salvar apenas HP334: salvar Constituição, rank, nível, termos, arredondamentos e ajustes que produziram334. Não recalcular HP máximo de Solo retroativamente a cada morte aliada se o perfil conta participantes no início do combate.

## 6. Modelar bônus e efeitos

Um modificador precisa de alvo, operação, valor, origem, condição, escopo e duração. Operações diferentes: adição fixa, coeficiente dentro de soma, multiplicação de parcela, multiplicação do total, substituição de atributo, mínimo/máximo, vantagem/desvantagem, alteração de dado, penetração, imunidade e concessão de ação.

Exemplo: `+1,25` na reserva de Elite do Pack é um coeficiente da fórmula; `+1 AC` é adição fixa; `usar Con em Ninjutsu Fuinjutsu` é substituição condicional; `ignorar10DR uma vez por turno` é efeito de resolução de dano. Não armazenar tudo como `bonus: 1`.

Campos de efeito propostos:

```text
effectId, sourceId, targetSelector, operation, statOrResource,
value, formula, activation, trigger, prerequisites,
startTiming, duration, endTiming, recovery,
frequencyLimit, recharge, stackingGroup,
exceptions, priority, decisionIds
```

Uma ação pode ter componentes múltiplos: acerto primário, save secundário, dano de chakra, marca, deslocamento e evento posterior. Cada componente deve indicar alvos, sucesso/falha, recurso consumido e recuperação. “Causa dano e Stunned” sem save/duração/custo não é suficiente.

## 7. Pipeline de construção

1. Validar entradas e identificar perfil completo.
2. Montar conceito narrativo e arquitetura do encontro.
3. Filtrar classes/roles/clãs compatíveis.
4. Selecionar linha de atributos e distribuir conforme função.
5. Selecionar proficiências, Mastery, natureza, arma e sentidos com pré-requisitos.
6. Calcular base numérica sem efeitos transitórios.
7. Selecionar traits/passivas dentro dos orçamentos e dependências.
8. Construir kit de ataques/jutsus/habilidades e recalcular os derivados afetados.
9. Adicionar fases e opções especiais se habilitadas e compatíveis.
10. Auditar recursos, ações, dano, controles e meios de recuperação.
11. Avaliar encontro e gerar recomendações de ajuste.
12. Gerar ficha legível, explicação de cálculo, referências e lista de exceções.

Sorteio deve acontecer **após filtrar elegibilidade**. Se não houver combinação válida, retornar motivo e quais restrições impedem o resultado. Não relaxar proibição silenciosamente para conseguir gerar qualquer coisa.

## 8. Validações de regras e consistência

### 8.1. Validações estruturais

- Nível dentro do domínio da fonte; rank normalizado ou categoria explicitamente especial.
- Seis atributos/modificadores com distribuição permitida e distinção entre score e modificador.
- Classe, role, clã/tipo e afiliação não confundidos.
- ID de fonte para toda opção e todo ajuste manual.
- Custos numéricos, variáveis ou Special preservados, sem converter desconhecido em zero.
- Valores vazios tratados como desconhecidos/não aplicáveis, não como bônus zero universal.
- Unidade de alcance/velocidade explícita; conversão visual para metros não altera a grade original.

### 8.2. Elegibilidade

- Trait exige role, salvo exceção Solo ou outra origem explícita.
- Dependências como Investment prévio, natureza, arma, concentração e rank verificadas.
- Minion sem CP e sem Multiattack no perfil Pack; riders conforme decisão de conflito.
- Solo Pack sem role; transformação e Domain não coexistem.
- Jutsu B no catálogo não autoriza NPC de qualquer nível/rank a conhecê-lo.
- Clã em classificação de jutsu não equivale à disciplina: usar também keywords.
- Capacidade de conjurar e conhecer são campos distintos quando o módulo faz essa distinção.
- Passivas opcionais não consomem/dispensam slots sem regra específica.

### 8.3. Aritmética e recursos

- Respeitar a parcela onde cada multiplicador incide.
- Só arredondar no ponto definido e registrar direção.
- Preservar pool ao dividir dano em vários ataques.
- Separar ataque por acerto do dano cumulativo de Multiattack.
- Não aplicar bônus de rank/role duas vezes a total já incorporado.
- Não misturar valor cacheado e resultado recalculado sem rótulo.
- Reserva inicial, máxima, atual e temporária distintas.
- Jutsu gratuito de Minion não cria chakra para transferir a outra criatura.
- Cura/regen/THP têm duração, limite e regra de stacking específicos.

### 8.4. Coerência de combate

- Toda condição tem aplicação e recuperação definida, ou sinaliza dependência externa.
- Habilidade reativa possui gatilho possível e reação disponível.
- Plano tático cabe nas ações e CP/TD de uma sequência plausível.
- Invocações têm controlador, momento de agir, comando e contribuição no encontro.
- Gate não cura HP sem regra; recuperação de CP do Pack depende de estar em zero.
- Extra attack que desencadeia extra attack exige análise de ciclo.
- Counter de Domain/transformação é executável e tem pista/forma de identificação.
- Inimigo não depende exclusivamente de uma habilidade indisponível no nível gerado.

## 9. Agendador de combate — se houver simulação no futuro

Eventos mínimos propostos: início de rodada, início de iniciativa, início de turno completo, fim de turno, janela de Elite Action, gasto de recurso, ataque, save, dano, crítico, condição aplicada/removida, gate cruzado, mudança de fase, morte, invocação e fim de encontro.

É necessário saber **quem é o dono do turno** e **qual tipo de turno/ação está acontecendo**. Recuperar +2 Tenacity no início do turno de iniciativa não significa recuperar em toda Elite Action. Um efeito “uma vez por turno” pode ter mais oportunidades que um efeito “uma vez por rodada”. Um turno extra de transformação não deve gerar outro turno extra por contar como turno de PC.

Manter uma ordem determinística para efeitos simultâneos, mas chamar essa ordem de decisão do projeto quando a fonte não a define. Antes de implementar Group Initiative, criar um adaptador de agendamento específico. Não representar todos esses casos por lista simples de iniciativa com um turno fixo por criatura.

## 10. Catálogos e migração da pesquisa

Arquivos JSON existentes são **dados de pesquisa**, não schema final do jogo:

| Arquivo | Uso inicial |
|---|---|
| [jutsus.json](anexos/jutsus.json) | Importar texto literal e metadados; manter estado “sem validação individual de execução” |
| [traits_planilha.json](anexos/traits_planilha.json) | Catálogo legado/snapshot, incluindo passivas e mods |
| [traits_planilha_excluidos.json](anexos/traits_planilha_excluidos.json) | Cabeçalhos e opções vazias preservados para auditoria |
| [traits_pack1.json](anexos/traits_pack1.json) | Nome, role, rank, página e descrição dos150 traits |
| [dano_pack1.json](anexos/dano_pack1.json) | Tabelas literais de dados, médias impressas e médias matemáticas |
| [fichas_bingo.json](anexos/fichas_bingo.json) | Índice de57 exemplos; não importar números como templates validados |
| [condicoes_notas.json](anexos/condicoes_notas.json) | Regras parciais de condições do snapshot, com versão editorial |
| [pericias_notas.json](anexos/pericias_notas.json) | Ações de perícia e referências faltantes |
| [xlsx_complementos.json](anexos/xlsx_complementos.json) | Notas, hiperlinks e partes XML adicionais |
| [inventário](../pesquisa/fontes/inventario.json) | Arquivos, hashes e metadados |

Etapas por recurso: extraído → transcrição conferida → pré-requisitos mapeados → efeitos estruturados → interação revisada → habilitado. Preservar original e decisões. A versão anterior de uma ficha deve continuar reproduzível depois que uma técnica receber atualização.

## 11. Casos de referência para implementação futura

Os casos abaixo são especificações de aceitação propostas; não são testes de um gerador já existente.

| Caso | Entrada | Resultado esperado |
|---|---|---|
| Compatibilidade do snapshot | Solo Generalist Uchiha C, nível12, ConMod2,4 participantes, demais ajustes neutros | HP/CP334 pela parcela documentada; não afirmar que é regra Pack |
| Minion individual | Nível8 no Pack | HP18, sem CP,1 ataque independentemente de nível; demais stats dependem da base |
| Mob |10 Minions nível12 | HP112, Huge; não HP220 pela soma das fichas individuais |
| Tenacity ímpar | Elite nível9 | Snapshot legado4; Pack5 |
| Ações compartilhadas |2 Elites,6 jogadores, regra Pack |1 ação individual por Elite +2 ações extras compartilhadas, conforme contagem adotada |
| Multiattack Standard | Níveis5/6/10/11 |1/2/2/3 no Pack |
| Multiattack Elite | Níveis5/6/10/11 |2/3/3/4 no Pack |
| Jutsu ofensivo | Standard10, B, área, um Tier1 | Nível de consulta8;4d8+6; média24 |
| Compensação no save | Caso anterior, sucesso sem dano/efeitos | Consulta9;4d8+8; média26 |
| Consulta inválida | Strike nível1 com redução por rider | Não buscar nível negativo nem inventar dado; retornar lacuna |
| Orçamento | Opções excedem limite do perfil | Erro legível apontando recurso e limite; nunca descartar silenciosamente |
| Nomes duplicados | OVERDRIVE nas linhas539/1584 | Dois IDs e proveniências distintos |
| Rank especial | Registro com rank Art | Categoria preservada; não convertido em S nem removido |
| Fase sem CP zero | Solo Pack cruza gate com CP1 | Não ganha automaticamente30% CP |
| Gate duplo | Dano atravessa60% e30% | Usar decisão explícita; na ausência, rascunho exige revisão |
| Chefes incompatíveis | Transformação + Domain | Erro de elegibilidade |
| Role | Solo Pack com Generalist | Opção incompatível, sem apagar escolha em silêncio |
| Encontro simples |4 PCs8 contra4 Standards8, sem mods | TEL32/REL8, Moderate |
| Opcional desativado | Injury/Hard Mode não selecionados | Não aplicar seus patches, feats, alterações ou condições persistentes |
| Anatomia | Criatura sem cauda | Não sortear Injury Tail |
| Migração de fonte | Técnica homônima com descrição nova | Criar revisão, manter ficha antiga reproduzível |

## 12. Avaliação de equilíbrio

Verificar chance de acerto/save com extremos e empate do perfil, dano esperado por rodada, sobrevivência aproximada, uso de chakra/Tenacity, número de ações negadas, cura total, tempo sem contrajogo e carga de administração para o mestre.

Probabilidade não pode ser inferida apenas de “bônus10 versusDC20” sem decidir sucesso em empate e efeitos de1/20. Resistência, DR, THP, vulnerabilidade, critical, rolagens extras e ataques em área mudam a média. Simulação, se criada, deve cobrir várias composições de grupo e não apenas o PC mais forte.

Avaliação automática pode apontar: boss sem saída prática, cura maior que pressão ofensiva do grupo, combo de controle que impede participação, ação cujo custo torna seu uso impossível, grupo de Minions com número excessivo de rolagens e ficha complexa demais para seu papel. A decisão final de mesa continua sendo contextual.

## 13. Sequência recomendada de desenvolvimento

1. **Editor e catálogo:** busca, fontes, filtros, ficha manual assistida e validações estruturais.
2. **Um perfil completo:** regras numéricas e orçamento escolhidos, com decisões registradas; geração reproduzível de Standard/Minion com kit simples.
3. **Elite/Solo:** Tenacity, fases, ações e regras de participantes.
4. **Freeform:** tabelas, riders revisados e custos/durações explícitos.
5. **Conteúdo nomeado revisado:** ampliar o subconjunto de jutsus/traits habilitados; nenhum compromisso de executar automaticamente toda prosa importada.
6. **Chefes especiais:** transformação, Domain, counters e validação de ciclos.
7. **Módulos opcionais:** cada um com migração e teste de composição.
8. **Simulação e sugestões de balanceamento:** só quando as regras de execução estiverem suficientemente estruturadas.

Cada etapa deve produzir resultado utilizável e explicar suas limitações. O catálogo completo pode estar pesquisável desde o início, enquanto somente o subconjunto revisado fica habilitado para geração estrita.

## 14. Critério de ficha pronta

Uma ficha está pronta quando tem perfil reproduzível, escolhas elegíveis, contas rastreáveis, ações completas, recursos coerentes, tática executável, encontro avaliado e nenhuma lacuna essencial apresentada como regra certa. Caso contenha concessão do mestre, ela deve acompanhar a ficha como exceção visível.

Essa definição permite automatizar com confiança progressiva sem confundir “gerou um texto” com “construiu um NPC correto”.
