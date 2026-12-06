# Legal-QAFD-RAG — Projeto Individual 2

Disciplina Redes Neurais e Aprendizado Profundo, UnB, 2026/2.

**Pergunta de pesquisa:** incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?

A definição do escopo está em [proposta-projeto2-qafd-temporal.tex](texto-LaTex/proposta-projeto2-qafd-temporal.tex). O estudo avaliou um corpus controlado de dispositivos da legislação federal de licitações, com versões históricas e perguntas com data de referência. Foram comparados recuperação vetorial, QAFD-RAG no grafo comum adaptado, filtro temporal e Legal-QAFD-RAG. A avaliação abrange recuperação e montagem de contexto, sem geração final de respostas.

O [plano de execução e redação](gestao/PLANO-EXECUCAO-E-REDACAO.md) consolida as etapas, os métodos de comparação, as métricas, os critérios de conclusão e a estrutura prevista do artigo. O [protocolo experimental](gestao/protocolo-experimental.md) detalha o corpus, as perguntas, os comparadores e as métricas; o recorte de dois dias já tem insumos fixados por hash; a configuração foi vinculada ao piloto e mantida no teste final, com não convergência documentada.

## Estado atual

- [Recorte de entrega em dois dias e avaliação do progresso](gestao/recorte-e-progresso-48h.md): 29 dispositivos-versão, oito consultas de desenvolvimento e dezesseis de teste, com suportes e respostas preparados por revisão documental assistida por IA.
- Os casos controversos a partir de 28/06/2023 foram excluídos desta avaliação; a comparação temporal permanece em períodos anteriores documentados.

- Proposta de pesquisa e bibliografia disponíveis em `texto-LaTex/`.
- [Notebook QAFD_RAG.ipynb](notebooks/QAFD_RAG.ipynb) mantido como referência de execução do QAFD-RAG original sobre MuSiQue no Google Colab; ele ainda não executa o experimento Legal-QAFD-RAG.
- [Dataset inicial](dataset/README.md) com fontes oficiais preservadas, seleção de dispositivos-versão e rascunhos de perguntas de desenvolvimento; rascunhos preservados, além do corpus e dos gabaritos do recorte de 48 horas; sem revisão independente declarada.
- [Piloto Senado/LexML](dataset/curadoria/relatorio-piloto-senado.md) executado, com coletor reproduzível no Colab e comparação das fontes; revisão temporal ainda pendente.
- [Integração dos quatro comparadores](src/legal_qafd/README.md) implementada e [piloto real de desenvolvimento](gestao/resultado-piloto-desenvolvimento.md) concluído. O [teste final](gestao/resultado-teste-final.md) também foi concluído; a [primeira versão do artigo](texto-LaTex/artigo-legal-qafd-rag.tex) está redigida e compilada em sete páginas. O [relatório de uso de IA](texto-LaTex/relatorio-uso-ia.tex) está compilado em três páginas, incluindo declaração pessoal para assinatura; os slides e a conferência/assinatura do relatório permanecem pendentes.
- [Notebook Legal_QAFD_RAG.ipynb](notebooks/Legal_QAFD_RAG.ipynb) disponível para reprodução no Colab usando o ambiente Conda existente.

## Organização

- `gestao/`: plano de execução e protocolo experimental.
- `dataset/`: fontes separadas por origem (`camara/`, `senado/`, `lexml/`), manifesto de proveniência e curadoria. O corpus reduzido usa fontes selecionadas da Câmara e do Senado; o piloto Senado/LexML documenta estrutura, histórico, identificação e pendências temporais.

- `texto-LaTex/`: fontes `.tex`, referências `.bib` e configuração de compilação.
- `texto-LaTex/out/`: PDFs gerados pela compilação.
- `texto-LaTex/aux/`: arquivos auxiliares de compilação.
- `notebooks/`: referência MuSiQue e notebook de execução do experimento jurídico.
- `src/legal_qafd/`: integração versionada com o upstream, fatores, elegibilidade e métricas.
- `results/`: rankings, contextos, relatórios e manifestos; fixtures são identificadas separadamente.
- `fichamentos/`: [fichamento de artigos sobre GraphRAG](fichamentos/fichamento-artigos-graph-rag.md), com referências à bibliografia em `texto-LaTex/`. O fichamento está alinhado ao escopo jurídico-temporal e distingue as referências centrais (QAFD-RAG e GraphRAG-Bench) das complementares (Youtu-GraphRAG e VoG).
- [projeto2-rnap-2026_2.pdf](projeto2-rnap-2026_2.pdf): enunciado da disciplina.

Os arquivos específicos do protótipo de discursos foram removidos deste projeto.

## Artigo e compilação

O artigo está em [artigo-legal-qafd-rag.tex](texto-LaTex/artigo-legal-qafd-rag.tex). A [revisão de redação com ARS-Codex](gestao/redacao-artigo-ars.md) registra fontes, checagens e limitações. A conclusão é mista: LTH melhorou sobre Q em Recall@5 e acurácia de versão, mas não superou QF; todas as execuções em grafo atingiram o limite de iterações sem convergir.

Com TeX Live e `latexmk` instalados, execute a partir desta pasta:

```bash
cd texto-LaTex
latexmk artigo-legal-qafd-rag.tex
latexmk relatorio-uso-ia.tex
# Para compilar a proposta original:
latexmk proposta-projeto2-qafd-temporal.tex
```

A configuração `.latexmkrc` gera `out/artigo-legal-qafd-rag.pdf` (ou o PDF da proposta) e mantém os auxiliares em `aux/`. Os produtos gerados são ignorados pelo Git. A configuração aplica-se aos demais documentos `.tex` compilados a partir desse diretório.

## Entregas finais

Conforme o enunciado da disciplina:

- Artigo de 6–8 páginas, incluindo figuras e referências, no modelo IEEE conferência em duas colunas, com referências no formato ABNT solicitado.
- [Relatório de uso de IA](texto-LaTex/relatorio-uso-ia.tex): duas páginas técnicas e uma página adicional de declaração pessoal, conforme a autorização de extensão informada pelo docente. PDF em `texto-LaTex/out/relatorio-uso-ia.pdf`; assinatura pessoal pendente.
- Apresentação oral de 5 minutos com 4 slides.
- Código e instruções de reprodução no GitHub pessoal, com o diretório do projeto indicado no artigo.

## Registro da definição inicial do projeto

Entrega inicial: 1 página, formato livre, até 23h59 do dia 04/11/26, contendo:

- Título do projeto final.
- Pergunta de pesquisa e breve resumo da proposta.
- Referências completas dos artigos correlatos da ICLR 2026, conforme o enunciado.

O prazo acima corresponde à definição inicial, não à entrega final.
