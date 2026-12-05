# Dataset do experimento Legal-QAFD-RAG

Este diretório reúne fontes obtidas e dados criados para o experimento descrito no [protocolo](../gestao/protocolo-experimental.md). Estado atual: **recorte de dois dias preparado, com insumos fixados por hash para piloto de engenharia; desenvolvimento e teste final concluídos no recorte congelado**. A curadoria ampla anterior permanece preservada.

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

**Os textos dos registros de curadoria iniciais continuam sendo os da Câmara.** O corpus reduzido explicita duas seleções do Senado: publicação original já coletada para o art. 2º da Lei nº 8.666 e publicação do Decreto nº 11.137. Nenhum foi substituído automaticamente pelo texto do Senado após o piloto. A preferência pelo Senado será aplicada por dispositivo-versão somente após verificar estrutura, histórico e tipo de publicação. Quando não houver cobertura adequada, a fonte complementar poderá sustentar a unidade, com a escolha registrada.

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

Na Lei nº 8.666, o início da redação consolidada ainda está desconhecido. O marco de revogação geral não exclui aplicação a contratos cujo regime tenha sido preservado. No art. 191 da Lei nº 14.133, falta reconstruir as versões e os efeitos posteriores à MP nº 1.167; essa pendência impede usar os períodos controversos no gabarito; o recorte de 48 horas utiliza apenas datas anteriores, verificadas nos atos originais e na MP.

Nas relações, `source_provision` e `target_provision` identificam dispositivos lógicos, não versões já conectadas no grafo. A materialização deverá conferir os intervalos. A relação de preservação do art. 190 com o art. 66 da Lei nº 8.666 é uma inferência operacional de cenário; não é uma citação nominal entre esses dispositivos nem uma relação hierárquica.

Nas perguntas, `candidate_support_sets` e `candidate_version_targets` são hipóteses de anotação. `reference_answer` está vazio e `annotation_status` é `draft_not_gold`. Esses registros não podem ser usados para reportar métricas. A família DEV05 altera data e regime e será analisada separadamente dos pares que alteram apenas a data.

## Recorte de execução em dois dias

O [protocolo v0.2](../gestao/protocolo-experimental.md) e a [avaliação do progresso](../gestao/recorte-e-progresso-48h.md) registram a redução autorizada. Os arquivos abaixo já foram preparados:

| Arquivo | Conteúdo |
|---|---|
| [corpus.jsonl](corpus.jsonl) | 29 unidades com versões concorrentes e janela documental limitada |
| [relations.jsonl](relations.jsonl) | 28 relações anotadas; materialização no grafo ainda pendente |
| [questions-dev.jsonl](questions-dev.jsonl) | Oito consultas em duas famílias, com suportes e respostas |
| [questions-test.jsonl](questions-test.jsonl) | Dezesseis consultas em cinco famílias, com suportes e respostas |
| [manifesto-dataset-48h.json](manifesto-dataset-48h.json) | Hashes dos insumos, fontes e limites da revisão |
| [manifesto-recorte-48h.json](manifesto-recorte-48h.json) | Metadados e publicação do único ato adicional, Decreto nº 11.137/2022 |
| [Exclusões](curadoria/exclusoes-recorte-48h.json) | Períodos controversos e unidades omitidas, com motivos |

A janela de consulta vai de 26/01/2022 até 27/06/2023. As redações dos arts. 191 e 193, II, são usadas em março/abril de 2023; não se resolveu nem se usará a controvérsia de perda de eficácia posterior. O Decreto nº 11.137 oferece uma mudança simples de julho de 2022 somente para desenvolvimento. O teste temporal cobre uma família referente à MP, com quatro consultas relacionadas, e não quatro eventos independentes.

Os gabaritos passaram por revisão documental assistida por IA, sem revisão humana ou jurídica independente declarada. A decisão é um recorte acadêmico rastreável; não constitui benchmark externamente validado. Os hashes fixam os arquivos para o piloto. Configuração e código foram vinculados ao piloto em `gestao/configuracao-congelada.json`, antes de executar o teste.

Manter gabaritos fora das entradas de recuperação. Os resultados de desenvolvimento e teste estão em `results/`; veja o [relatório de teste final](../gestao/resultado-teste-final.md). O manifesto do dataset preserva o estado histórico de preparação; os manifestos de execução registram o progresso posterior. O notebook de MuSiQue não executa estes quatro comparadores automaticamente.

Da raiz do projeto:

```bash
python3 scripts/preparar_recorte_48h.py --offline
python3 scripts/validar_recorte_48h.py
```

A preparação usa as fontes preservadas; em outra cópia, sincronizar também os snapshots e manifestos. Sem `--offline`, somente os arquivos ausentes do ato adicional poderão ser obtidos. O script não executa LLM nem recuperação. Para executar no Colab, usar o mesmo padrão com `subprocess.run`, passando o caminho absoluto do script e `--dataset-dir`.

## Próxima etapa

Redigir o artigo com as tabelas e os casos do teste final concluído. Não alterar estes insumos com base nos resultados; novas experiências deverão ter outro registro e interpretação exploratória. A ampliação do corpus e a revisão dos períodos controversos ficam para depois da entrega.
