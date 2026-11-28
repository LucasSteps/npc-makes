# Jutsus do Jiraya — catálogo e uso no criador

Desde Bingo 2.1, **Jutsus-Jiraya.pdf é a fonte padrão dos jutsus de novos NPCs, lotes e encontros**. O método numérico de adversários continua Mesa 1.0. A escolha de jutsus tem configuração própria, `jutsuSource`, para preservar fichas anteriores.

## O que estava errado na apresentação

“Impacto de brasas”, “Círculo de marés”, “Guarda de chakra” e nomes semelhantes eram modelos freeform criados pelo projeto com as tabelas do Pack 1. Não eram técnicas identificadas no Jiraya. Agora esse método exige a opção **Freeform · criação personalizada da mesa**, e suas ações recebem um aviso explícito. O ataque básico é identificado como ação do perfil do adversário, separado dos jutsus nomeados.

## Cobertura e rastreabilidade

| Disciplina | Jutsus |
|---|---:|
| Ninjutsu | 574 |
| Genjutsu | 269 |
| Taijutsu | 175 |
| Bukijutsu | 395 |
| Total | **1.413** |

Ranks: E 31, D 469, C 357, B 273, A 183, S 100. Foram identificados 1.413 cabeçalhos `Classification:` nas 341 páginas e produzido um registro para cada um. Os campos obrigatórios têm conteúdo; não há nomes duplicados no catálogo. Isto verifica a estrutura da extração, não certifica que cada regra do material seja inequívoca ou esteja automatizada.

Cada registro preserva nome, disciplina, rank, ativação, alcance, duração, componentes, custo original, keywords, descrição, upcast e texto original completo da técnica. Desde Bingo 2.2, a interface mostra nome, descrição, upcast, ativação, alcance, duração e custo em português. **Consultar texto original**, abaixo do efeito, abre o nome e texto em inglês extraídos do PDF. Nomes, custos e dano não são substituídos por valores das tabelas freeform.

- Fonte: [Jutsus-Jiraya.pdf](../Jutsus-Jiraya.pdf).
- Catálogo: [jutsus_jiraya.json](../documentacao/anexos/jutsus_jiraya.json).
- Relatório: [jiraya_validacao.json](../documentacao/anexos/jiraya_validacao.json).
- Extração reproduzível: [catalogar_jiraya.py](../pesquisa/catalogar_jiraya.py); `python -X utf8 pesquisa/catalogar_jiraya.py` (PyMuPDF apenas para pesquisa).
- SHA-256: `57a90f677cdf4eeb03c52ddcaaeaa354f6ba0f3a66f59c852531bbe811c7d4bd`.

A extração segue as duas colunas e os limites tipográficos dos títulos. 1.411 nomes conferem com os marcadores do PDF. `BREATH OF MOON: LOATHSOME` e `BREATH OF MOON: MOONSWATHS` foram extraídos dos títulos das páginas PDF 324 e 325, ausentes dos marcadores.

Alguns rótulos do PDF apresentam inconsistências: Whirlwind Movement (75), Sunbeam (96), Recurve Stance (317), Tendon Shot (319) e Dark Night (326). Foram normalizados apenas os separadores de campos; Sunbeam usa um segundo `Keywords` como início da descrição. O texto original e as observações são preservados. Heavenly Mirror of Hope (111) mantém rank B: os ranks mencionados dentro da descrição não sobrescrevem o cabeçalho.

Os links abrem `/source/jiraya#page=N`, onde N é a **página do arquivo PDF**, não o número impresso. A numeração impressa também fica registrada quando disponível. O catálogo antigo da planilha, com 1.820 entradas, permanece em `documentacao/anexos/jutsus.json` como material de pesquisa; ele não é misturado ao novo catálogo nem usado no sorteio Jiraya.

## Português e resumo de consulta

As 1.413 técnicas têm tradução assistida para português brasileiro. O texto é traduzido localmente, por frases, com o modelo [Helsinki-NLP/opus-mt-tc-big-en-pt](https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-pt), da Universidade de Helsinque, distribuído sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Não há envio do livro a um serviço de tradução. O aplicativo usa apenas o JSON pronto: não precisa instalar nem executar o modelo.

A preparação protege números, expressões de dados, ranks e termos de regras com um glossário. São 10.818 segmentos, 207 revisões de segmentos, 151 [títulos revisados](../documentacao/anexos/jutsus_jiraya_nomes_pt.json) e 12 técnicas com campos revisados integralmente. Isso **não equivale a uma revisão humana integral do livro**: a interface identifica a tradução como assistida e mantém o original acessível para conferir ambiguidades. O vínculo SHA-256 de cada tradução impede que ela seja aplicada a um texto original diferente.

- [Traduções](../documentacao/anexos/jutsus_jiraya_pt.json), [revisões por técnica](../documentacao/anexos/jutsus_jiraya_pt_revisoes.json) e [relatório de cobertura](../documentacao/anexos/jiraya_traducao_validacao.json).
- [Preparação reproduzível](../pesquisa/traduzir_jiraya.py), [revisões por segmento](../pesquisa/fontes/jiraya_traducoes_revisadas.json) e [glossário de títulos](../pesquisa/fontes/jiraya_rotulos_pt.json). O script de pesquisa usa uma instalação isolada de CTranslate2, Transformers e SentencePiece, com o modelo convertido localmente.
- A verificação automatizada compara todos os valores numéricos das descrições e upcasts. As exceções explícitas são o erro tipográfico `f00t` do PDF e repetições de dados em duas notas explicativas revisadas. Frações e passagens detectadas como ambíguas receberam revisão pontual.

O resumo aparece **ao lado do custo**, nas ações do NPC, na consulta do catálogo e nas prévias dos encontros. Também acompanha exportações em Markdown e impressão. Exemplos conferidos no original:

| Técnica | Indicação compacta |
|---|---|
| Liberação de Fogo: Bola de Fogo | `5 CP · 4d6+4 - REF` |
| Liberação de Fogo: Projétil de Chamas | `3d10+3 - Ataque` |
| Liberação Médica: Elixir de Cura | `Cura 4d6+6` |
| Bloqueio Brutal | `Reduz arma + 3d6` |

`REF` significa resistência de **Destreza** no texto de Naruto 5e; não cria outro atributo. As demais siglas são FOR (Força), CON (Constituição), INT (Inteligência), SAB (Sabedoria) e CAR (Carisma). “Ataque + CON”, por exemplo, pode indicar dano por ataque e um efeito adicional com resistência de Constituição.

Os resumos são auxiliares de leitura, calculados apenas sobre o efeito base, sem aproveitar dados do upcast. Efeitos de arma, combos, modificadores, dano recorrente, cura e redução são distinguidos; quando não há uma rolagem simples identificável, aparecem indicações como “Ataque”, “Danos variáveis” ou “Redução de dano”. Há sete resumos revisados diretamente e uma extração conservadora para os demais. A descrição completa continua necessária para alvos, gatilhos e exceções; o resumo não se transforma em rolagem ou execução automática.

## Como a seleção funciona

Os critérios abaixo são decisões de construção do projeto, não uma declaração de todos os pré-requisitos legais de Naruto 5e:

1. A configuração escolhe Jiraya ou Freeform. No Jiraya, disciplina mista prioriza Taijutsu para Ofensivo/Defensor, Ninjutsu para Infiltrador/Controlador/Solo e Genjutsu para Suporte. Uma disciplina explícita restringe o sorteio a ela. Medical habilitado recebe preferência para Suporte.
2. Quantidade automática: complexidade 1, 2 e 3 escolhe 3, 5 e 7 jutsus respectivamente. É possível escolher de 1 a 12. Não há repetição dentro de um kit automático.
3. Rank máximo é o menor entre o rank do NPC e o limite de nível do perfil já existente: Standard D1/C5/B9/A13/S17; Elite/Solo D1/C3/B7/A11/S15, respeitando seus níveis mínimos. Lacaio D1/C11 e teto C. Técnicas E são permitidas para os demais adversários.
4. Fire/Water/Wind/Earth/Lightning Release no nome ou keywords exige a natureza correspondente. Técnicas não elementais continuam elegíveis. Clã e afiliação não concedem automaticamente poderes exclusivos.
5. Medical, Fuinjutsu, armas (`W`), ferramentas/selos (`NT`/`CS`) e técnicas avançadas (Kinjutsu, Combo/Combination/Finisher/Chain) têm opções explícitas, desligadas inicialmente. Habilitar uma opção inclui candidatos; o mestre precisa preparar os equipamentos, treinamento e requisitos descritos. Bukijutsu com arma não é sorteado se armas estiverem desabilitadas.
6. Custo automático precisa ser um número simples de Chakra e caber na reserva máxima do NPC. Custos `Special`, Hit Dice ou múltiplos recursos ficam disponíveis no catálogo para escolha manual. Conjuração demorada ou especial também fica fora do sorteio automático. Exigências identificadas no texto como estar em uma postura ou conhecer outros jutsus deixam a técnica para escolha manual, inclusive com técnicas avançadas habilitadas. O gerador ainda não monta cadeias de pré-requisitos.
7. O kit reserva funções táticas e distribui ranks conforme as regras abaixo. Disciplina preferida, natureza e Medical para Suporte continuam influenciando o sorteio dentro de cada grupo compatível. O número de entradas de um rank no catálogo não aumenta sozinho a chance desse rank.
8. Se faltarem candidatos, a ficha recebe menos jutsus e informa quantos foram encontrados. Se faltar uma função, tenta outra função útil e mostra o que não conseguiu atender. Nunca ultrapassa os filtros de nível, rank, natureza, equipamento e treinamento para preencher uma vaga.

### Kit equilibrado: regras de composição

> **Regra revista em 18/10/2026 (pedido do mestre):** as técnicas principais buscam o rank máximo. Antes, o kit limitava o topo a uma técnica e deixava o resto um ou dois ranks abaixo.

Para **5 técnicas**, o planejamento é:

| Espaço | Finalidade | Meta de rank |
|---|---|---|
| 1 | Ataque econômico, utilizável por ação ou ação bônus | Rank máximo que caiba no chakra |
| 2 | Defesa: proteção, redução de dano ou outra defesa identificada | Rank máximo |
| 3 | Técnica de destaque da função do NPC | Rank máximo |
| 4–5 | Especialização tática: ataque, controle, suporte ou cura | Rank máximo |
| 4–5 | Mobilidade ou utilidade, conforme a função | Um rank abaixo do teto |

**Maioria no teto.** Ataque, defesa, controle, suporte e cura ficam no rank máximo; mobilidade e utilidade ficam um rank abaixo. Exemplo com teto B e sete técnicas: cerca de **5 B e 2 C**. Nenhuma vaga fica dois ranks abaixo do teto enquanto houver técnica de função relacionada mais próxima; nesse caso a vaga usa a função alternativa e a ficha marca “alternativa disponível”. Com teto D, os jutsus podem ser todos D ou E.

Exceções: o **ataque econômico** precisa caber duas vezes no chakra junto com a defesa, e a defesa segue a reserva de um terço do chakra; se o teto não couber, elas descem de rank. Quando uma técnica principal fica abaixo do teto por falta de opção compatível, a ficha avisa. O catálogo não é adulterado para cumprir a distribuição.

As prioridades por função são:

| NPC | Destaque | Próximas opções |
|---|---|---|
| Ofensivo | Ataque | Mobilidade e controle |
| Defensor | Defesa | Controle e suporte |
| Infiltrador | Ataque | Mobilidade e utilidade |
| Controlador | Controle | Mais controle e mobilidade |
| Suporte | Cura se Medical estiver habilitado; senão suporte | Suporte e mobilidade |
| Chefe solo | Ataque | Controle e mobilidade |

Regras adicionais:

- **Defesa primeiro:** reserva uma técnica defensiva antes das demais escolhas, preferindo proteção que não dependa de acertar um ataque. Evita gastar a única opção de outra função quando existe alternativa. Uma reação ofensiva não conta automaticamente como defesa.
- **Rotina sustentável:** tenta garantir que **dois usos do ataque econômico + um uso da defesa caibam no chakra máximo**. O ataque econômico prioriza dano disponível sem concentração, sacrifício de vida, uso por descanso ou dano exclusivo de falha crítica. Se isso não for possível, informa na ficha.
- **Mobilidade utilizável:** prefere deslocamento por ação/ação bônus a reações que exigem um inimigo ser empurrado ou outro gatilho. Reduzir a velocidade do inimigo não conta como mobilidade própria.
- **Concentração e reações:** evita mais de duas técnicas de concentração ou mais de duas reações no kit quando existem alternativas para a função. Se as restrições impedirem, avisa. Esse limite organiza o repertório; não executa a economia de ações do combate.
- **Ação bônus:** em kits a partir de cinco técnicas, favorece uma opção de ação bônus, desde que compatível com as funções e ranks procurados; não é garantia.
- **Variedade:** nenhuma técnica se repete. Entre opções equivalentes, favorece funções ainda ausentes e a disciplina/natureza do NPC.
- **Kits pequenos:** uma técnica segue a especialidade do NPC; duas tentam ataque e defesa; três acrescentam o destaque. O kit de sete planeja cinco ou seis técnicas no teto, conforme a função. Lacaios continuam com apenas uma técnica D/C; não recebem uma defesa extra fora da quantidade permitida.

As funções são classificações assistidas do **efeito base original**, com revisões explícitas para casos como Substituição, Escudo de Chakra, contra-ataques e cura hostil. Não são uma interpretação completa de todos os pré-requisitos do livro. A ficha mostra **Kit equilibrado**, ranks sorteados, função de cada escolha e metas não atendidas dentro de **Jutsus · referências e regras de uso**. Essas informações descrevem o sorteio; alterações manuais posteriores exigem rever a composição.

No criador, **Rank → Pelo nível** acompanha mudanças de nível. **Sortear tudo** mantém essa opção quando o rank está destravado; com o cadeado ativo, preserva a escolha do usuário. Um rank explícito, como D, continua limitando as técnicas mesmo em níveis altos. Para ajustar um rascunho que ficou em D após um sorteio anterior, escolha **Pelo nível** em **Identidade e natureza** e gere novamente ou use **Aplicar ajustes à ficha atual** (restaura as reservas).

**Lacaio:** no máximo um jutsu automático D/C; a ficha aplica o benefício de um uso gratuito por turno do perfil do Pack. O custo impresso permanece visível. A interface não fiscaliza a economia de ações. Custo especial ou jutsu fora de D/C adicionado manualmente não recebe desconto automático.

## Uso e limites de automação

O botão **Gastar custo base** desconta apenas o custo numérico da ficha. Não executa ataques, saves, dano, cura, condições, áreas, upcast, manutenção de concentração, imunidades, reações, combos ou reduções de custo. Custos variáveis não ganham um botão que finja conhecer o valor correto. Ajuste recursos manualmente quando necessário.

Bônus e CDs do NPC são mostrados como referências de conjuração. O mestre consulta a técnica para saber qual usar; Bukijutsu pode depender de arma e de fórmulas do texto. Dados de dano não são inferidos pela primeira expressão encontrada na prosa. Isso evita confundir dano base com efeito condicional, arma, cura ou incremento de upcast.

O catálogo permite buscar nomes em português ou inglês e keywords e filtrar por rank ou disciplina. **Adicionar à ficha atual** faz uma escolha manual e informa filtros incompatíveis; mantém custo e referência canônicos. Técnicas assim adicionadas sobrevivem ao recálculo. **Personalizar** transforma o recurso em criação da mesa: ele conserva sua referência de origem, mas perde o selo do livro, o rótulo de tradução e o resumo automático anterior, que poderia deixar de corresponder à habilidade editada.

Importações que afirmam conter um jutsu original são reconstruídas pelo identificador do catálogo local. Um payload alterado não pode atribuir um nome ou custo inventado ao selo Jiraya. Recursos personalizados permanecem editáveis e preservados.

## Fichas e encontros anteriores

Fichas sem `jutsuSource` são tratadas como freeform para validação e recálculo. O arquivo salvo não é reescrito em massa.

Jutsus do Jiraya já existentes recebem a apresentação em português ao abrir o rascunho ou consultar o arquivo. Essa atualização de idioma preserva o kit, identidade, semente, notas, valores e reservas atuais de combate. Recursos personalizados não são substituídos. É diferente da troca de kit descrita a seguir, que recalcula a ficha.

Na ficha antiga, **Substituir por jutsus do Jiraya** troca o kit automático, preserva a narrativa e os recursos manuais e restaura as reservas. No encontro, **Usar Jiraya nos adversários** faz o mesmo para os membros e preserva cena, nomes, Class Mods e cálculo do orçamento. Use Desfazer antes de recarregar para voltar e Salvar para guardar a alteração. Recursos manuais antigos continuam personalizados: a conversão não inventa equivalência entre eles e o livro.

Novas gerações, lotes, modelos e encontros carregam as opções de jutsus. O orçamento Kage continua sendo uma estimativa por nível, classe e quantidade: ele não mede automaticamente a sinergia ou a força de cada jutsu selecionado.
