# Encontros Kage 1.0 — regras implementadas

O criador de encontros utiliza o Kage Guide fornecido, **página PDF 19**, e as fichas do [Perfil Mesa 1.0](PERFIL_MESA_1.md). O identificador de orçamento é `encontro-kage-1.0`. Este documento registra a interpretação adotada, incluindo lacunas dos originais.

## Grupo e dificuldade

O grupo pode ter de 1 a 10 jogadores, cada um com nível inteiro de 1 a 30. É possível aplicar o mesmo nível a todos ou informar níveis individuais. Nomes servem para identificar os personagens; o orçamento considera seus níveis.

`PAL = soma dos níveis dos jogadores / quantidade de jogadores`

A média não é arredondada. O exemplo de níveis 7, 10, 4 e 8 tem PAL 7,25. A pesquisa registra a divergência do exemplo impresso que apresenta 7.

Para cada adversário:

1. Nível de orçamento = nível real + bônus de Class Mod, quando informado.
2. Bônus por tier: nenhum 0; tier 1 +2; tier 2 +4; tier 3 +6.
3. Contribuição base = nível de orçamento × peso de classe.
4. Ajuste de diferença: ×2 se o nível de orçamento está pelo menos 4 acima do PAL; ×0,5 se pelo menos 4 abaixo; ×1 nos demais casos.

| Classe | Peso |
|---|---:|
| Minion / Lacaio | 0,5 |
| Standard / Padrão | 1 |
| Elite | 2 |
| Solo / Chefe solo | 4 |

`TEL = soma das contribuições base`

`TEL ajustado = soma das contribuições após o ajuste de diferença de nível`

`Multiplicador de quantidade = 1 + 0,5 × floor(max(inimigos − jogadores, 0) / 2)`

`REL = TEL ajustado × multiplicador de quantidade / quantidade de jogadores`

Um único inimigo excedente não aumenta o multiplicador. Dois ou três excedentes usam 1,5; quatro ou cinco usam 2; assim por diante. A operação é aditiva por pares, não exponencial.

O ajuste de Class Mod entra antes da multiplicação de classe e também na comparação com PAL. Essa ordem para a comparação foi escolhida pelo projeto e está explicitada porque a fonte não fecha todas as combinações. Informar Class Mod **altera somente o orçamento**: não concede automaticamente poderes, transformações ou bônus à ficha.

## Classificação sem lacunas fracionárias

Calcular `diferença = REL − PAL`. A fonte classifica valores inteiros e deixa lacunas/sobreposições para os fracionários. Este perfil resolve isso arredondando **somente a diferença para a classificação** ao inteiro mais próximo; em empate, afasta-se de zero. Exemplo: −1,5 vira −2; +2,5 vira +3. O cálculo usa inteiros/racionais internamente para não perder precisão perto dos limites.

| Diferença arredondada | Classificação |
|---|---|
| ≤ −3 | Muito fácil |
| −2 | Fácil |
| −1, 0 ou +1 | Moderado |
| +2 | Difícil |
| ≥ +3 | Mortal |

A tela mostra PAL, REL e diferença sem esse arredondamento, além da diferença arredondada dentro de “Entenda o orçamento”. As duas casas decimais da interface são apresentação, não precisão de cálculo.

Exemplos de referência:

- Quatro jogadores nível 8 contra quatro Standards nível 8: PAL 8, TEL 32, quantidade ×1, REL 8, Moderado.
- Mesmo grupo contra cinco Standards nível 8: TEL 40, quantidade ×1, REL 10, Difícil.
- Mesmo grupo contra seis Standards nível 8: TEL 48, quantidade ×1,5, REL 18, Mortal.
- Mesmo grupo contra um Solo nível 8: TEL 32, REL 8, Moderado no orçamento. Isso não comprova equivalência prática com quatro Standards: ações, recursos e sinergias são diferentes.
- Elite nível 10 com Class Mod tier 1 contra quatro jogadores nível 8: nível orçado 12, peso 2, ajuste ×2, contribuição ajustada 48 e REL 12.

## Composição e geração

O usuário escolhe dificuldade, composição, quantidade automática ou fixa de 1 a 24 inimigos, complexidade dos NPCs, afiliação, clã, natureza, cenário e objetivo.

| Composição | Busca realizada |
|---|---|
| Grupo equilibrado | Standards, ou um/dois Elites com Standards e/ou lacaios |
| Esquadrão | Standards |
| Elite e subordinados | Um Elite e zero ou mais Standards/lacaios |
| Chefe solo | Um Solo; com quantidade fixa acima de 1, os demais são lacaios |
| Grupo de lacaios | Minions individuais, não a regra de Mob |

O gerador pesquisa níveis de 1 a 30, respeitando Elite ≥3 e Solo ≥5 do perfil de ficha. Pesquisa grupos de mesmo nível e algumas distribuições com líder mais forte e subordinados mais fracos. A busca é limitada a esses modelos; não enumera toda combinação matemática possível.

Na quantidade automática, o limite de busca é `min(18, jogadores + 8)` para lacaios, `min(16, jogadores + 5)` para os demais grupos e um adversário para Solo. Quantidade fixa permite até 24. Esses limites são de produto para manter o encontro administrável; não são um limite oficial de criaturas.

A escolha prioriza, nesta ordem: proximidade da categoria pedida, proximidade do centro numérico desejado, evitar adversários muito distantes do PAL e quantidade temática de inimigos. Centros de busca: PAL−3,25, PAL−2, PAL, PAL+2, PAL+3,25. São alvos da ferramenta, não novas regras do Kage.

Quando a busca não encontra a categoria pedida, mantém a composição solicitada e apresenta **a dificuldade real e um aviso de que o alvo não foi atingido**. Por exemplo, um Solo de nível mínimo 5 não é um encontro Fácil para um único jogador nível 1. A interface não troca apenas o rótulo para fingir equilíbrio.

Cada adversário recebe uma ficha Mesa 1.0 e a quantidade real de jogadores nas fórmulas de Solo e no orçamento de ações extras. Funções são distribuídas entre os NPCs; afiliação sorteada é compartilhada pelo grupo. Clã “Aleatório” permite clãs distintos; selecionar um clã fixa essa identidade para o encontro. Textos de missão/terreno são propostas narrativas e não adicionam efeitos numéricos secretos.

A mesma semente e mesmas opções reproduzem a composição e as fichas geradas. Depois de edições manuais ou do sorteio individual de um NPC, use JSON para preservar o resultado inteiro; a semente inicial sozinha não representa essas alterações.

## Ajustar e consultar

- Expandir um adversário mostra recursos, tática, nível, classe e tier de Class Mod para orçamento.
- “Aplicar” recalcula a ficha e o orçamento do encontro, preserva a história e restaura as reservas daquele NPC.
- “Sortear identidade” gera novamente aquele NPC, mantendo nível/classe/função; outros adversários permanecem intactos. Clã aleatório pode mudar, inclusive seus ajustes numéricos explícitos de ficha.
- “Adicionar” inclui um Standard próximo da média do grupo; “Remover” exclui um adversário, mantendo pelo menos um. Ambos recalculam a dificuldade. As alterações possuem opção de desfazer a operação anterior.
- Alterações nas opções do formulário são sinalizadas como pendentes até gerar outro encontro. A ficha apresentada continua vinculada ao grupo anterior enquanto isso.
- “Consultar ficha” abre os dados, ações e traços. “Abrir cópia no criador” permite usar o editor e o painel de combate do NPC separadamente. Essa cópia não atualiza automaticamente a ficha interna do encontro.
- A tela de encontros prepara composições; não é um agendador de iniciativa de todo o grupo. Invocações, Mobs, ondas de reforço e aliados não são adicionados invisivelmente ao orçamento.

## Salvar e transportar

Encontros ficam na tabela `encounters` do mesmo banco `dados/bingo.sqlite3`. Cada registro guarda grupo, opções, cena, notas e cópias completas das fichas. Não depende de IDs da biblioteca individual de NPCs.

O rascunho e as preferências ficam na chave `bingo.encounters.v1` do navegador. Use “Salvar encontro” ou Ctrl+S na tela de encontros para persistir no banco. “Encontros salvos” permite buscar, abrir, excluir e desfazer exclusão.

Exportação JSON inclui tudo; exportação Markdown inclui cena, orçamento, jogadores, notas e fichas completas. O backup global de Meu arquivo agora inclui NPCs e encontros. Backups antigos contendo só NPCs continuam compatíveis. Importar cria cópias, sem sobrescrever os registros existentes, e valida todas as entradas antes de concluir a transação.

“Copiar NPCs para Meu arquivo” cria registros individuais separados; alterações posteriores em uma biblioteca não se propagam para a outra. A importação e o salvamento recalculam o orçamento, sem confiar nos números derivados fornecidos no JSON.

## Limites de interpretação

TEL/REL são uma estimativa do Kage Guide. Não incorporam automaticamente equipamento e otimização dos jogadores, dano por rodada, composições de controle, recursos já gastos, terreno, surpresa, resistências ou contrajogo. Grupos com diferença de nível de pelo menos 4 recebem um lembrete de que a média pode esconder o risco dos personagens mais fracos.

Os pesos de Minion e Solo são os do Kage. Não converter automaticamente as equivalências de quantidade do Bingo/Pack em outro peso. Iconic/Epic não recebem um multiplicador de orçamento inventado. Class Mods possuem apenas o ajuste explícito de tier. Transformações, domínios e a regra especial de Mob continuam manuais.

Referências: [guia de pesquisa, seção 10](../GUIA_CRIACAO_NPCS_NARUTO_5E.md), [fonte Kage, PDF 19](../documentacao/anexos/fonte_kage.md#pdf-19), [divergências](../documentacao/DIVERGENCIAS_E_LACUNAS.md).
