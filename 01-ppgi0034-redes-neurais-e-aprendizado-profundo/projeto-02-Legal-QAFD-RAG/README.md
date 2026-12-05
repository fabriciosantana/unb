# Legal-QAFD-RAG — Projeto Individual 2

Disciplina Redes Neurais e Aprendizado Profundo, UnB, 2026/2.

**Pergunta de pesquisa:** incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?

A definição do escopo está em [proposta-projeto2-qafd-temporal.tex](texto-LaTex/proposta-projeto2-qafd-temporal.tex). O estudo prevê um corpus controlado de dispositivos da legislação federal de licitações, com versões históricas e perguntas multi-hop com data de referência. A comparação principal será entre QAFD-RAG original e Legal-QAFD-RAG, usando Recall@k e acurácia da versão recuperada.

O [plano de execução e redação](gestao/PLANO-EXECUCAO-E-REDACAO.md) consolida as etapas, os métodos de comparação, as métricas, os critérios de conclusão e a estrutura prevista do artigo. O [protocolo experimental](gestao/protocolo-experimental.md) detalha o corpus, as perguntas, os comparadores e as métricas; o congelamento ocorrerá após a curadoria e o piloto.

## Estado atual

- Proposta de pesquisa e bibliografia disponíveis em `texto-LaTex/`.
- [Notebook QAFD_RAG.ipynb](notebooks/QAFD_RAG.ipynb) mantido como referência de execução do QAFD-RAG original sobre MuSiQue no Google Colab; ele ainda não executa o experimento Legal-QAFD-RAG.
- [Dataset inicial](dataset/README.md) com fontes oficiais preservadas, seleção de dispositivos-versão e rascunhos de perguntas de desenvolvimento; a curadoria e os gabaritos ainda precisam de revisão.
- [Piloto Senado/LexML](dataset/curadoria/relatorio-piloto-senado.md) executado, com coletor reproduzível no Colab e comparação das fontes; revisão temporal ainda pendente.
- Protocolo documentado em `gestao/`; extensão da recuperação e avaliação comparativa ainda não executadas.

## Organização

- `gestao/`: plano de execução e protocolo experimental.
- `dataset/`: fontes separadas por origem (`camara/`, `senado/`, `lexml/`), manifesto de proveniência e curadoria. Os textos atuais são da Câmara; o piloto Senado/LexML já foi executado para estrutura, histórico e identificação, com pendências temporais registradas.

- `texto-LaTex/`: fontes `.tex`, referências `.bib` e configuração de compilação.
- `texto-LaTex/out/`: PDFs gerados pela compilação.
- `texto-LaTex/aux/`: arquivos auxiliares de compilação.
- `notebooks/`: notebook de referência e futuros notebooks dos experimentos jurídicos.
- `fichamentos/`: [fichamento de artigos sobre GraphRAG](fichamentos/fichamento-artigos-graph-rag.md), com referências à bibliografia em `texto-LaTex/`. O fichamento está alinhado ao escopo jurídico-temporal e distingue as referências centrais (QAFD-RAG e GraphRAG-Bench) das complementares (Youtu-GraphRAG e VoG).
- [projeto2-rnap-2026_2.pdf](projeto2-rnap-2026_2.pdf): enunciado da disciplina.

Os arquivos específicos do protótipo de discursos foram removidos deste projeto.

## Compilar a proposta

Com TeX Live e `latexmk` instalados, execute a partir desta pasta:

```bash
cd texto-LaTex
latexmk proposta-projeto2-qafd-temporal.tex
```

A configuração `.latexmkrc` gera `out/proposta-projeto2-qafd-temporal.pdf` e mantém os auxiliares em `aux/`. Os produtos gerados são ignorados pelo Git. A configuração aplica-se aos demais documentos `.tex` compilados a partir desse diretório.

## Entregas finais

Conforme o enunciado da disciplina:

- Artigo de 6–8 páginas, incluindo figuras e referências, no modelo IEEE conferência em duas colunas, com referências no formato ABNT solicitado.
- Relatório de 2 páginas detalhando os modelos de IA utilizados e sua participação no desenvolvimento.
- Apresentação oral de 5 minutos com 4 slides.
- Código e instruções de reprodução no GitHub pessoal, com o diretório do projeto indicado no artigo.

## Registro da definição inicial do projeto

Entrega inicial: 1 página, formato livre, até 23h59 do dia 04/11/26, contendo:

- Título do projeto final.
- Pergunta de pesquisa e breve resumo da proposta.
- Referências completas dos artigos correlatos da ICLR 2026, conforme o enunciado.

O prazo acima corresponde à definição inicial, não à entrega final.
