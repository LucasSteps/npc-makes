# Bingo — Criador de NPCs Naruto 5e

Aplicação local, em português, para criar NPCs, sortear personagens, montar fichas e conduzir encontros. Usa os livros e catálogos desta pasta e o [perfil documentado Mesa 1.0](criador/PERFIL_MESA_1.md).

**Atualização 2.0:** tema escuro completo e 25 melhorias para criar NPCs e encontros: modelos reutilizáveis, lotes, sorteio independente da narrativa, personalização de ações/traços, comparação de fichas, campanha/tags, filtros, desfazer/refazer e montagem manual de encontros com orçamento recalculado.

Veja a [lista completa das 25 melhorias, funcionamento e limites](criador/MELHORIAS_MESTRE.md).

## Abrir

**Dê dois cliques em [INICIAR_CRIADOR.bat](INICIAR_CRIADOR.bat).** O navegador abre em [http://127.0.0.1:8765](http://127.0.0.1:8765).

Mantenha a janela do servidor aberta enquanto usa a aplicação. Para encerrar, feche a janela ou pressione Ctrl+C. Abrir o iniciador de novo reaproveita o servidor da mesma porta.

Requisito de uso: **Python 3.10 ou superior**. Não precisa de Node, npm, conta, internet, banco externo ou instalação de bibliotecas. O Python 3.11 já foi encontrado neste computador durante a implementação. Não abra `index.html` diretamente: o aplicativo precisa do servidor local para gerar e salvar fichas.

Alternativa pelo terminal, nesta pasta:

```powershell
python -X utf8 -m criador.server
```

Se outra aplicação ocupar a porta:

```powershell
python -X utf8 -m criador.server --port 8766
```

## Interface

A interface usa navegação simples, cores neutras e ações secundárias em menus expansíveis.

- **Importar JSON**, no topo de qualquer tela, aceita NPCs, encontros e backups. Os NPCs ficam em **Meu arquivo**; os encontros, em **Encontros → Encontros salvos**.
- **Meu arquivo** lista NPCs por linha. Clique no nome para abrir, use **Filtros** para refinar a busca e **•••** para duplicar ou excluir. As caixas de seleção permitem comparar e exportar um grupo.
- **Criar NPC** mostra as escolhas principais e **Gerar NPC** primeiro. Identidade, jutsus e ajustes de mesa ficam em seções expansíveis.
- **Mais**, na ficha, reúne exportação, desfazer/refazer, sorteio de narrativa e campanha/tags. **Ferramentas** reúne modelos e lotes.
- **?** abre a ajuda, os atalhos e a opção de visualização compacta. Menus podem ser fechados com **Esc** ou clicando fora.

## Usar na mesa

1. Escolha nível, classe, função, clã, afiliação e natureza; ou comece com um dos quatro modelos rápidos.
2. **Gerar NPC** cria com as suas escolhas. **Sortear tudo** altera campos destravados. Clique no cadeado para destravar/travar cada campo. Nível e classe começam travados.
3. Abra **Ajustes de mesa e semente** para jogadores, armadura, complexidade, Iconic e semente reproduzível.
4. Use **Editar** para nome, objetivo, aparência, segredo, vínculo, gancho e tática. Em **Cálculos**, é possível editar modificadores de atributos.
5. **Aplicar ajustes à ficha atual** recalcula números mantendo a história e adições manuais. Isso restaura as reservas de combate.
6. **Salvar NPC** ou **Ctrl+S** grava no Meu arquivo. O rascunho também fica no navegador. Salve antes de gerar outra ficha para preservar as duas.
7. **Combate** acompanha HP, chakra, Tenacity, condições, rodadas e gates de Solo. Informe dano depois de resolver DR/resistências. HP temporário é absorvido automaticamente.
8. Clique nos modificadores ou dados das ações para rolar. Cada botão de Strike representa um ataque/acerto; Multiattack exige repetir a rolagem conforme a quantidade da ficha. “Rolar dados” aceita expressões como `1d20+6` ou `4d8+3`.
9. O **Catálogo** oferece 1.413 jutsus de Jutsus-Jiraya.pdf, 150 traços do Pack e 899 entradas de traços da planilha. Você pode adicionar itens à ficha; eles ficam marcados para revisão manual de requisitos e efeitos.
10. **Mais → Exportar ficha** produz JSON, Markdown ou impressão/PDF. A impressão inclui segredos e notas do mestre.

Em **Meu arquivo**, busque por nome/clã/afiliação/notas, filtre por classe, marque favoritos, duplique, exclua com opção de desfazer e importe fichas. **Backup** exporta todos os NPCs e encontros salvos. Importar cria cópias, preservando o conteúdo existente.

Para pedir NPCs a outra IA e importar o resultado, use o [guia de criação e importação para IA](GUIA_PARA_IA_CRIAR_E_IMPORTAR_NPCS.md). Ele inclui o contrato JSON, opções válidas, IDs reais de jutsus e um [exemplo pronto para importar](exemplos/npc-importacao-ia.json). A importação já salva a ficha no arquivo local.

No topo do criador, **Ferramentas → Meus modelos** guarda a configuração e as travas. **Ferramentas → Gerar lote de NPCs** produz de 1 a 12 NPCs para selecionar, comparar, salvar ou exportar. **Sortear narrativa** muda a identidade sem alterar o kit ou os valores. **Personalizar ação/traço** transforma o recurso em manual e preserva suas alterações em recálculos futuros. O arquivo também oferece filtros de função, atitude e campanha, ordenação e comparação de até três fichas.

## Jutsus do livro

A versão 2.2 usa **Jutsus-Jiraya.pdf** como fonte padrão de técnicas. Os 1.413 jutsus têm nome e descrição em português, com tradução assistida e **Consultar texto original** abaixo. Ao lado do custo, um resumo indica o efeito base: por exemplo, **5 CP · 4d6+4 - REF** para Bola de Fogo. REF significa resistência de Destreza. Técnicas com efeitos variáveis recebem uma indicação geral, e a descrição detalha as condições.

Abra **Jutsus do NPC** para escolher disciplina, quantidade e opções de treinamento/equipamento. Jutsus do livro já existentes recebem o português sem sortear outro kit ou restaurar HP/chakra. Fichas freeform antigas exibem um botão separado para trocar o kit pelo Jiraya. O botão de chakra gasta somente o custo base; os efeitos são resolvidos pela mesa. Veja [extração, tradução, critérios e limites](criador/JUTSUS_JIRAYA.md).

O **kit equilibrado** busca ataque econômico, defesa e especialidades da função do NPC. Para cinco jutsus, a meta é um de rank alto, dois intermediários e dois baixos, adaptada aos filtros e ao chakra. A ficha explica a finalidade de cada escolha e informa funções que não puderam ser atendidas. As [regras de composição](criador/JUTSUS_JIRAYA.md#kit-equilibrado-regras-de-composição) detalham distribuição, prioridades e exceções.

## Criar encontros

Abra **Encontros** na navegação. Defina de 1 a 10 jogadores, aplique um nível para todos ou ajuste níveis individuais. Escolha a dificuldade (Muito fácil até Mortal), a composição e a quantidade de inimigos, automática ou fixa. Cenário, objetivo, afiliação, clã e natureza são opcionais.

**Gerar encontro** produz todos os NPCs e exibe a dificuldade calculada, PAL, REL e diferença. Expanda os adversários para ajustar nível/classe, considerar um Class Mod no orçamento, sortear novamente ou remover. “Entenda o orçamento” mostra a contribuição de cada um. Quando a composição não alcança a dificuldade pedida, o resultado avisa isso explicitamente.

Salve o encontro para manter grupo, cena, notas e fichas juntos; consulte tudo em **Encontros salvos**. Exporte em JSON/Markdown ou copie os NPCs para a biblioteca individual. O backup global inclui os dois arquivos. As fichas individuais são cópias: não há atualização automática entre bibliotecas.

Na versão 2.0, guarde jogadores e escolhas em **Meus modelos**. Use **NPC do arquivo** para importar uma ficha, ou duplique/substitua adversários pelos controles da composição. **Ajustar níveis do grupo** recalcula todos os membros; **Recompor dificuldade** cria nova escalação mantendo a cena. **Editar cena** oferece objetivo, terreno, complicação, campanha, tags e inspiração narrativa. **Imprimir / PDF** inclui o grupo, o orçamento e as fichas completas para consulta do mestre.

**Desfazer / Refazer** mantém até 20 etapas em memória por criador; o histórico é limpo ao recarregar. Salve para guardar alterações no arquivo. **Ctrl K** abre a busca rápida; a ajuda (**?**) permite alternar a visualização confortável/compacta. O backup global agora inclui também os modelos e continua aceitando backups anteriores.

Regras e decisões: [Encontros Kage 1.0](criador/PERFIL_ENCONTROS.md). O orçamento estima o desafio; o mestre avalia recursos, sinergias e circunstâncias da sessão.

Para usar uma ficha com mais espaço, clique em **Modo ficha**. **Mostrar configurações** restaura o editor. **Expandir tudo / Recolher tudo** controla ações e traços. Usar uma técnica ou alternar abas preserva os painéis abertos.

## Sessões

A aba **Sessões** reúne, para cada mesa, as fichas que **vão** ser usadas e as que **podem** ser usadas, com uma nota por ficha (cena ou papel). Abra a ficha direto da sessão, troque entre “Vai” e “Pode”, adicione fichas do arquivo ou exporte a sessão com as fichas para levar a outro computador. A sessão guarda o identificador e a semente de cada ficha: se uma ficha for reimportada, ela volta a aparecer pela semente. Excluir uma sessão não apaga as fichas.

## Criar fichas pela linha de comando

Para criar NPCs a partir de uma descrição em JSON, sem abrir a interface:

```powershell
python -X utf8 -m criador.cli criar npc.json --saida ficha.json --salvar --sessao "Sessão 04" --uso vai
python -X utf8 -m criador.cli sessao "Sessão 04" --semente IBUKI-S04-TOMA --uso vai --nota "Cena 3"
python -X utf8 -m criador.cli sessoes
```

O arquivo tem uma ficha ou `{"npcs": [...]}`. Cada ficha leva `name`, `seed` (recomendado, para atualizar a mesma ficha depois), `config` (as mesmas chaves do guia de importação) e os campos narrativos (`title`, `occupation`, `appearance`, `voice`, `goal`, `bond`, `secret`, `fear`, `quote`, `hook`, `tactics`, `retreat`, `notes`, `campaign`, `tags`). Sem `jutsus`, o kit é sorteado pela regra do perfil; com `"jutsus": ["jiraya-0266", ...]`, a lista substitui o sorteio e o ataque básico do perfil continua. `"tracos"` filtra os traços sorteados por id. Jutsus fora dos filtros (natureza, armas, rank) bloqueiam a criação, a menos que se use `--permitir-avisos`.

`--salvar` grava no banco e **atualiza a ficha da mesma semente** em vez de duplicar; funciona com a interface aberta. `--sessao` (nome ou número) inclui as fichas na sessão; `--criar-sessao` cria a sessão se ela não existir. O resumo impresso mostra os ranks dos jutsus em relação ao teto do NPC.

## Onde ficam os dados

| Conteúdo | Local |
|---|---|
| Fichas e encontros salvos | `dados/bingo.sqlite3` |
| Modelos de NPC e encontro | Tabela `models` no mesmo banco |
| Rascunho e escolhas | Armazenamento local do navegador utilizado |
| Interface | `criador/web/` |
| Motor numérico | `criador/engine.py` |
| Motor de encontros | `criador/encounters.py` |
| Lotes, narrativa e validação de modelos | `criador/workshop.py` |
| Servidor e persistência | `criador/server.py` |
| Contrato de regras | `criador/PERFIL_MESA_1.md` |
| Catálogos pesquisados | `documentacao/anexos/` |
| Guia completo da pesquisa | `GUIA_CRIACAO_NPCS_NARUTO_5E.md` |

Para transferir para outro computador, copie esta pasta inteira, incluindo `documentacao` e `pesquisa`, instale Python e abra o iniciador. Prefira **Backup JSON** para transportar apenas fichas. Se copiar o banco diretamente, encerre o servidor antes; com ele aberto podem existir arquivos SQLite `-wal` e `-shm` que também participam do estado persistido.

## O que é automatizado

O perfil calcula atributos, HP/CP, AC/DR, proficiência, saves, iniciativa, perícias selecionadas, ataques/DCs, kit de jutsus do Jiraya (ou freeform opcional), 117 traços curados do Pack 1, sorteados primeiro no rank máximo do NPC, Tenacity e orçamento de ações extras. História e identidade são geradas localmente, sem IA externa ou serviços pagos. A interface funciona em telas de celular, embora o servidor esteja acessível apenas no computador local.

Os originais possuem diferenças de versão. O perfil combina fórmulas escolhidas e registra as decisões, sem se declarar uma edição oficial unificada. Jutsus do catálogo, habilidades completas de clãs, poderes de Class Mods, transformações, domínios e Mobs exigem revisão manual. O orçamento de encontros é calculado pelo perfil Kage, com avaliação final da mesa. Veja [escopo e fórmulas](criador/PERFIL_MESA_1.md) e [divergências](documentacao/DIVERGENCIAS_E_LACUNAS.md).

## Verificação e desenvolvimento

Testes do motor e da persistência, sem dependências:

```powershell
python -X utf8 -m unittest discover -s criador/tests -p "test_*.py" -v
```

Testes de uso em navegador real requerem Playwright apenas para desenvolvimento. Usam o Microsoft Edge instalado no caminho padrão do Windows e criam um banco temporário separado:

```powershell
python -m pip install playwright
python -X utf8 -m criador.tests.browser_check
python -X utf8 -m criador.tests.browser_encounters
python -X utf8 -m criador.tests.browser_studio
python -X utf8 -m criador.tests.browser_jiraya
python -X utf8 -m criador.tests.browser_jutsu_ranks
python -X utf8 -m criador.tests.browser_workspace
```

Os testes de navegador verificam geração, semente, travas, edição, salvamento, recarga, combate, dados, catálogo, exportação, importação, favoritos, duplicação, exclusão reversível, nova sessão, fontes, responsividade, teclado e impressão. Capturas ficam em `criador/tests/resultados/`.

Os testes de encontros também cobrem níveis individuais, dificuldade, composição, orçamento, persistência, cópias, alvos impossíveis, 10 larguras de tela e janelas abertas em celulares de pouca altura. São usados bancos temporários; as fichas reais não são alteradas pelos testes.

Os testes do estúdio 2.0 verificam os novos modelos, lotes, personalizações, isolamento da narrativa, comparação, filtros, composição manual, recálculos, desfazer/refazer, importação completa, impressão/PDF e preferências de layout.

Pesquisa original: os scripts em `pesquisa/` continuam separados do aplicativo. Não é necessário reextrair PDFs para usar o criador.
