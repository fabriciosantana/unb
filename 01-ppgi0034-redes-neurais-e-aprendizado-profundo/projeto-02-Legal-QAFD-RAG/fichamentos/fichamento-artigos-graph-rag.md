# Fichamento: GraphRAG para recuperação jurídico-temporal

**Projeto:** Legal-QAFD-RAG — RNAP, Projeto 2, 2026/2

**Corpus de interesse:** dispositivos selecionados de normas federais sobre contratações públicas e suas versões históricas.

**Escopo:** recuperação de evidências sensível à data consultada e às relações hierárquicas entre normas.

**Alinhamento:** [proposta do projeto](../texto-LaTex/proposta-projeto2-qafd-temporal.tex) e [plano de execução e redação](../gestao/PLANO-EXECUCAO-E-REDACAO.md).

## Síntese executiva

A pergunta que orienta esta leitura é: **“Incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?”**

QAFD-RAG é a referência central para o método e a linha de base. GraphRAG-Bench fundamenta a separação entre qualidade da recuperação e da geração, além da comparação controlada. Youtu-GraphRAG contribui como referência complementar para esquemas de extração; sua hierarquia de comunidades não equivale à hierarquia normativa. VoG oferece uma perspectiva complementar sobre verificação de evidências, sem acrescentar agentes ao experimento definido.

Os resultados descritos abaixo pertencem aos cenários dos artigos. A aplicação de vigência e hierarquia normativa à difusão é uma hipótese do projeto, ainda sem resultado experimental. As seções de contribuição e as inferências para o domínio jurídico distinguem nossas escolhas das propostas dos autores.

## 1. VoG: verificação passo a passo sobre grafos

**Referência:** Zhao, Wenxin et al. (2026). “VoG: Enhancing LLM Reasoning through Stepwise Verification on Knowledge Graphs.” ICLR 2026. [Texto publicado](https://proceedings.iclr.cc/paper_files/paper/2026/file/ab1ee157f7804a13f980414b644a9460-Paper-Conference.pdf).

### Problema e objetivo

Os autores tratam de erros que se acumulam quando um LLM percorre várias relações de um grafo para responder uma pergunta. A proposta combina planejamento, recuperação de fatos, verificação de cada etapa e revisão do plano, em vez de deixar toda a cadeia de raciocínio sem checagem intermediária.

### Método

VoG coordena três agentes LLM: um agente de planejamento, um de recuperação e um de verificação/revisão. O plano orienta a busca no grafo; as etapas são verificadas à medida que se avança; e um seletor baseado em bandit multi-armado adapta quais evidências e partes do histórico entram no contexto. A avaliação principal usa os conjuntos CWQ, WebQSP e WebQuestions com grafos de conhecimento e diferentes backbones LLM.

### Resultados reportados

Nos resultados principais, VoG supera as linhas de base comparadas em EM/F1 nos três conjuntos usados. Por exemplo, com Qwen2.5-7B, reporta 53,3/45,6 em CWQ, 67,3/55,1 em WebQSP e 52,8/45,2 em WebQuestions. O artigo também avalia outras configurações e informa resultados em Wikidata e conjuntos biomédicos. Esses números são evidência de desempenho nos cenários avaliados pelos autores, não uma previsão de desempenho no corpus jurídico-temporal.

### Contribuição para o projeto

- Referência complementar para inspecionar se uma resposta multi-hop se apoia em uma cadeia de evidências identificáveis.
- Inspira a auditoria de pergunta → dispositivos recuperados → versões utilizadas → resposta e citações.
- A verificação será usada na análise dos casos de erro; acrescentar agentes de verificação ou novas variantes de geração não integra o experimento principal.

### Limitações e leitura crítica

**Reconhecidas pelos autores:** VoG assume um grafo confiável e suficientemente completo; um verificador LLM congelado pode deixar passar inconsistências sutis; e o seletor de contexto usa sinais relativamente básicos. Os autores discutem essas limitações na seção H.

**Inferência para o domínio jurídico:** uma relação plausível entre dispositivos não garante que a versão recuperada seja pertinente à data e ao cenário consultados. É necessário preservar identificador do dispositivo, versão, fonte e evidência textual. A verificação por LLM não substitui a curadoria dos metadados temporais e das relações normativas.

**Adequação:** referência complementar para análise de evidências e erros multi-hop. Não será reproduzida a arquitetura de agentes do artigo.

## 2. Youtu-GraphRAG: construção e recuperação integradas

**Referência:** Dong, Junnan et al. (2026). “Youtu-GraphRAG: Vertically Unified Agents for Graph Retrieval-Augmented Complex Reasoning.” ICLR 2026. [Texto publicado](https://proceedings.iclr.cc/paper_files/paper/2026/file/e8618f2038b0209705e4d5e3cd496e1d-Paper-Conference.pdf).

### Problema e objetivo

O artigo argumenta que muitos sistemas otimizam separadamente a construção do grafo e a recuperação, embora o desempenho em perguntas complexas dependa da interação entre essas etapas. A proposta é integrar extração, organização hierárquica e recuperação agentiva.

### Método

O pipeline usa um esquema inicial para restringir os tipos de entidades, relações e atributos extraídos dos trechos. Depois, detecta comunidades combinando estrutura do grafo e similaridade semântica, organiza o conhecimento em uma árvore hierárquica e usa agentes para decompor perguntas complexas e consultar o grafo por caminhos/subperguntas. O artigo avalia seis benchmarks, entre eles perguntas multi-hop, dados anônimos e GraphRAG-Bench.

### Resultados reportados

Com DeepSeek-V3-0324, o artigo reporta acurácia top-20 de 86,5% em HotpotQA, 85,5% em 2Wiki e 53,6% em MuSiQue no modo aberto; no modo de rejeição, os valores correspondentes são 81,2%, 77,6% e 47,5%. Os resultados comparativos favorecem Youtu-GraphRAG em grande parte dos cenários avaliados, e os autores também reportam melhor relação entre custo de tokens de construção e desempenho. Trata-se de resultado dos benchmarks e modelos do artigo; não garante a mesma vantagem em português ou em um corpus jurídico-temporal.

### Contribuição para o projeto

- Orienta um esquema explícito para norma, dispositivo, versão e ato regulamentador, com identificadores e fontes verificáveis.
- Sugere distinguir relações como pertencimento, alteração e regulamentação, sem tratá-las automaticamente como relações de superioridade normativa.
- Reforça a necessidade de inspecionar a extração e manter vínculos com os trechos originais.
- A organização de comunidades é uma hierarquia estrutural ou temática; não constitui evidência de hierarquia jurídica. O projeto não reproduzirá a recuperação agentiva do framework.

### Limitações e leitura crítica

O artigo testa diversos conjuntos, mas a validação reportada não constitui uma avaliação de versões de normas brasileiras. Um de seus conjuntos anônimos foi construído a partir de romances clássicos, com perguntas geradas por modelo a partir de modelos de perguntas de outros benchmarks. A transferência dos resultados para recuperação jurídico-temporal permanece uma hipótese.

**Inferência para o domínio jurídico:** extração guiada por esquema pode padronizar rótulos, mas relações normativas e intervalos temporais exigem conferência nas fontes. Publicação, vigência e aplicabilidade ao cenário da consulta devem ser distinguidas. Uma árvore de comunidades não deve ser interpretada como ordenação jurídica das normas.

**Adequação:** referência complementar para modelagem e proveniência; a adoção integral do framework não é necessária para testar a pergunta do projeto.

## 3. GraphRAG-Bench: quando grafos ajudam e como avaliar

**Referência:** Xiang, Zhishang et al. (2026). “When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation.” ICLR 2026. [Texto integral](https://arxiv.org/html/2506.05690) · [Registro nos anais da ICLR](https://proceedings.iclr.cc/paper_files/paper/2026/hash/6c9e01d6cefbbf4cdd265032550e767f-Abstract-Conference.html).

### Problema e objetivo

Os autores observam que avaliações anteriores cobrem de forma limitada a variedade de tarefas e a complexidade do raciocínio em RAG. Propõem GraphRAG-Bench para avaliar o pipeline completo, desde construção do grafo e recuperação até a geração, em quatro categorias: recuperação factual, raciocínio complexo, sumarização contextual e geração criativa.

### Método

O benchmark inclui corpora com diferentes densidades de informação, incluindo um conjunto médico e um conjunto novo construído pelos autores. Comparam sete frameworks GraphRAG e sistemas RAG convencionais, preservando as configurações padrão dos frameworks. Usam métricas diferentes por tarefa, como acurácia, ROUGE, cobertura de evidências, relevância do contexto e fidelidade. Essa escolha permite avaliar não apenas a resposta final, mas também a qualidade e a abrangência do contexto recuperado.

### Resultados reportados

Os resultados revelam uma troca entre precisão e cobertura. RAG convencional com reranking tem forte recall de evidências em perguntas factuais simples no conjunto novo (83,21%). Em tarefas de raciocínio de nível mais complexo, HippoRAG alcança recall de evidência de 87,91–90,95%, enquanto HippoRAG2 obtém alta relevância contextual (85,75–87,82%). O artigo conclui que grafos tendem a ser mais úteis quando a pergunta exige conectar segmentos distantes; em perguntas factuais simples, caminhos de grafo podem adicionar conteúdo redundante. Para tarefas de síntese ampla, maior cobertura também pode vir acompanhada de redundância.

### Contribuição para o projeto

É a referência central para estruturar a avaliação, sem pressupor vantagem do grafo. O conjunto jurídico deve incluir:

1. **Controle factual:** perguntas cujo suporte está em um dispositivo.
2. **Ligação multi-hop:** perguntas que exigem combinar dispositivos e relações efetivamente documentadas no corpus.
3. **Pares temporais:** perguntas da mesma família com datas diferentes, incluindo casos em que o suporte muda e casos em que permanece estável.
4. **Versões concorrentes:** casos com versões semanticamente próximas, mas cuja pertinência temporal difere.

A anotação deve identificar dispositivos-versão de suporte e versões aceitáveis para cada cenário. Recall@k e cobertura completa dos suportes avaliam recuperação; acurácia de versão e contaminação temporal avaliam a seleção de evidências pertinentes à consulta. A qualidade da resposta é um desfecho secundário. Manter corpus, modelos e orçamento de contexto comuns às variantes permite atribuir diferenças à intervenção com maior clareza.

Categorias como geração criativa, síntese ampla ou abstenção não serão acrescentadas ao experimento principal apenas por integrarem o benchmark original.

### Limitações e leitura crítica

O benchmark é um instrumento de comparação e não um método único para implementar GraphRAG. Os resultados dependem dos corpora, das configurações dos sistemas e do avaliador generativo adotados no artigo. O uso de avaliação baseada em LLM requer validação humana em uma amostra, sobretudo para pertinência temporal, identificação de versões e suporte jurídico das afirmações. O próprio resultado do benchmark recomenda evitar a hipótese de que grafos sempre melhoram recuperação.

**Adequação:** referência central para desenho da avaliação e análise dos limites de GraphRAG. Seus resultados não demonstram a eficácia da extensão jurídico-temporal proposta.

## 4. QAFD-RAG: difusão no grafo guiada pela pergunta

**Referência:** Zhou, Zhuoping et al. (2026). “Query-Aware Flow Diffusion for Graph-Based RAG with Retrieval Guarantees.” ICLR 2026. [Texto publicado](https://proceedings.iclr.cc/paper_files/paper/2026/file/584f32ccf76d73b85fa2053e795df697-Paper-Conference.pdf).

### Problema e objetivo

O artigo aborda recuperadores que expandem vizinhanças ou comunidades de modo pouco sensível à pergunta. QAFD-RAG busca adaptar a travessia do grafo ao conteúdo da consulta, priorizando caminhos relevantes e reduzindo a expansão para regiões semanticamente próximas, mas irrelevantes.

### Método

O sistema tem uma etapa de indexação, que divide documentos em trechos e extrai entidades e relações com LLM, e uma etapa de consulta. Na consulta, extrai palavras-chave, seleciona nós-semente por similaridade semântica e propaga fluxo no grafo usando pesos de aresta condicionados à pergunta. A otimização é resolvida por um algoritmo push–relabel. Os autores apresentam garantias de recuperação sob hipóteses estatísticas sobre separação entre sinal e ruído, conectividade das entidades relevantes e qualidade dos embeddings.

### Resultados reportados

O artigo avalia tarefas de QA multi-hop e text-to-SQL, entre outras. Em multi-hop QA, QAFD-RAG lidera algumas comparações, como HotpotQA e MuSiQue, enquanto HippoRAG é melhor em 2WikiMultiHopQA. Portanto, o próprio artigo mostra que a vantagem depende do benchmark. As garantias teóricas também são condicionais às hipóteses sobre grafo e embeddings; não significam recuperação perfeita em qualquer coleção.

### Contribuição para o projeto

- Define o recuperador principal e a linha de base QAFD-RAG original, antes da introdução dos fatores jurídicos.
- Oferece o ponto de intervenção: modular os pesos condicionados à consulta por fatores de pertinência temporal e de relações hierárquicas, conforme o protocolo experimental.
- Permite comparar o original, um filtro temporal e a extensão conjunta, controlando os demais componentes. Ablações podem separar os efeitos temporal e hierárquico.
- A ligação entre os itens recuperados e identificadores de dispositivo-versão permite inspecionar os erros e medir recuperação de suportes válidos para o cenário consultado.

A extensão é uma proposta deste projeto. As garantias teóricas do algoritmo original não se transferem automaticamente aos pesos modificados.

### Limitações e leitura crítica

**Reconhecidas pelos autores:** embeddings pré-treinados podem ter desempenho inferior em domínios especializados; difusão baseada em embedding tem dificuldade com negação lógica explícita. Essas limitações são apresentadas na conclusão.

**Inferência para o domínio jurídico:** similaridade semântica não distingue, por si só, versões sucessivas de um dispositivo. A pertinência temporal depende de metadados curados e do cenário da pergunta. Normas revogadas podem ser evidência correta para consultas históricas. Da mesma forma, uma norma hierarquicamente superior não deve receber prioridade universal, independentemente da relação e da pergunta.

**Adequação:** método central do projeto. A avaliação deve separar ganhos da difusão, do filtro temporal e dos fatores jurídicos, mantendo os controles definidos no plano.

## Comparação transversal

| Artigo | Papel no projeto | Uso recomendado | Limite da transferência |
|---|---|---|---|
| QAFD-RAG | Central: método e baseline | Difusão guiada pela consulta e extensão dos pesos | Garantias originais não validam automaticamente a extensão |
| GraphRAG-Bench | Central: avaliação | Separar recuperação e geração; controlar comparações | Não avalia a hipótese jurídico-temporal do projeto |
| Youtu-GraphRAG | Complementar: modelagem | Esquema de entidades, relações e proveniência | Hierarquia de comunidades não equivale à hierarquia normativa |
| VoG | Complementar: análise de evidências | Auditoria de cadeias de suporte e casos de erro | Verificação por LLM não comprova pertinência temporal |

### Implicações para o desenho experimental

1. **Separar recuperação de geração.** Identificar se os dispositivos necessários foram recuperados antes de interpretar a resposta final.
2. **Preservar proveniência e versões.** Vincular evidências à norma, dispositivo, versão, fonte e metadados temporais. Trata-se de uma escolha de desenho do projeto.
3. **Testar o efeito da data.** Usar famílias de perguntas com datas contrastantes e controles estáveis, mantendo famílias separadas entre desenvolvimento e teste.
4. **Distinguir relações jurídicas.** Não confundir hierarquia normativa, pertencimento estrutural, alteração e regulamentação; documentar quais relações recebem fatores na difusão.
5. **Controlar a comparação.** Manter corpus, embeddings, modelo de geração, orçamento de contexto e configurações comuns. Registrar custo, latência e não convergência, além das métricas de qualidade.

## Experimento alinhado à proposta

A [proposta](../texto-LaTex/proposta-projeto2-qafd-temporal.tex) fixa a pergunta de pesquisa; o [plano de execução e redação](../gestao/PLANO-EXECUCAO-E-REDACAO.md) detalha os controles e as etapas. Os comparadores centrais são:

| Variante | Função |
|---|---|
| V — recuperação vetorial | Referência sem difusão em grafo |
| Q — QAFD-RAG original | Comparador principal para a contribuição |
| QF — QAFD-RAG com filtro temporal | Verificar se o ganho exige mais que filtragem temporal |
| LTH — Legal-QAFD-RAG | Testar fatores de vigência e relações hierárquicas na difusão |

As ablações LT (fator temporal) e LH (fator hierárquico), previstas no plano, ajudam a atribuir o efeito de cada componente. Não se acrescentará um verificador agentivo inspirado em VoG à comparação principal.

**Desfechos de recuperação:** Recall@k de dispositivos-versão, cobertura completa dos suportes, acurácia de versão e contaminação temporal, com regras de cálculo fixadas no protocolo. Fragmentos do mesmo dispositivo-versão devem ser deduplicados; recuperar uma versão correta depois de priorizar uma incorreta não deve ocultar o erro de seleção.

**Desfechos secundários:** correção e fundamentação das respostas. **Desfechos operacionais:** latência, tokens/custo, esforço de construção e convergência. A interpretação deve admitir ganhos, efeitos mistos ou ausência de ganho, sem extrapolar o corpus selecionado.

## Referências

- Dong, J. et al. (2026). *Youtu-GraphRAG: Vertically Unified Agents for Graph Retrieval-Augmented Complex Reasoning*. ICLR.
- Xiang, Z. et al. (2026). *When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation*. ICLR.
- Zhao, W. et al. (2026). *VoG: Enhancing LLM Reasoning through Stepwise Verification on Knowledge Graphs*. ICLR.
- Zhou, Z. et al. (2026). *Query-Aware Flow Diffusion for Graph-Based RAG with Retrieval Guarantees*. ICLR.

As chaves BibTeX correspondentes estão em [referencias-projeto2.bib](../texto-LaTex/referencias-projeto2.bib): `dong2026youtu`, `xiang2026graphragbench`, `zhao2026vog` e `zhou2026qafdrag`.
