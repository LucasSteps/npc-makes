# Guia para outra IA criar NPCs importáveis no Bingo

Contrato conferido no **Bingo 2.2**, em 09/09/2026. Formato de ficha: `schemaVersion: 1`, perfil `mesa-1.0`.

Validação desta edição: o exemplo foi importado pelo botão **Importar**, salvo e reaberto no navegador usando um banco temporário. Foram conferidos os jutsus bilíngues, resumos, traço, notas e recursos calculados. Os dois procedimentos Python, o lote de cópias e as 1.413 referências do índice também foram verificados.

Este documento ensina uma IA a entregar um arquivo `.json` que o mestre possa importar diretamente no criador de NPCs. Trata de **NPCs e adversários do mestre**, não de fichas de jogador. O Markdown é a instrução para a IA; o arquivo importado pela aplicação deve ser JSON.

## 1. O resultado que você deve entregar

Entregue um NPC completo no formato descrito aqui, em português, com configuração válida, narrativa, ações e traços. Use técnicas do catálogo de **Jutsus-Jiraya.pdf**. Não invente IDs, efeitos ou fontes para apresentá-los como conteúdo do livro.

O fluxo para o mestre é:

1. Salvar a resposta da IA em `meu-npc.json`, em UTF-8, contendo apenas o objeto JSON, sem as cercas de código Markdown.
2. Abrir o Bingo, normalmente em `http://127.0.0.1:8765`.
3. Clicar em **Importar JSON**, no topo de qualquer tela, e selecionar o arquivo.
4. O NPC **já é salvo** no banco local. Clicar em **Abrir ficha** para consultá-lo. Depois de editar, usar **Salvar NPC** para guardar as alterações.

Não é preciso clicar em Gerar NPC após importar. Gerar cria outro resultado. Importar novamente o mesmo arquivo cria outra cópia; não atualiza a anterior.

Arquivos que acompanham este guia:

- [Exemplo pronto para importar](exemplos/npc-importacao-ia.json): exatamente a ficha da seção 8.
- [Índice dos 1.413 jutsus para outra IA](documentacao/anexos/indice_jutsus_para_ia.json): IDs reais, nomes, ranks, disciplinas, custos, componentes, palavras-chave e páginas. É um índice de seleção, não o texto completo das regras.
- [Catálogo original completo](documentacao/anexos/jutsus_jiraya.json) e [traduções](documentacao/anexos/jutsus_jiraya_pt.json): consultar quando precisar conferir efeitos e pré-requisitos.

Se este guia for enviado sozinho a uma IA sem acesso aos arquivos ou ao servidor, ela pode usar os IDs verificados na seção 5. Para escolher outras técnicas, envie também os catálogos ou uma ficha exportada pela aplicação. A IA não deve adivinhar um ID a partir do nome.

## 2. O que a importação faz de verdade

| Informação recebida | Comportamento do Bingo |
|---|---|
| `config` | Valida as opções e preenche valores padrão quando faltam |
| `stats` | Desconsidera os números recebidos e recalcula pela configuração |
| `actions` | Importa a lista enviada; não sorteia nem acrescenta automaticamente um kit |
| Ação com `sourceKind: "book"` | Reconstrói a ação pelo `catalogId` real do Jiraya, incluindo português, original, custo, resumo e fonte |
| `traits` | Importa os textos enviados; não resolve um ID de traço para completar seu conteúdo |
| `combat` ausente ou `{}` | Inicia HP, chakra e Tenacity nas reservas máximas calculadas |
| `combat` preenchido | Preserva valores válidos dentro dos limites calculados |
| Nome, história, notas e campanha | Preserva o conteúdo recebido, respeitando limites de texto |
| `id` de uma ficha importada | Descarta o ID externo e cria uma cópia com novo ID local |

Uma descrição como “ninja nível 8, com Bola de Fogo” não é um arquivo de importação. Somente `{"config": {...}}` também não é uma ficha: isso seria parte de um pedido de geração pela API.

**Importar não executa todos os pré-requisitos de Naruto 5e.** Um jutsu conhecido pode ser importado como escolha manual mesmo que seu rank, natureza ou equipamento não combine com o NPC. Cabe a quem monta a ficha verificar essa coerência; aceitação do JSON não certifica legalidade nem equilíbrio do personagem.

## 3. Estrutura da ficha

As chaves técnicas ficam exatamente como neste documento, inclusive as escritas em inglês. Escreva os valores narrativos em português.

| Campo no objeto principal | Tipo e orientação |
|---|---|
| `schemaVersion` | Número inteiro `1` |
| `profile` | Texto exato `"mesa-1.0"` — não usar `"2.2"` |
| `name` | Nome não vazio, até 90 caracteres |
| `config` | Objeto com as escolhas descritas na seção 4; envie explicitamente para evitar defaults inesperados |
| `actions` | Lista de objetos de ação; obrigatória, inclusive se vazia; máximo 150 |
| `traits` | Lista de objetos de traço; obrigatória, inclusive se vazia; máximo 150 |
| `seed` | Texto de até 100 caracteres; ex.: `"IA-KAORI-001"`; não reconstrói por si só a narrativa escrita pela IA |
| `title` | Epíteto, título ou forma como o NPC é conhecido |
| `occupation` | Ocupação ou função na história |
| `appearance` | Aparência e detalhes que o mestre consegue descrever |
| `voice` | Maneira de falar e de interpretar |
| `goal` | Objetivo concreto do NPC |
| `bond` | Vínculo com alguém, lugar ou organização |
| `secret` | Informação reservada ao mestre |
| `fear` | Medo, fraqueza narrativa ou preocupação |
| `quote` | Frase que representa sua voz |
| `hook` | Como o NPC entra na aventura |
| `tactics` | Como usa as ações realmente presentes na ficha; não prometer efeitos ausentes |
| `retreat` | Condições para fuga, rendição ou negociação |
| `notes` | Equipamentos, pré-requisitos preparados e outras anotações do mestre |
| `campaign` | Texto com até 90 caracteres; opcional |
| `tags` | **Texto**, até 250 caracteres; use vírgulas para organizar; não enviar array |
| `favorite` | Booleano `true` ou `false`; recomendado `false` |
| `combat` | Opcional; omitir ou usar `{}` para iniciar com recursos completos |
| `stats` | Pode ser omitido; o servidor calcula. Não use para impor HP, CA ou CDs próprios |

Os 13 campos narrativos de `title` a `notes` na tabela aceitam até 12.000 caracteres **cada**. Recomenda-se preencher todos, mesmo com `""`, para que uma IA forneça uma ficha consistente. Os campos indispensáveis para o validador são `schemaVersion`, `profile`, `name`, `actions` e `traits`; a configuração explícita é indispensável para obter o personagem pretendido.

Não é necessário enviar `id`, `createdAt`, `updatedAt`, `jutsuSelection`, `identitySeed` ou `reviewNotes`. Em especial, não invente estatísticas de sorteio em `jutsuSelection` para um kit escolhido manualmente.

### Recursos atuais de combate

Para uma ficha nova, prefira `"combat": {}`. Se quiser representar um NPC já ferido ou com recursos gastos, os campos são:

| Campo | Faixa |
|---|---|
| `hp` | 0 até os HP máximos recalculados |
| `cp` | 0 até o chakra máximo recalculado |
| `tenacity` | 0 até a Tenacity máxima recalculada |
| `tempHp` | 0 a 100.000 |
| `round` | 1 a 9.999 |
| `phase` | 1 a 3 |
| `conditions` | Lista de textos; conserva os primeiros 30, limitados a 60 caracteres cada |
| `log` | Lista de textos; conserva os primeiros 40, limitados a 300 caracteres cada |

Valores numéricos fora da faixa são rejeitados. Campos numéricos omitidos recebem o padrão. Para alterar o máximo de HP, mude as entradas válidas de `config`, não `combat.hp` nem `stats.hp`.

## 4. Configuração: opções exatas

| Chave em `config` | Valores aceitos e significado |
|---|---|
| `profile` | `"mesa-1.0"` |
| `name` | Mesmo nome do objeto principal; até 90 caracteres |
| `kind` | `"combat"` para shinobi/adversário; `"story"` para NPC narrativo |
| `level` | Inteiro de 1 a 30 |
| `rank` | `"D"`, `"C"`, `"B"`, `"A"`, `"S"` ou `"Auto"` |
| `class` | `"Minion"`, `"Standard"`, `"Elite"`, `"Solo"` |
| `role` | `"Striker"`, `"Defender"`, `"Lurker"`, `"Controller"`, `"Supporter"`; para classe Solo o servidor resolve para `"Solo"` |
| `clan` | Um dos valores da lista abaixo |
| `faction` | Um dos valores da lista abaixo; use o código, não a tradução mostrada na interface |
| `element` | `"Fogo"`, `"Água"`, `"Vento"`, `"Terra"`, `"Raio"`, `"Não elemental"` ou `"Auto"` |
| `armor` | `"Leve"`, `"Média"` ou `"Pesada"` |
| `attitude` | `"Hostil"`, `"Aliado"` ou `"Neutro"` |
| `players` | Inteiro de 1 a 10; tamanho do grupo usado pelo perfil, especialmente pelos chefes Solo |
| `complexity` | Inteiro 1, 2 ou 3; controla a geração, não restringe a lista manual recebida |
| `iconic` | Booleano; `true` aplica os bônus Iconic previstos no perfil |
| `attributes` | Opcional; seis **modificadores base**, não valores de atributo; veja abaixo |
| `jutsuSource` | Use `"jiraya"` para técnicas do PDF; `"freeform"` é o modo personalizado do projeto |
| `jutsuStyle` | `"Auto"`, `"Ninjutsu"`, `"Genjutsu"`, `"Taijutsu"` ou `"Bukijutsu"` |
| `jutsuCount` | Inteiro 0 a 12; **0 significa quantidade automática**, não ausência de jutsus |
| `jutsuMedical` | Booleano: incluir candidatos Medical na geração |
| `jutsuSealing` | Booleano: incluir candidatos Fuinjutsu |
| `jutsuWeapons` | Booleano: incluir técnicas que exigem arma |
| `jutsuTools` | Booleano: incluir ferramentas ninja ou selos, componentes NT/CS |
| `jutsuAdvanced` | Booleano: incluir Kinjutsu, Combo, Combination, Finisher ou Chain |

Mínimos de classe: Minion e Standard a partir do nível 1, Elite a partir do 3, Solo a partir do 5. Funções: Striker = Ofensivo; Defender = Defensor; Lurker = Infiltrador; Controller = Controlador; Supporter = Suporte. O JSON usa os códigos em inglês.

`rank: "Auto"` resulta em D nos níveis 1–4, C em 5–8, B em 9–12, A em 13–16 e S em 17–30. Prefira rank e natureza explícitos para uma ficha já pronta. As opções `Aleatório` para clã/função e `Aleatória` para afiliação existem no motor, mas não são necessárias quando a IA já decidiu quem é o personagem.

**Sempre envie `jutsuSource: "jiraya"`.** A importação trata fichas antigas que omitem essa chave como freeform. Configurar a fonte ou a quantidade não preenche `actions`: coloque os jutsus na lista.

### Clãs e tipos válidos

Copie exatamente um dos valores:

```text
Aburame
Akimichi
Fuma
Hatake
Hebi
Hoshigaki
Hyuga
Inuzuka
Kaguya
Kurama
Kuru
Nara
Non_Clan
Ryu
Sarutobi
Tsuchigumo
Uchiha
Uzumaki
Yamanaka
Yuki
Bakuton
Futton
Hozuki
Jiton
Namikaze
Ranton
Senju
Shakuton
Shikigami
Yoton
Demon
Beast
Construct
Plant
Undead
Monstrosity
Sage Creature
Mutant
Aberration
Shoton
Otsutsuki
Jugo
Chinoike
Fushin
Genwa
Hanami
Hoshi
Iburi
Keton
Konjiki
Shi Hou
Synthetic Human
Vesper
Yamada T7
Cerealian T7
Gansuringa T7
Hakaiton T7
Kageyama T7
Kato T7
Kozu T7
Polendina T7
Mugen T7
Ninneko T7
Synthetic Human T7
Ouyoku T7
Shinigami T7
Tayuya T7
Variant Senju T7
Wukong, Low Class T7
```

`Non_Clan` significa sem clã. Um nome pessoal, uma família criada pela mesa ou uma tradução livre não é um código de clã. Se necessário, use `Non_Clan` e explique a origem em `notes`. Clã e afiliação não concedem automaticamente todos os poderes de seus suplementos.

### Afiliações válidas

```text
Leaf Shinobi
Sand Shinobi
Earth Shinobi
Cloud Shinobi
Mist Shinobi
Grass Shinobi
Sound Shinobi
Waterfall Shinobi
Rain Shinobi
Snow Shinobi
Iron Samurai
Sky Shinobi
Jashin Follower
Silent Shinobi
Akatsuki Subordinate
Kara Subordinate
Cultist
Star Shinobi
Wolf Shinobi
Key Shinobi
Moon Shinobi
Factionless
Bandit
Puppet Tool
```

Exemplos: Vila da Folha = `Leaf Shinobi`; Vila da Areia = `Sand Shinobi`; Vila da Névoa = `Mist Shinobi`; sem afiliação = `Factionless`; bandido = `Bandit`.

### Atributos manuais

O padrão recomendado é **omitir `attributes`**: a aplicação distribui os modificadores por nível e função. Para personalização consciente, envie os seis:

```json
{"str": 1, "dex": 3, "con": 2, "int": 4, "wis": 2, "cha": 0}
```

Esse objeto é o valor de `config.attributes`, não uma ficha completa. Os valores são modificadores inteiros entre −5 e +15. `str` = FOR, `dex` = DES, `con` = CON, `int` = INT, `wis` = SAB, `cha` = CAR. Não envie `18` esperando representar Inteligência 18. Iconic aplica depois seu próprio bônus ao modificador prioritário: não some esse bônus antes.

## 5. Como incluir jutsus reais sem reescrever o livro

Para cada técnica escolhida, coloque um objeto como este em `actions`:

```json
{
  "catalogId": "jiraya-0360",
  "sourceKind": "book",
  "review": "manual",
  "name": "Liberação de Fogo: Bola de Fogo",
  "description": "Carregar o texto canônico do catálogo Jiraya."
}
```

Esse objeto é uma **ação**, não uma ficha completa. `name` e `description` precisam existir e ser textos porque a estrutura é validada antes da consulta ao catálogo. Na importação, o Bingo substitui esses campos pelo conteúdo local e acrescenta os demais dados. Não é preciso transcrever o PDF para produzir um JSON válido.

`catalogId` é o identificador do catálogo; `sourceKind: "book"` ativa a reconstrução. Só usar `id: "jiraya-0360"` ou escrever “Fonte: Jiraya” na descrição não faz isso. IDs desconhecidos são rejeitados.

Para escolhas da IA, use `review: "manual"`. A técnica continua sendo do livro; “manual” indica quem a escolheu e ajuda a preservá-la em futuros recálculos. O aplicativo atribui o `id` da ação ao ID canônico da técnica. Não repita a mesma técnica na lista.

### IDs conferidos para uso sem outro arquivo

| catalogId | Nome em português / original | Rank · disciplina | Custo do livro | Componentes · PDF |
|---|---|---|---|---|
| `jiraya-0001` | Mãos de Chakra / Chakra Hands | E · Ninjutsu | 1 Chakra | CM · 4 |
| `jiraya-0027` | Deslocamento Instantâneo / Body Flicker | D · Ninjutsu | 3 Chakra | HS, M · 8 |
| `jiraya-0055` | Liberação Médica: Elixir de Cura / Medical Release: Healing Elixir | D · Ninjutsu | 5 Chakra | HS, CM, NT (Medical Kit, 1 Charge) · 14 |
| `jiraya-0084` | Tentáculos de Chakra / Chakra Tentacles | C · Ninjutsu | 9 Chakra | HS, CM · 20 |
| `jiraya-0117` | Rasengan / Rasengan | C · Ninjutsu | 8 Chakra | CM · 26 |
| `jiraya-0360` | Liberação de Fogo: Bola de Fogo / Fire Release: Fireball | D · Ninjutsu | 5 Chakra | HS, CM · 86 |
| `jiraya-0361` | Liberação de Fogo: Projétil de Chamas / Fire Release: Flame Bolt | D · Ninjutsu | 4 Chakra | HS, CM · 86 |
| `jiraya-0584` | Lasca Mental / Mind Sliver | E · Genjutsu | 1 Chakra | HS, CM · 160 |
| `jiraya-0592` | Perdição / Bane | D · Genjutsu | 5 Chakra | HS, CM · 162 |
| `jiraya-0858` | Golpe da Palma do Dragão / Dragon Palm Strike | D · Taijutsu | 5 Chakra | M · 225 |
| `jiraya-0875` | Chute da Folha / Leaf Kick | D · Taijutsu | 4 Chakra | M · 228 |
| `jiraya-1163` | Bloqueio Brutal / Brutal Block | C · Bukijutsu | 8 Chakra | W (Any Power), M · 288 |

São referências para seleção, não uma lista de técnicas que todo NPC deveria receber. Elixir de Cura exige também um kit médico e uma carga; registre o equipamento em `notes`. Bloqueio Brutal exige arma. Elementos, alvos, ativação, concentração e demais condições devem ser conferidos no texto carregado.

Para escolher entre todas as técnicas, consulte `indice_jutsus_para_ia.json`, o catálogo original ou `/api/catalog`. **Não crie IDs sequenciais por suposição.** O índice não substitui a leitura das regras para avaliar combos e requisitos especiais.

### Compatibilidade com o perfil de geração

Use como referência de construção o menor entre o rank do NPC e o teto por classe/nível:

| Classe | D | C | B | A | S |
|---|---:|---:|---:|---:|---:|
| Standard | 1 | 5 | 9 | 13 | 17 |
| Elite/Solo | Antes de C, respeitado o nível mínimo da classe | 3 | 7 | 11 | 15 |
| Minion | 1 | 11 | Não usado | Não usado | Não usado |

Técnicas E existem no catálogo, embora E não seja um rank de NPC. O sorteio de Minion usa no máximo um jutsu D/C. Na ficha, um jutsu D/C com custo simples recebe a indicação de uso gratuito do perfil do lacaio; isso não significa usos ilimitados por turno nem torna gratuita uma técnica de custo especial.

No sorteio, natureza elemental deve corresponder à técnica. Medical, Fuinjutsu, armas, ferramentas e técnicas avançadas dependem das opções da configuração. Custos especiais e conjuração demorada ficam para escolha manual. Para escolhas manuais, mantenha esses requisitos coerentes mesmo que o importador não os bloqueie.

Quantidade automática para outros adversários: 3, 5 ou 7 jutsus conforme complexidade 1, 2 ou 3, além do ataque básico. Essas quantidades são escolhas do projeto. Uma lista importada é a lista explícita que a IA enviou.

### Português, original, resumo e rolagens

Jutsus canônicos recebem automaticamente nome/descrição em português, original em inglês abaixo e resumo ao lado do custo. Exemplo: `5 CP · 4d6+4 - REF`. REF corresponde a Destreza; não é um sétimo atributo.

Não envie `damage: "4d6"`, `dc` ou um resumo próprio para tentar substituir as regras de um jutsu marcado como `book`: esses campos são reconstruídos. As ações do livro não ganham uma rolagem automática de dano só porque o resumo mostra dados. Ataques, resistências, cura, condições, upcast e custos especiais são resolvidos pelo mestre.

A tradução é assistida, com revisão pontual. O texto original e o PDF continuam sendo as referências para conferir uma ambiguidade.

## 6. Ataques básicos e ações personalizadas

O ataque básico do adversário é uma ação do perfil Mesa 1.0, não um jutsu nomeado do Jiraya. O exemplo completo inclui o ataque gerado pelo motor para **aquela configuração específica**. Seus números não servem como tabela universal.

Se houver acesso ao motor, gere o ataque pela API ou reutilize uma exportação do mesmo nível, classe e configuração. Se a IA não puder conferir o dano ou o bônus corretos, pode montar uma ficha com os jutsus canônicos e acrescentar o ataque básico posteriormente pelo criador. Não invente números para preencher campos.

Uma ação realmente personalizada pela mesa usa `sourceKind: "custom"` e `review: "manual"`. Exemplo independente:

```json
{
  "id": "mesa-sinal-de-retirada",
  "name": "Sinal de retirada",
  "type": "Recurso narrativo",
  "activation": "Conforme a cena",
  "range": "Aliados que consigam ouvir",
  "cost": null,
  "damage": null,
  "attack": null,
  "dc": null,
  "description": "Emite o sinal combinado para os aliados abandonarem a posição. Não concede bônus nem movimento adicional.",
  "source": "Criação da mesa",
  "sourceKind": "custom",
  "review": "manual"
}
```

Se houver autorização para criar uma técnica caseira, explicite custo, gatilhos, alvos, alcance, duração, dano e resistência sem atribuí-la a um livro. Para números desconhecidos, use `null` ou omita o campo; não use textos como `"+8"` em `attack` nem `"5 CP"` em `cost`.

Campos numéricos de ações/traços: `attack` de −100 a 100.000; `dc`, `cost`, `attacks` e `sourcePage` de 0 a 100.000, todos inteiros. O limite técnico não é uma sugestão de equilíbrio. Nomes de recursos têm até 250 caracteres; descrições até 100.000. IDs de ações personalizados devem ser textos únicos na ficha.

Expressões de rolagem simples usam `damage`, por exemplo `"2d6+3"`, sem incluir o tipo de dano no mesmo campo. Só preencha se a mesa definiu essa mecânica. Resumos canônicos como `quickSummary` e rótulos de tradução devem ser omitidos de ações inventadas ou alteradas.

## 7. Traços

Traços entram em `traits`, com nome e descrição completos. O importador **não completa um traço somente pelo ID**. Para um traço publicado, copie o conteúdo conferido de uma exportação ou da fonte, preserve a referência e inclua `originalName`/`originalDescription` quando houver tradução.

Use `review: "manual"` para traços escolhidos pela IA que devem ser preservados em recálculos. Isso não aplica automaticamente o efeito: bônus de traços, auras e condições são resolvidos na mesa. Um traço criado pela IA deve declarar `source: "Criação da mesa"`, sem inventar página ou original em inglês.

O exemplo da seção 8 inclui **Distração**, conferido em `pack1-trait-095`, Pack 1, PDF 26. O texto é enviado inteiro, ao contrário das referências compactas de jutsus.

Para outras opções, consulte `documentacao/anexos/traits_pack1.json` (150 traços), `traits_planilha.json` (899 registros de pesquisa) ou o catálogo do aplicativo. A seleção automática usa 117 traços com apresentação revisada (todos os C, B, A e S do Pack 1, exceto o 142), respeitando função e preenchendo primeiro com o rank máximo do NPC (revisão de 18/10/2026). Não presuma que todos os traços da pesquisa estejam automatizados.

## 8. Exemplo completo, pronto para importar

O arquivo abaixo cria **Kaori Uchiha**, adversária Standard de nível 8, com quatro jutsus reais e o traço Distração. O ataque básico foi obtido do motor para esta configuração; os jutsus serão completados pelo catálogo na importação. `stats` foi omitido e `combat` está vazio para o servidor calcular e inicializar os recursos.

Salve o conteúdo da cerca abaixo como `npc-importacao-ia.json`, sem incluir a linha de abertura ou fechamento da cerca.

<!-- EXEMPLO_NPC_INICIO -->
```json
{
  "schemaVersion": 1,
  "profile": "mesa-1.0",
  "seed": "IA-KAORI-001",
  "config": {
    "profile": "mesa-1.0",
    "level": 8,
    "rank": "C",
    "class": "Standard",
    "role": "Controller",
    "clan": "Uchiha",
    "faction": "Leaf Shinobi",
    "element": "Fogo",
    "armor": "Leve",
    "attitude": "Neutro",
    "kind": "combat",
    "players": 4,
    "complexity": 2,
    "name": "Kaori Uchiha",
    "iconic": false,
    "jutsuSource": "jiraya",
    "jutsuStyle": "Ninjutsu",
    "jutsuCount": 4,
    "jutsuMedical": false,
    "jutsuSealing": false,
    "jutsuWeapons": false,
    "jutsuTools": false,
    "jutsuAdvanced": false
  },
  "name": "Kaori Uchiha",
  "title": "A vigia das brasas",
  "occupation": "Investigadora do posto de fronteira",
  "appearance": "Capa cinza, cabelos presos e marcas de fuligem nas luvas. Carrega um caderno impermeável.",
  "voice": "Fala baixo e pede detalhes concretos antes de aceitar uma explicação. Conta devagar até três quando perde a paciência.",
  "goal": "Recuperar os registros roubados de uma missão antes que sejam usados para provocar um conflito entre vilas.",
  "bond": "Deve a vida à curandeira do posto e protege sua identidade durante a investigação.",
  "secret": "Encontrou provas de que o roubo foi ordenado por alguém da própria cadeia de comando.",
  "fear": "Acusar a pessoa errada e condenar outra equipe a uma missão sem volta.",
  "quote": "Uma história bem contada ainda precisa deixar pegadas.",
  "hook": "Intercepta o grupo na travessia do rio: um dos selos que transportam coincide com o documento roubado.",
  "tactics": "Tenta esclarecer o mal-entendido antes de lutar. No confronto, usa Deslocamento Instantâneo conforme suas restrições para reposicionar-se, Tentáculos de Chakra para controlar uma passagem e Projétil de Chamas contra um alvo exposto. Só usa Bola de Fogo quando a área não atingir aliados ou civis. Aplica Distração quando um alvo falha na resistência contra seu jutsu.",
  "retreat": "Oferece uma trégua se alguém apresentar prova verificável. Recua se ficar sem apoio e abaixo de um terço dos HP máximos.",
  "notes": "NPC fictícia da mesa. A escolha do clã Uchiha não concede automaticamente Sharingan nem outras habilidades de clã. Conferir selos manuais, moldagem de chakra, mobilidade, alcance e concentração nos textos das técnicas. As escolhas de jutsus são manuais.",
  "campaign": "Fronteira das Cinzas",
  "tags": "investigação, fronteira, negociável",
  "favorite": false,
  "combat": {},
  "actions": [
    {
      "id": "strike",
      "name": "Ataque básico (perfil do adversário)",
      "type": "Strike",
      "rank": null,
      "activation": "Ação",
      "cost": 0,
      "range": "60 pés",
      "damage": "1d10+2",
      "damageType": "Cortante",
      "attacks": 2,
      "attack": 8,
      "dc": null,
      "description": "Faça 2 ataque(s), cada um causando 1d10+2 de dano cortante. Sem rider. Os dados são por acerto; não multiplique novamente.",
      "source": "Pack 1, PDF 7 • Freeform Strike",
      "sourcePage": 7,
      "review": "profile",
      "sourceKind": "basic",
      "sourceId": "pack"
    },
    {
      "catalogId": "jiraya-0027",
      "sourceKind": "book",
      "review": "manual",
      "name": "Deslocamento Instantâneo",
      "description": "Carregar o texto canônico do catálogo Jiraya."
    },
    {
      "catalogId": "jiraya-0084",
      "sourceKind": "book",
      "review": "manual",
      "name": "Tentáculos de Chakra",
      "description": "Carregar o texto canônico do catálogo Jiraya."
    },
    {
      "catalogId": "jiraya-0360",
      "sourceKind": "book",
      "review": "manual",
      "name": "Liberação de Fogo: Bola de Fogo",
      "description": "Carregar o texto canônico do catálogo Jiraya."
    },
    {
      "catalogId": "jiraya-0361",
      "sourceKind": "book",
      "review": "manual",
      "name": "Liberação de Fogo: Projétil de Chamas",
      "description": "Carregar o texto canônico do catálogo Jiraya."
    }
  ],
  "traits": [
    {
      "id": "pack1-trait-095",
      "name": "Distração",
      "originalName": "DISTRACTION",
      "rank": "D",
      "role": "Controller",
      "description": "Uma criatura que falha no save contra seu jutsu sofre −1d4 nos ataques que fizer no próximo turno dela.",
      "originalDescription": "When a creature fails a saving throw against a Jutsu this \nAdversary casts, attacks that creature makes on their next \nturn suffer a 1d4 penalty.",
      "source": "Pack 1, PDF 26",
      "sourceId": "pack",
      "sourcePage": 26,
      "review": "manual"
    }
  ]
}
```
<!-- EXEMPLO_NPC_FIM -->

O mesmo JSON está em [exemplos/npc-importacao-ia.json](exemplos/npc-importacao-ia.json). Esta ficha é uma criação narrativa fictícia da mesa; seu nome e história não afirmam representar uma personagem oficial. As técnicas apontam para o catálogo real.

## 9. Vários NPCs e encontros

Para importar vários NPCs de uma vez, use um objeto com a chave `npcs`, cujo valor é uma lista de **fichas completas** no formato da seção 8. Não envie um array solto como raiz do arquivo.

Limites atuais: até 1.000 registros por importação e **12.000.000 bytes** por arquivo/requisição. Um lote é validado antes da gravação; se uma ficha for inválida, corrija o arquivo e importe novamente.

Um encontro usa outro objeto: `entity: "encounter"`, `schemaVersion: 1`, `profile: "encontro-kage-1.0"`, `name`, `seed`, `config`, `npcs`, `objective`, `terrain`, `twist` e `notes`. Pode incluir campanha e tags. A lista `npcs` contém de 1 a 24 fichas completas de NPC. `config.party` contém de 1 a 10 objetos com nome e nível; cada NPC deve ter `config.players` igual ao tamanho desse grupo.

A análise do encontro é recalculada ao importar. A dificuldade pedida é `very_easy`, `easy`, `moderate`, `hard` ou `deadly`; a dificuldade efetiva depende da composição. Para produzir encontros, prefira uma exportação existente ou `/api/encounter/generate`, que monta a configuração completa. Consulte [PERFIL_ENCONTROS.md](criador/PERFIL_ENCONTROS.md). Não troque o perfil de uma ficha individual pelo perfil do encontro.

Importar um encontro salva o conjunto no arquivo de encontros; não publica automaticamente cada membro como NPC independente. Um backup com `npcs` e `encounters` permite guardar ambos explicitamente. Um modelo de geração não é uma ficha pronta: o usuário pediu um NPC importável, portanto não entregue somente um modelo.

## 10. Quando a outra IA tiver acesso ao projeto ou à API

A forma mais confiável de obter ataques básicos, números e traços dependentes do nível é criar uma base com o motor e então editar a narrativa e escolher os jutsus. Gerar uma base **não salva** no arquivo; salvar/importar é uma operação distinta.

| Operação | Uso |
|---|---|
| `GET /api/health` | Conferir a versão em execução |
| `GET /api/meta` | Consultar códigos válidos e opções atuais |
| `POST /api/generate` | Enviar `{seed, config}` e receber uma ficha completa, sem gravar |
| `GET /api/catalog?kind=jutsu&q=Fireball` | Buscar jutsus; cada página tem 24 registros; usar `page=2` etc. conforme `pages` |
| `GET /api/catalog?kind=trait` | Consultar traços Pack 1; `kind=legacy` consulta a planilha |
| `POST /api/jutsu/action` | Enviar `{npc, id}` e receber `{action, warnings}`; ainda é preciso colocar `action` na lista do NPC |
| `POST /api/import` | Receber a ficha ou conjunto, validar e salvar cópias; retorna as quantidades importadas |
| `POST /api/npcs` | Salvar uma ficha; cria se não houver `id`, atualiza se houver ID local válido |
| `POST /api/encounter/generate` | Gerar um encontro a partir de `{seed, config}`, sem salvar |

Essas rotas são locais. `127.0.0.1` dentro de outra IA ou de outro computador não aponta para o computador do mestre. Se não houver acesso ao servidor ou aos arquivos, entregue o JSON para o mestre importar pela interface.

Exemplo de geração local em Python, executado na pasta do projeto. Usa somente o motor já instalado, prepara um arquivo e não grava no banco:

```python
import json
from pathlib import Path
from criador import engine
from criador.server import validate_npc

npc = engine.generate({
    "seed": "IA-NPC-001",
    "config": {
        "name": "Kaori Uchiha",
        "level": 8,
        "class": "Standard",
        "role": "Controller",
        "clan": "Uchiha",
        "faction": "Leaf Shinobi",
        "element": "Fogo",
        "jutsuSource": "jiraya",
        "jutsuStyle": "Ninjutsu",
        "jutsuCount": 4
    }
})
npc["goal"] = "Recuperar os registros roubados do posto de fronteira."
npc["notes"] = "Preparada para uma cena de negociação ou confronto."

# Troca somente os jutsus sorteados por escolhas explícitas.
npc["actions"] = [a for a in npc["actions"] if a.get("sourceKind") != "book"]
for catalog_id in ["jiraya-0027", "jiraya-0084", "jiraya-0360", "jiraya-0361"]:
    result = engine.add_jutsu({"npc": npc, "id": catalog_id})
    if result["warnings"]:
        raise ValueError(result["warnings"])
    npc["actions"].append(result["action"])
npc.pop("jutsuSelection", None)  # O kit agora foi escolhido manualmente.

# Ajuste a tática para as técnicas realmente escolhidas.
npc["tactics"] = "Usa mobilidade para manter distância e evita lançar fogo perto de aliados."
ready = validate_npc(npc)
Path("meu-npc.json").write_text(
    json.dumps(ready, ensure_ascii=False, indent=2), encoding="utf-8"
)
```

Para conferir um JSON sem gravar fichas, execute na pasta do projeto:

```python
import json
import tempfile
from pathlib import Path
from criador.server import Store

payload = json.loads(Path("meu-npc.json").read_text(encoding="utf-8"))
with tempfile.TemporaryDirectory() as temporary:
    print(Store(temporary).import_bundle(payload))
```

Esse teste usa um banco temporário que é descartado. Não aponte para `dados` quando a intenção for apenas validar. Para validar a apresentação, confira também a ficha importada na interface.

## 11. Edição e recálculo depois de importar

Importar e abrir a ficha preserva o kit enviado. **Aplicar ajustes à ficha atual** chama o motor de geração novamente: refaz o kit automático, preserva ações/traços com `review: "manual"`, substitui duplicatas por ID e restaura as reservas de combate.

Consequências práticas:

- Um jutsu escolhido manualmente pode sobreviver ao recálculo e coexistir com novos jutsus automáticos. `review: "manual"` não congela a lista inteira.
- Um ataque básico com `review: "profile"` é substituído pelo ataque do novo perfil ao recalcular.
- Uma ação caseira ou um traço manual mantém seu texto e seus números; uma CD escrita na descrição não se atualiza sozinha com o nível.
- Alterar apenas `config.level` em um JSON e importá-lo recalcula `stats`, mas não reconstrói ataques básicos ou traços já escritos. Para mudar o nível de uma base pronta, use o motor e confira os recursos manuais.
- Salvar e importar não geram novamente a história a partir da semente. A narrativa explícita no JSON é o que deve ser preservado.

## 12. Checklist da IA antes de entregar

1. A raiz é um objeto JSON; para lote, um objeto com `npcs`.
2. O arquivo usa `schemaVersion: 1` e `profile: "mesa-1.0"` para cada NPC.
3. O nome está preenchido, também em `config.name`, e os códigos de clã/afiliação/função são válidos.
4. Nível, classe e rank são coerentes; `jutsuSource` está explícito.
5. `actions` e `traits` são listas de objetos com `name` e `description` em texto.
6. Cada jutsu do livro usa um `catalogId` realmente consultado e `sourceKind: "book"`; a seleção está marcada como manual.
7. Não há técnica inventada com selo de livro, ID suposto ou repetição do mesmo jutsu.
8. Equipamentos e requisitos especiais foram considerados; a tática corresponde às ações presentes.
9. Atributos, se enviados, são modificadores base; `stats` não tenta impor números ao servidor.
10. Campos opcionais numéricos desconhecidos foram omitidos ou usam `null` onde permitido; uma ficha nova usa `combat: {}` ou o omite.
11. Textos personalizados e escolhas que devem sobreviver ao recálculo estão identificados como manuais.
12. O JSON não contém comentários, vírgulas finais, `undefined`, `NaN`, placeholders, reticências estruturais nem cercas Markdown dentro do arquivo.
13. Se havia acesso ao projeto, a importação foi testada em banco temporário. Se não havia, não alegue ter executado esse teste.

## 13. Prompt pronto para enviar a outra IA

Copie o texto abaixo e anexe este guia. Se quiser todas as opções de jutsus, envie também o índice e o catálogo completo; uma ficha exportada pode servir como base mecânica.

```text
Você vai criar NPCs para o mestre na aplicação Bingo 2.2, perfil Mesa 1.0.
Leia o guia anexo e siga exatamente o contrato de importação.

Entregue um arquivo .json pronto para Importar JSON (no topo da tela). A importação
já salva uma cópia; não entregue somente uma descrição narrativa, um
Markdown, uma solicitação de API ou um modelo de geração.

Escreva a narrativa em português. Use os códigos de configuração exatamente
como estão no guia. O NPC deve ter objetivo, aparência, voz, vínculo,
segredo, medo, gancho, tática, retirada e notas úteis ao mestre.

Use schemaVersion 1, profile "mesa-1.0" e jutsuSource "jiraya". Inclua
actions e traits. Para jutsus, use somente catalogId consultado, com
sourceKind "book", review "manual", name e description em texto; o Bingo
completará o conteúdo pelo catálogo local. Não invente IDs, regras ou fontes.

Se não tiver o catálogo, limite-se aos IDs verificados no guia e indique
qualquer limitação real antes da entrega. Não atribua poderes automáticos
ao clã. Não preencha números que não puder conferir. Não confunda
modificadores de atributo com valores de atributo.

O servidor recalcula stats a partir de config. Para uma ficha nova, use
combat {}. Se partir de uma exportação e mudar a configuração mecânica,
use o motor para atualizar o ataque básico e confira os recursos manuais.

Se tiver acesso ao projeto, valide a importação em banco temporário antes
de entregar. Se não tiver, não afirme ter testado. Entregue JSON válido,
sem comentários nem placeholders; criações caseiras somente se eu pedir,
sempre identificadas como criação da mesa.

Crie o NPC com este conceito:
[descreva nome ou conceito, nível, classe, função, clã, afiliação, natureza,
atitude, número de jogadores, papel na campanha e restrições desejadas].
Se faltarem escolhas opcionais, adote opções coerentes e explicite-as no
JSON. Não substitua o pedido de NPC por uma ficha de jogador.
```

## 14. Referências da implementação

- [Validação e gravação](criador/server.py): `validate_npc`, `validate_encounter`, `Store.import_bundle` e `Store.import_data`.
- [Configuração, geração e recálculo](criador/engine.py): `normalize`, `generate`, `recalculate`, `stats` e `add_jutsu`.
- [Jutsus canônicos](criador/jutsus.py): `canonicalize`, `to_action` e filtros de seleção.
- [Importação pela interface](criador/web/app.js): evento do campo `import-file`.
- [Regras numéricas do perfil](criador/PERFIL_MESA_1.md) e [fontes, tradução e limites dos jutsus](criador/JUTSUS_JIRAYA.md).

O perfil Mesa 1.0 combina fontes e decisões documentadas do projeto. Este guia descreve o que a aplicação aceita e faz, sem apresentar essa composição como uma edição oficial única de Naruto 5e. Em versões futuras, confira a implementação e `/api/meta` antes de reutilizar códigos ou assumir novos comportamentos.
