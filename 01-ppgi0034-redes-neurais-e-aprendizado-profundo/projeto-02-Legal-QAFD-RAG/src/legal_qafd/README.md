# Integração Legal-QAFD-RAG

Ponto de entrada: [executar_legal_qafd.py](../../scripts/executar_legal_qafd.py). Notebook: [Legal_QAFD_RAG.ipynb](../../notebooks/Legal_QAFD_RAG.ipynb). Resultados e limitações: [piloto de desenvolvimento](../../gestao/resultado-piloto-desenvolvimento.md).

A integração importa os módulos upstream por namespace isolado, depois de conferir commit e hashes. Não modifica o outro repositório. O baseline é o pipeline passage-entity do checkout fixado, sobre o mesmo grafo aumentado por relações curadas; não é reprodução integral do artigo.

```bash
PYTHONHASHSEED=42 python scripts/executar_legal_qafd.py \
  --qafd-dir /caminho/QAFD-RAG --env-file .env --split dev
```

Com Conda, substituir `python` por `conda run --no-capture-output -n qafd-rag python`. O `.env` é lido somente para OPENAI_API_KEY/OPENAI_BASE_URL, sem imprimir valores. No Colab, o notebook recebe a chave de Secrets. As dependências diretas validadas estão em `requirements-legal-qafd.txt`; usar o ambiente existente e conferir o manifesto de versões.

- `upstream.py`: importação isolada e conferência do checkout.
- `graph.py`: topologia comum e reconstrução de QF usando as extrações elegíveis armazenadas.
- `diffusion.py`: fatores nos pesos reais do roteamento; modo neutro preserva o upstream.
- `temporal.py`: elegibilidade por intervalo/cenário e separação dos campos públicos da consulta.
- `metrics.py`: deduplicação, primeira versão, contaminação e macro-média por família.
- `backends.py`: Jina e OpenAI com cache de entradas idênticas e registro de uso; fixture explicitamente separada.
- `runner.py`: execução, contextos, métricas e manifestos. Desenvolvimento é a partição padrão. `--generate-answers` é opcional e não foi usado no piloto.

A seleção de fatos usa o reranker original; chamadas idênticas compartilham cache. Para QF, a filtragem ocorre antes dessa seleção e antes das sementes, não somente na lista final. O patch que intercepta a chamada de difusão tem escopo local e síncrono; esta integração não oferece execução concorrente de recuperadores no mesmo processo.

A função de elegibilidade não recebe gabaritos. O runner separa os campos públicos da consulta; a avaliação recebe as referências depois que o ranking foi produzido. O teste só pode ser chamado com `--frozen-config`, pelo ponto de entrada que verifica os hashes de código, configuração e insumos.

Os contextos têm no máximo 3.000 tokens incluindo cabeçalhos. A avaliação de cobertura usa o critério conservador de unidade integral, mantendo explícitas as unidades truncadas. Convergência é verificada pelo excesso remanescente, e não inferida da ausência de exceção.

Os caches são locais em `.cache/legal-qafd/`, ignorados pelo Git. Os hashes da configuração/implementação isolam índices; ao alterar código, preservar a execução anterior e considerar que um novo índice/cache pode ser necessário. Resultados auditáveis ficam em `results/`.

```bash
QAFD_RAG_DIR=/caminho/QAFD-RAG python -m unittest discover -s tests -v
python scripts/validar_recorte_48h.py
```

As fixtures de engenharia não usam os modelos previstos e não podem sustentar conclusões do artigo. O piloto real e as fixtures têm diretórios e `run_kind` distintos. Não registrar embeddings artificiais como Jina nem resultados de desenvolvimento como teste.
