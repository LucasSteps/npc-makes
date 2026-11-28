# Pesquisa local de Naruto 5e

O documento de entrada é [GUIA_CRIACAO_NPCS_NARUTO_5E.md](../GUIA_CRIACAO_NPCS_NARUTO_5E.md). Os originais permanecem na raiz. Esta pasta contém evidências e scripts de organização; não contém um gerador de NPCs.

## Estrutura

- `fontes/`: texto por página, OCR separado, células, fórmulas, metadados, validações e hashes.
- `conferencia_visual/`: páginas renderizadas para conferir quadros em imagem e erros de leitura.
- `tessdata/eng.traineddata`: modelo de OCR em inglês usado pelo PyMuPDF, obtido do repositório oficial `tesseract-ocr/tessdata_fast`.
- `../documentacao/anexos/`: catálogos Markdown/JSON, notas mapeadas, índices, tabelas e validação.
- `../documentacao/`: sínteses sobre opções, divergências e especificação do gerador.

## Reproduzir a extração

Ambiente utilizado: Python 3.11; bibliotecas PyMuPDF e openpyxl. Os scripts usam arquivos locais e não precisam recalcular o XLSX no Excel. O OCR requer o modelo `eng.traineddata` existente em `pesquisa/tessdata`.

Executar a partir da raiz, nesta ordem:

```powershell
python pesquisa/extrair_fontes.py
python pesquisa/ocr_fontes.py
python pesquisa/gerar_catalogos.py
python pesquisa/complementar_catalogos.py
python pesquisa/catalogar_opcoes.py
python pesquisa/validar_documentacao.py
```

Os dois primeiros passos só precisam ser repetidos se as fontes mudarem ou se houver alteração no extrator. `gerar_catalogos.py` recria os catálogos; `complementar_catalogos.py` deve vir depois, pois resolve as abas das notas, os destinos dos hiperlinks e as tabelas adicionais. Esses scripts não reescrevem os quatro documentos de síntese na raiz/documentacao.

Consulta rápida:

```powershell
python pesquisa/consultar.py pack1 7-9
python pesquisa/consultar.py bingo 16
python pesquisa/consultar.py xlsx_adversary C8:AV15 --formulas
```

## Níveis de confiança

Texto extraído preserva conteúdo, mas pode ter OCR incorreto. Valor cacheado não demonstra execução da fórmula. Tabelas estruturadas de dano foram verificadas por quantidade de linhas e média dos dados; isso não valida todo o balanceamento. As passagens centrais de construção foram sintetizadas com fonte, e as divergências ficaram explícitas. Não houve revisão individual de execução de todos os jutsus e traits do XLSX.

Ao atualizar uma fonte, gerar inventário novo e comparar com os hashes anteriores antes de sobrescrever a referência do projeto. A versão no nome do arquivo, a versão declarada no documento e a data dos metadados são informações diferentes.
