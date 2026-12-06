# Redação do artigo — ARS-Codex

Data: 05/12/2026. Produto: primeira versão para revisão do autor, não certificação de prontidão para submissão.

## Configuração e materiais

- Pedido do autor: redigir o artigo com ARS-Codex após concluir o teste reservado.
- Fluxo utilizado: `academic-paper`, com redação, conferência de citações, revisão editorial e formatação realizadas sequencialmente pelo mesmo agente. Não houve parecerista independente, revisão cega, revisão jurídica ou verificação por outro modelo. As etapas de revisão independente do fluxo completo não foram realizadas; não se declara aprovação por esses mecanismos.
- Pergunta, corpus e comparadores: mantidos conforme proposta, protocolo e recorte de 48 horas. O enunciado exige artigo IEEE em duas colunas, de 6–8 páginas incluindo referências; foi utilizado `IEEEtran`, 10 pt, A4, com citações autor-data via `abntex2cite`.
- Materiais empíricos: `results/test-20261205T190656451578Z/`, análise derivada em `analysis/`, desenvolvimento em `results/dev-20261205T130608389528Z/`, configuração congelada e arquivos em `dataset/`.
- O autor declarou nesta sessão: “Sem financiamento específico e sem conflitos”. A declaração foi incluída. Não se presumiu revisão humana dos gabaritos nem validação especializada.
- Não foram executados novos experimentos, treinamento, ajuste de parâmetros ou chamadas pagas a modelos para esta redação.

## Artefatos

- [Fonte do artigo](../texto-LaTex/artigo-legal-qafd-rag.tex).
- PDF local: `texto-LaTex/out/artigo-legal-qafd-rag.pdf` — seis páginas, incluindo figura, seis tabelas e referências. O PDF é ignorado pelo Git, conforme a configuração existente.
- [Bibliografia](../texto-LaTex/referencias-projeto2.bib): preserva as referências anteriores; somente as citadas aparecem no artigo.
- [Figura](../texto-LaTex/figuras/metricas-teste.pdf): cópia exata do PDF vetorial gerado pela análise do teste; nenhuma edição dos valores.
- [Verificação mecânica](redacao-ars/verificacao-final.json) e [verificação consultiva de siglas](redacao-ars/verificacao-siglas.md).

## Verificação bibliográfica e escopo de leitura

Os dois trabalhos centrais foram verificados nos metadados oficiais dos anais da ICLR 2026 e nos PDFs publicados. Os registros BibTeX oficiais confirmaram autores, título, ano, páginas e URL. A leitura usada para as afirmações relacionadas abrange resumos e trechos pertinentes à formulação e ao desenho avaliativo; não se declara leitura humana integral ou auditoria de todas as demonstrações.

| Fonte | Identificador primário e verificação | Uso delimitado no artigo |
|---|---|---|
| Zhou et al. (2026), QAFD-RAG | [Registro oficial](https://proceedings.iclr.cc/paper_files/paper/2026/hash/584f32ccf76d73b85fa2053e795df697-Abstract-Conference.html), PDF publicado e BibTeX `9079-/bibtex` | Difusão orientada à consulta e garantias condicionadas à formulação; não transferidas à extensão. |
| Xiang et al. (2026), GraphRAG-Bench | [Registro oficial](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6c9e01d6cefbbf4cdd265032550e767f-Abstract-Conference.html), PDF publicado e BibTeX `8362-/bibtex` | Motivação para comparar grafos com recuperação vetorial e distinguir etapas avaliativas. |
| Lewis et al. (2020) | [Registro NeurIPS](https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) | Fundamentação da combinação de memória paramétrica e documentos externos. |
| Sturua et al. (2024) | [arXiv:2409.10173](https://arxiv.org/abs/2409.10173), DOI 10.48550/arXiv.2409.10173 | Identificação do modelo Jina-v3; sem afirmar ajuste fino ou seleção de adaptador não executados. |
| Lei nº 14.133/2021 e Decreto nº 10.818/2021 | URLs oficiais do Planalto registradas na bibliografia e fontes preservadas no dataset | Escopo dos dispositivos e relação de regulamentação. |
| MP nº 1.167/2023 e Decreto nº 11.137/2022 | URLs oficiais do Planalto registradas na bibliografia; atos modificadores e fontes do dataset | Eventos temporais selecionados; sem resolver as controvérsias posteriores excluídas do recorte. |

As referências complementares antigas VoG, Youtu-GraphRAG e LinearRAG permanecem no arquivo bibliográfico, mas não foram citadas no artigo nem apresentadas como revalidadas nesta redação. Os PDFs dos artigos consultados ficaram em diretório temporário, sem adicionar cópias volumosas ao repositório.

## Mapa de afirmações e evidências

| Afirmação | Evidência local | Limite preservado |
|---|---|---|
| 29 unidades; 30 fragmentos; desenvolvimento 8/2 famílias; teste 16/5 | Corpus, perguntas, configuração e manifesto do teste | Corpus pequeno; um evento temporal no teste. |
| LTH: 73,33% em Recall@5 e versão@5 | `analysis/metrics-by-method.csv` | Macro-média por família, não percentual de consultas corretas. |
| Ganhos sobre Q de 2,50/5,00 pontos; inferioridade a QF de 1,11 ponto | CSV, diferenças agregadas e rankings | Não há significância estatística ou superioridade geral. |
| QF: contaminação zero; LTH: 1% | Métricas recalculadas na análise e gabaritos de elegibilidade | Verdade operacional segundo a anotação; não parecer jurídico independente. |
| Ganho concentrado em uma consulta; regressão de bens | `analysis/cases.json` e rankings de T01-transicao-a-1/T02-bens-a-2 | Sem atribuição causal ao fator hierárquico isolado. |
| 48 execuções em grafo não convergiram | Manifesto, traces e CSV de métodos | Comparação sob teto de iterações; sem herdar garantias publicadas. |
| Nenhuma resposta final avaliada | Implementação do runner e manifesto | Não há resultados de qualidade de geração, Exact Match ou F1 de respostas. |
| Fatores neutros reproduzem Q | 16 verificações no manifesto e auditoria | Equivalência operacional, não demonstração teórica. |

## Revisão editorial realizada

- Resumo, resultados e conclusão distinguem ganho sobre Q de ausência de vantagem sobre QF.
- Explicita-se que Q é o algoritmo upstream no grafo comum adaptado, não uma reprodução integral do benchmark original.
- O filtro anterior à difusão pode mudar topologia, sementes e seleção de fatos; não é tratado como mero filtro no ranking final.
- A equação temporal depende do destino e produz pesos efetivos possivelmente assimétricos; a limitação teórica foi preservada.
- A hierarquia é operacionalizada por cinco pares de decreto e lei; não se afirma solução de antinomias ou benefício constitucional.
- Não convergência, ausência de ablações, revisão jurídica ausente e ausência de geração final aparecem como limitações.
- O consumo de tokens e o tempo são observacionais, afetados por cache; não são comparação de custo/latência entre métodos.
- Checagem de siglas é apenas consultiva: o extrator do PDF fragmenta títulos em versaletes e o verificador suporta inglês/chinês, não português integralmente. Nomes próprios, siglas legais e nomes dos comparadores foram inspecionados manualmente; o relatório não certifica ausência universal de problemas.
- Inspeção visual das seis páginas: figura e tabelas dentro das colunas, sem página final quase vazia; compilação final sem citações indefinidas, referências indefinidas ou caixas transbordando.

## Pendências e próxima etapa

1. Revisão do autor quanto ao argumento, terminologia jurídica, identificação e declaração de contribuições; não substituída por esta revisão do mesmo agente que redigiu o texto.
2. Produzir o relatório separado de uso de IA de duas páginas, com modelos efetivamente documentados, e os quatro slides do enunciado.
3. Confirmar a publicação dos artefatos e a reprodução a partir do checkout compartilhado antes da entrega. Nenhum commit ou push foi feito nesta tarefa.

Os resultados reservados não devem ser reexecutados ou ajustados para melhorar o artigo. Ampliação do corpus e ablações pertencem a um estudo posterior com novo conjunto reservado.

## Atualização — relatório de IA e confirmação pessoal

Em 05/12/2026, ao solicitar o relatório de IA, o autor informou: “Modelo: Codex com GPT-6-Luna medium”; “Concluí a revisão humana”; “Não enviei material sigiloso”. A confirmação refere-se à pergunta sobre revisão de código, dados, gabaritos, resultados e referências. Foi registrada como declaração do autor, não como conclusão certificada pelo assistente. A ausência de revisão jurídica independente permanece uma limitação.

O [relatório de IA](../texto-LaTex/relatorio-uso-ia.tex) foi elaborado e compilado em três páginas: duas técnicas e uma declaração pessoal. A orientação posterior do docente autoriza ampliar a extensão. O modelo conversacional é identificado conforme o relato do autor, e os modelos do experimento conforme manifestos; as tentativas exploratórias anteriores são separadas dos resultados jurídicos. A assinatura e a conferência do novo relatório cabem ao autor. Ver [registro das fontes e checagens](relatorio-ia-integridade.md).

## Atualização — fundamentação do segundo parágrafo

A pedido do autor, foi acrescentado suporte bibliográfico ao segundo parágrafo da introdução, preservando o primeiro parágrafo editado por ele. O PDF atual tem sete páginas; os registros de seis páginas acima correspondem à primeira versão.

**Nova referência:** Yao, Yuchen; Hu, Yiran; Zhang, Kaixiang; Su, Yixin; Ge, Jiani; Liu, Yun (2026). *When the Correct Law Still Fails: A Diagnostic Benchmark for Law-in-Force Retrieval in Versioned Legal RAG*. IJCNLP-AACL, p. 879–893. DOI: 10.18653/2026.aacl-long.42. [Registro e resumo](https://aclanthology.org/2026.aacl-long.42/), [PDF publicado](https://aclanthology.org/2026.aacl-long.42.pdf) e [BibTeX oficial](https://aclanthology.org/2026.aacl-long.42.bib) verificados em 05/12/2026. Leitura delimitada ao resumo e à introdução, especialmente p. 879; não se declara leitura integral nem revisão humana deste acréscimo.

O artigo fundamenta a distinção entre relevância temática e validade na data de referência e o risco de versões semelhantes. Seus resultados estrangeiros não foram apresentados como evidência experimental sobre legislação brasileira. O exemplo brasileiro foi fundamentado separadamente na Lei nº 14.133/2021 (arts. 20, 190 e 191) e no Decreto nº 10.818/2021 (art. 1º), em fontes oficiais do Planalto. Não foram alterados corpus, gabaritos, parâmetros ou resultados.

A busca foi direcionada à recuperação temporal de legislação versionada, sem pretensão de revisão sistemática. O preprint *Temporal Misgrounding in Legal RAG* (arXiv:2608.09393) foi identificado, mas não acrescentado à bibliografia: a referência publicada selecionada já oferece suporte direto às afirmações. A nova redação e a nova referência permanecem sujeitas à conferência do autor antes da assinatura/entrega.
