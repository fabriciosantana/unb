# Dataset do experimento Legal-QAFD-RAG

Este diretório reúne fontes obtidas e dados criados para o experimento descrito no [protocolo](../gestao/protocolo-experimental.md). Estado inicial: **curadoria em andamento, sem corpus ou conjunto de teste congelados**.

## Conteúdo disponível

| Caminho | Conteúdo | Estado |
|---|---|---|
| [manifesto-fontes.json](manifesto-fontes.json) | Sete fontes da Câmara, URLs, data de coleta, codificação, tamanho e SHA-256 dos bytes; referência ao manifesto complementar | Coleta realizada |
| `fontes/camara/*.html` | Cópias dos documentos obtidos da Câmara dos Deputados | Fontes preservadas, sem alterações |
| `fontes/camara/*.txt` | Extração legível em UTF-8 para inspeção | Texto auxiliar; pode conservar elementos editoriais e navegação |
| [curadoria/unidades-candidatas.jsonl](curadoria/unidades-candidatas.jsonl) | 33 registros com texto, identificador e proveniência: 30 candidatos à indexação e 3 registros de apoio documental | Histórico e limites dos recortes aguardam revisão |
| [curadoria/relacoes-candidatas.jsonl](curadoria/relacoes-candidatas.jsonl) | Cinco relações com fonte, direção, tipo e justificativa | Inclui relação inferida, explicitamente identificada |
| [curadoria/perguntas-dev-rascunho.jsonl](curadoria/perguntas-dev-rascunho.jsonl) | Cinco famílias, duas datas por família, dez consultas de desenvolvimento | Suportes candidatos; respostas e revisão ainda pendentes |

Os arquivos JSONL contêm um objeto JSON por linha. Os nomes e identificadores são estáveis para a curadoria; eventuais mudanças serão registradas antes do congelamento. Os HTML completos preservam a fonte, mas somente os recortes aprovados integrarão a indexação.

## Organização por origem e escolha das fontes

```text
fontes/
├── camara/       # sete documentos já coletados e suas extrações legíveis
├── senado/       # metadados, publicações e JSON-LD do piloto
└── lexml/        # catálogos das três normas e metadados derivados
curadoria/       # anotações preservadas, com caminhos de origem atualizados
```

| Uso | Fonte definida | Situação |
|---|---|---|
| Estrutura dos dispositivos e histórico de redações | Senado/Normas.leg.br, quando a cobertura e o formato forem verificados | Piloto executado; estrutura obtida para Constituição e Lei nº 14.133; revisão temporal pendente |
| Identificação da norma e descoberta de publicações | LexML e URN | Catálogos coletados; URNs acrescentadas às 18 unidades das três normas |
| Conferência textual e cobertura complementar | Câmara dos Deputados; consulta ao Planalto quando necessária | Sete documentos da Câmara já preservados |
| Experimento final | Um corpus curado comum aos quatro comparadores | Ainda não produzido ou congelado |

**Hoje, os textos dos registros de curadoria continuam sendo os da Câmara.** Nenhum foi substituído automaticamente pelo texto do Senado após o piloto. A preferência pelo Senado será aplicada por dispositivo-versão somente após verificar estrutura, histórico e tipo de publicação. Quando não houver cobertura adequada, a fonte complementar poderá sustentar a unidade, com a escolha registrada.

O mesmo dispositivo-versão aparecerá uma única vez no corpus final, mesmo que tenha várias fontes de conferência. Manter os `unit_id` atuais e acrescentar a URN da norma como identificador externo, sem usar apenas a URN básica para distinguir versões. Na consolidação, registrar a fonte textual selecionada e as fontes adicionais de conferência. Divergências permanecem em curadoria até serem resolvidas; não concatenar redações incompatíveis.

A reorganização preservou IDs, URLs, datas de coleta, textos e hashes. Foram alterados os caminhos dos snapshots no manifesto e nos 33 registros de unidades. Perguntas e relações conservam suas referências pelos IDs existentes.

## Piloto executado

O [relatório de cobertura](curadoria/relatorio-piloto-senado.md) apresenta os resultados e as pendências. O [manifesto complementar](manifesto-piloto-senado.json) contém os snapshots e o histórico das falhas de aquisição; as sete fontes originais continuam no manifesto principal.

Arquivos derivados:

- [cobertura-piloto-senado.json](curadoria/cobertura-piloto-senado.json): disponibilidade observada por norma.
- [publicacoes-senado.jsonl](curadoria/publicacoes-senado.jsonl): tipos, IDs e datas das publicações catalogadas.
- [dispositivos-senado.jsonl](curadoria/dispositivos-senado.jsonl): 12 recortes estruturados e reconstrução candidata da redação original.
- [historico-arts-191-193-senado.jsonl](curadoria/historico-arts-191-193-senado.jsonl): 26 registros brutos de versões, incluindo filhos dos recortes selecionados.
- [metadados-lexml.jsonl](curadoria/metadados-lexml.jsonl): metadados JSON-LD encontrados nos três catálogos.
- [comparacao-fontes-piloto.jsonl](curadoria/comparacao-fontes-piloto.jsonl): 18 decisões provisórias de fonte; 16 coincidências de tokens e duas versões não reconstruídas. A igualdade normalizada ignora pontuação; não comprova equivalência jurídica.

O Ato nº 51 e a tramitação da MP foram preservados para confrontar a data de encerramento da MP com os registros de restauração do Normas. Essa divergência permanece aberta; não converter automaticamente os intervalos do portal para os campos de vigência do corpus.

### Reproduzir localmente ou no Colab

O [coletor](../scripts/coletar_piloto_senado.py) usa apenas a biblioteca padrão do Python, sem chave de API ou construção de grafo. Reutiliza snapshots existentes após conferir hashes e não os sobrescreve. O modo offline reconstrói os derivados sem acesso à rede.

Da raiz do projeto:

```bash
python3 scripts/coletar_piloto_senado.py
python3 scripts/coletar_piloto_senado.py --offline
```

No Colab, com o Drive montado e a cópia atualizada do projeto disponível, ajustar somente `PROJECT_DIR`:

```python
from pathlib import Path
import subprocess
import sys

PROJECT_DIR = Path("/content/drive/MyDrive/unb/01-ppgi0034-redes-neurais-e-aprendizado-profundo/projeto-02-Legal-QAFD-RAG")
script = PROJECT_DIR / "scripts" / "coletar_piloto_senado.py"
assert script.is_file(), f"Atualize PROJECT_DIR ou sincronize o repositório: {script}"
subprocess.run([
    sys.executable, str(script),
    "--dataset-dir", str(PROJECT_DIR / "dataset"),
    "--offline",  # remover para obter fontes ainda não presentes na cópia
], check=True)
```

O script usa o endpoint observado no frontend Normas, que pode mudar. Para reproduzir esta coleta, preservar o manifesto e seus snapshots. Casos de falha ficam registrados; novas execuções tentam somente os arquivos ausentes, sem repetir os já verificados.

## Núcleo selecionado

- Constituição: art. 37, XXI.
- Lei nº 8.666/1993: arts. 1º, 2º, 22 e 66.
- Lei nº 14.133/2021: arts. 1º, 2º, 5º, 12, 20, 28, 29, 190, 191 e 194; art. 193, II, nas redações original, da MP nº 1.167/2023 e da LC nº 198/2023.
- Decreto nº 10.818/2021: arts. 1º a 6º e 8º.
- Decreto nº 10.947/2022: art. 1º, caput; arts. 5º, 6º, 22 e 24.
- Apoio documental, fora da indexação inicial: arts. 3º e 4º da LC nº 198/2023 e art. 3º da MP nº 1.167/2023. As redações modificadas do art. 193, II, já aparecem como unidades próprias; evitar dupla contagem de evidência.

## Como interpretar os estados

`source_located_pending_review` significa que o trecho foi localizado na fonte indicada. Não significa que seu histórico de vigência ou sua aplicabilidade estejam integralmente validados.

`valid_from` e `valid_to_exclusive` são anotações candidatas, com início inclusivo e fim exclusivo. `null` pode indicar início desconhecido ou fim ainda não revisado; consultar `temporal_status` e a justificativa. Não executar um filtro temporal diretamente sobre esses campos sem concluir a revisão.

Na Lei nº 8.666, o início da redação consolidada ainda está desconhecido. O marco de revogação geral não exclui aplicação a contratos cujo regime tenha sido preservado. No art. 191 da Lei nº 14.133, falta reconstruir as versões e os efeitos posteriores à MP nº 1.167; essa pendência impede seu uso em gabarito final.

Nas relações, `source_provision` e `target_provision` identificam dispositivos lógicos, não versões já conectadas no grafo. A materialização deverá conferir os intervalos. A relação de preservação do art. 190 com o art. 66 da Lei nº 8.666 é uma inferência operacional de cenário; não é uma citação nominal entre esses dispositivos nem uma relação hierárquica.

Nas perguntas, `candidate_support_sets` e `candidate_version_targets` são hipóteses de anotação. `reference_answer` está vazio e `annotation_status` é `draft_not_gold`. Esses registros não podem ser usados para reportar métricas. A família DEV05 altera data e regime e será analisada separadamente dos pares que alteram apenas a data.

## Produtos após revisão

Os arquivos abaixo ainda serão produzidos:

```text
corpus.jsonl                 # unidades aprovadas para indexação
relations.jsonl              # relações aprovadas e vinculadas às versões
questions-dev.jsonl          # desenvolvimento com gabaritos revisados
questions-test.jsonl         # teste separado por família e congelado
manifesto-experimento.json   # hashes dos insumos e configuração final
```

Manter gabaritos separados das entradas de recuperação. Reservar resultados de execução para `results/` e caches volumosos para o Drive, sem misturá-los às fontes. Não editar os HTML preservados: correções e normalizações pertencem aos dados de curadoria.

## Próxima revisão

1. Conferir cada recorte no HTML indicado e remover notas editoriais residuais.
2. Completar históricos e condições de aplicação, em especial Lei nº 8.666 e art. 191.
3. Revisar as relações e suas datas; adicionar suporte documental onde necessário.
4. Redigir e conferir respostas de referência para os cinco pares de desenvolvimento.
5. Ampliar o núcleo conforme as famílias de teste e congelar os insumos antes do ajuste final.
