# Bingo 2.0 — melhorias na criação de NPCs e encontros

Escopo desta atualização: ferramentas de preparação para o mestre, com foco nos dois criadores e nos seus arquivos. O perfil numérico continua sendo o **Mesa 1.0**; o cálculo de dificuldade continua sendo o **Encontros Kage 1.0**.

## Lista de melhorias implementadas

| Nº | Melhoria | Como usar |
|---:|---|---|
| 1 | Tema escuro completo | Fundo azul escuro, superfícies distintas, destaque violeta, recursos com cores próprias, nova navegação, tipografia e botões. Fichas, catálogo, arquivo, documentos e janelas acompanham o tema. |
| 2 | Layout responsivo e painéis estáveis | Formulários se reorganizam, campos e textos respeitam a largura e janelas longas mantêm os botões acessíveis. Painéis abertos continuam preservados durante o uso. |
| 3 | Densidade confortável ou compacta | Botão de densidade no topo; a preferência permanece neste navegador. |
| 4 | Modelos personalizados de NPC | **Meus modelos** guarda a configuração e os campos travados. Aplicar um modelo prepara o formulário para uma nova geração. |
| 5 | Geração em lote | **Gerar lote** cria de 1 a 12 NPCs com semente opcional. Pode distribuir funções, selecionar resultados, abrir uma ficha, comparar e salvar/exportar a seleção. |
| 6 | Sorteio independente da narrativa | **Sortear narrativa** altera nome/título, história, táticas ou toda a identidade, mantendo números, ações, traços, reservas e notas. |
| 7 | Personalização de ações e traços | **Personalizar ação/traço** edita descrição e campos mecânicos. O recurso passa a ser manual e mantém seus valores nos recálculos. |
| 8 | Desfazer e refazer edições | Os dois criadores mantêm até 20 etapas em memória. Inclui personalizações, narrativa e alterações na composição. |
| 9 | Busca dentro da ficha | Busque ações e traços e filtre por recursos manuais ou técnicas com custo. Expansão/recolhimento continua disponível. |
| 10 | Campanhas e tags | **Campanha & tags** na ficha; no encontro, **Editar cena**. Os campos integram a busca e os arquivos exportados. |
| 11 | Mais filtros e ordenação de NPCs | Além da busca, classe e favoritos: função, atitude, campanha, nome, nível crescente/decrescente e maior HP. |
| 12 | Comparação de fichas | Compare 2 ou 3 NPCs do arquivo, do lote ou do encontro. Mostra atributos, função, recursos, defesa, iniciativa e quantidade de opções. |
| 13 | Exportação de uma seleção | Marque NPCs no arquivo ou no lote e exporte somente os escolhidos em JSON importável. |
| 14 | Busca rápida, atalhos e ajuda | **Ctrl K** encontra NPCs, encontros e ferramentas. **Ctrl S** salva o criador atual. **?** abre a ajuda. |
| 15 | Pontos de partida para encontros | Patrulha, emboscada, chefe de missão e cerco de lacaios preenchem composição, dificuldade e cenário. O mestre gera quando terminar de ajustar. |
| 16 | Modelos de encontro e grupo reutilizável | Guarde nomes, quantidade e níveis dos jogadores, dificuldade, composição e cenário em **Meus modelos** do encontro. |
| 17 | Adicionar NPCs já criados | **NPC do arquivo** copia uma ficha para o encontro, ajusta a quantidade de jogadores e recalcula o orçamento. |
| 18 | Duplicar ou substituir adversários | Controles em cada adversário permitem duplicar sua ficha ou trocá-la por um NPC do arquivo. Nomes repetidos recebem numeração. |
| 19 | Ajustar níveis da composição | Aumente ou reduza os níveis de todos os adversários de uma vez, respeitando limites de classe e recalculando fichas e orçamento. |
| 20 | Recompor para outra dificuldade | **Recompor dificuldade** gera nova escalação para o grupo atual, conservando nome, cena, notas, tags e campanha. Pode ser desfeito. |
| 21 | Edição completa e inspiração para a cena | Edite nome, objetivo, terreno, complicação e notas. **Gerar inspiração** oferece uma ideia narrativa que pode ser acrescentada às notas. |
| 22 | Leitura rápida da composição | Faixa mostra dificuldade atual e alvo. Resumo mostra distribuição de funções e lembretes sobre lacaios numerosos, chefes e recursos manuais. |
| 23 | Impressão/PDF do encontro | Gera documento para o mestre com grupo, orçamento, cena, notas e fichas dos adversários, incluindo ações, traços e narrativa. Usa fundo claro para papel. |
| 24 | Backup com modelos | O backup global inclui NPCs, encontros e modelos. A importação valida o conjunto antes de gravar e cria cópias. Backups antigos continuam aceitos. |
| 25 | Preservação das edições autorais | Recálculos preservam táticas, retirada, campanha e tags. Recursos personalizados substituem a versão automática correspondente, sem duplicá-la. |

## Fluxo sugerido para criar NPCs

1. Escolha nível, classe, função, clã e natureza, ou aplique um modelo.
2. Gere uma ficha ou um lote. No lote, examine os candidatos antes de salvar.
3. Compare fichas quando houver mais de uma boa opção.
4. Sorteie só a narrativa se o kit já estiver adequado.
5. Personalize técnicas e traços que precisem de ajustes, conferindo texto e valores.
6. Atribua campanha/tags e salve. Use JSON para continuar editando em outro arquivo e Markdown/PDF para consulta.

## Fluxo sugerido para criar encontros

1. Defina de 1 a 10 jogadores, com níveis individuais, ou aplique um modelo que já contenha o grupo.
2. Escolha dificuldade, composição e quantidade de inimigos, automática ou fixa até 24.
3. Gere a escalação. A faixa indica se a dificuldade calculada corresponde ao alvo.
4. Adicione, duplique, substitua ou remova NPCs. Compare fichas e confira as funções presentes.
5. Ajuste os níveis ou recomponha a escalação quando desejar outro desafio.
6. Edite objetivo, terreno, complicação, alternativas ao confronto e recompensas nas notas.
7. Salve o encontro e exporte em JSON, Markdown ou PDF.

## Regras de funcionamento e limites

- **Modelos guardam configurações**, não versões completas de fichas. Técnicas editadas ficam na ficha salva; para reutilizá-las, copie o NPC do arquivo. Salvar um modelo não gera nem salva outro NPC.
- O lote mantém as escolhas do formulário. A opção de distribuir funções altera a função entre os membros, exceto para Solo. Valores “Aleatório” são resolvidos em cada ficha. A mesma semente, opções e quantidade reproduzem o lote.
- Uma semente narrativa é independente da semente do kit. Táticas vêm das sugestões associadas à função e podem se repetir. A alteração narrativa não significa que os nomes de técnicas ou os números devam mudar.
- Personalizar um recurso o torna **manual**. Alterações futuras de nível não escalam automaticamente os valores desse recurso. Atualize também a descrição quando modificar dados, alcance ou CD. A fonte original continua indicada como referência, junto da identificação de personalização.
- Recálculos de ficha, importação para encontro e ajustes de níveis restauram as reservas de combate. Cópias do arquivo e fichas do encontro são independentes.
- Ajuste coletivo inválido é rejeitado por inteiro: um Elite permanece entre níveis 3–30; um Solo, entre 5–30; demais classes, entre 1–30. Nenhuma ficha é parcialmente alterada quando um dos membros ultrapassa o limite.
- Recompor a dificuldade substitui a escalação inteira. As fichas anteriores permanecem acessíveis pelo histórico de desfazer enquanto a página estiver aberta. O resultado avisa quando a configuração não consegue atingir o alvo.
- Os avisos de composição ajudam a revisar a preparação. Não simulam combate e não aplicam modificadores de terreno, sinergia ou recursos dos jogadores ao orçamento.
- Classe Mod continua alterando somente o orçamento. Poderes associados, requisitos de catálogo, habilidades de clã e efeitos textuais exigem revisão do mestre.
- Desfazer/refazer é um histórico temporário de até 20 etapas por criador. Recarregar a página limpa esse histórico; os rascunhos, NPCs, encontros e modelos guardados permanecem disponíveis pelos mecanismos de persistência existentes.
- Filtros e seleções não alteram os registros. A busca rápida pesquisa arquivos salvos; o catálogo completo mantém sua própria busca.
- Impressão e exportação de encontros são para consulta do mestre e **incluem segredos e notas**. JSON é a opção para restaurar a criação com sua estrutura editável.
- Backups são locais. O aplicativo não usa contas, serviços pagos ou geração externa. Os scripts de navegador usados no desenvolvimento não são dependências de execução.
- **Traços automáticos (revisão de 18/10/2026, a pedido do mestre):** seguem a mesma regra dos jutsus. O teto é o maior rank liberado por nível, classe e rank do NPC; a maioria dos traços fica nesse rank, e nenhum fica dois ranks abaixo quando há opção mais próxima. O sorteio usa 117 traços do Pack 1 resumidos em português, de D a S. A quantidade continua sendo complexidade +1 para Elite/Solo. Detalhes e exceções no [Mesa 1.0](PERFIL_MESA_1.md#7-traços).

## Jutsus do livro — versão 2.1

O criador agora usa os **1.413 jutsus do Jutsus-Jiraya.pdf** por padrão, também em lotes e encontros. O catálogo tem nome, custo, rank, componentes, duração, texto, upcast e página de origem. Há escolhas de disciplina, quantidade e inclusão de técnicas com treinamento/equipamento. O modo freeform anterior está identificado como personalizado. Fichas e encontros antigos oferecem conversão explícita preservando narrativa e recursos manuais. Leia [fontes, critérios e limites](JUTSUS_JIRAYA.md).

## Verificação

O conjunto automatizado cobre as fórmulas existentes, isolamento de narrativa, lotes determinísticos, unicidade de nomes, personalizações preservadas, recálculos, cópias independentes, modelos, importação transacional e limites de composição.

Os testes em Edge usam um banco temporário. Exercitam fluxos completos, desfazer/refazer, comparação, filtros, exportações reais, PDF, recarga, janelas pequenas e dez larguras de tela entre 320 e 1920 pixels.

```powershell
python -X utf8 -m unittest discover -s criador/tests -p "test_*.py" -q
python -X utf8 -m criador.tests.browser_check
python -X utf8 -m criador.tests.browser_encounters
python -X utf8 -m criador.tests.browser_studio
python -X utf8 -m criador.tests.browser_jiraya
```

Contratos numéricos: [Mesa 1.0](PERFIL_MESA_1.md) e [Encontros Kage 1.0](PERFIL_ENCONTROS.md).
