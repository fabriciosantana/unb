# Plano de execução e redação do Legal-QAFD-RAG

Data: 05/12/2026 · Versão: 1.4 · Situação: E1–E6 executadas no recorte documentado; primeira versão de E7 redigida e compilada; revisão do autor e E8 pendentes.

**Atualização de prazo:** o autor informou dois dias para entregar. A execução passa a seguir o [recorte de 48 horas e avaliação do progresso](recorte-e-progresso-48h.md) e o [protocolo v0.2](protocolo-experimental.md). As metas de 40–100 unidades, 40 consultas e doze dias abaixo ficam preservadas como planejamento inicial para comparação, não como exigência da execução atual. O núcleo atual tem 29 unidades e 24 consultas; E4 foi integrado e E5 foi executado, com limitações no [relatório de desenvolvimento](resultado-piloto-desenvolvimento.md); E6 também foi concluída no [teste final](resultado-teste-final.md); A primeira versão de E7 está [redigida e compilada em sete páginas](../texto-LaTex/artigo-legal-qafd-rag.tex), com [verificação de redação](redacao-artigo-ars.md). Revisão do autor e E8 permanecem pendentes.

Este plano organiza a implementação, a avaliação e a redação do Projeto Individual 2 de Redes Neurais e Aprendizado Profundo, UnB, 2026/2. O escopo é o da [proposta de pesquisa](../texto-LaTex/proposta-projeto2-qafd-temporal.tex), confirmado pelo autor: recuperação de dispositivos normativos em perguntas multi-hop com data de referência, incorporando vigência e relações hierárquicas à difusão do QAFD-RAG.

## 1. Registro de configuração e decisões

### Material Passport

- Origem: ARS-Codex, planejamento experimental e arquitetura do artigo, aplicados nesta sessão.
- Data de origem: 2026-12-05.
- Base documental: proposta em LaTeX, [enunciado](../projeto2-rnap-2026_2.pdf), [README](../README.md), [bibliografia](../texto-LaTex/referencias-projeto2.bib), [fichamento](../fichamentos/fichamento-artigos-graph-rag.md) e código local do QAFD-RAG.
- Estado de verificação: plano documental; hipóteses, extensão proposta e ganhos experimentais não verificados. Não houve auditoria bibliográfica completa nem revisão independente nesta etapa.
- Limite desta versão: consolidar o plano, sem executar experimentos ou redigir resultados.

### Decisões fixadas pelo escopo

| Item | Definição |
|---|---|
| Pergunta | Incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto? |
| Domínio | Dispositivos selecionados da legislação federal de licitações, conforme a proposta. |
| Fontes iniciais previstas | Art. 37, XXI, da Constituição; dispositivos das Leis nº 8.666/1993 e nº 14.133/2021; atos regulamentares selecionados. A lista de dispositivos e versões será fechada na curadoria. |
| Intervenção | Ajustar os pesos usados na difusão com fatores temporais e de relações hierárquicas documentadas. |
| Comparação principal | Recuperador QAFD-RAG original × Legal-QAFD-RAG, em condições controladas. |
| Desfechos centrais | Recall@k dos dispositivos de suporte e acurácia da versão recuperada. |
| Produto | Artigo empírico em português, formato de conferência, acompanhado de código e evidências reproduzíveis. |

### Parâmetros de trabalho propostos, ainda sujeitos ao piloto

- Corpus inicial: aproximadamente 40–100 unidades dispositivo-versão; o limite real dependerá das cadeias necessárias às perguntas e do esforço de anotação.
- Avaliação: 20 famílias de perguntas, cada uma com duas datas, totalizando 40 consultas. Cinco famílias para desenvolvimento e quinze para teste: 10 e 30 consultas, respectivamente.
- Distribuição: privilegiar perguntas multi-hop e manter um pequeno estrato factual para diagnóstico. A composição exata será registrada antes da avaliação final.
- Contexto de geração: teto inicial de 3.000 tokens de evidência por pergunta; mesmo procedimento de montagem para todos os métodos.
- Embeddings: `jina-v3`; geração e extração: `gpt-4o-mini`, conforme a configuração já explorada. Confirmar acesso e compatibilidade antes do piloto e registrar as versões efetivamente utilizadas.
- Execução: Python em ambiente Conda no Colab, com persistência no Drive; dependências e commit do QAFD-RAG fixados após o piloto.
- Prazo final e teto financeiro: ainda não informados. O cronograma é relativo; custos serão estimados com o corpus preparado e o uso medido no piloto.

Essas quantidades são metas de viabilidade para a disciplina, não resultado de cálculo de poder estatístico. Alterações posteriores ao congelamento deverão ser registradas como desvios do protocolo.

## 2. Hipótese e contribuição a demonstrar

**Hipótese principal:** em perguntas multi-hop com referência temporal, a combinação de vigência e relações hierárquicas na difusão aumenta a cobertura das evidências corretas e a acurácia da versão recuperada em relação ao QAFD-RAG original.

**Pergunta de controle:** eventual ganho permanece quando o comparador já aplica um filtro temporal simples?

**Contribuição escolhida na proposta:** uma adaptação dos pesos da difusão para o domínio jurídico-temporal, acompanhada de avaliação controlada. A curadoria do corpus e o conjunto de referência serão artefatos do experimento; não serão apresentados como um benchmark jurídico abrangente.

O artigo poderá concluir por ganho, ausência de ganho ou resultado misto. Usar mais contexto, melhorar apenas o prompt ou mostrar um grafo visualmente organizado não demonstra a hipótese de recuperação. A extensão também não herda automaticamente as garantias teóricas do artigo original.

## 3. Corpus e conjunto de referência

### 3.1 Unidade documental e proveniência

A unidade lógica será uma versão de dispositivo, identificada por `norma + dispositivo + versão`. Se o texto exigir divisão, os fragmentos preservarão esse identificador. Para avaliar a recuperação por dispositivo-versão, repetidos fragmentos serão deduplicados, mantendo a ordem da primeira ocorrência.

Metadados mínimos:

```text
unit_id, norm_id, provision_id, version_id, text,
publication_date, valid_from, valid_to_exclusive,
scenario_conditions, hierarchy_relations,
official_url, source_snapshot, source_hash,
annotation_rationale, annotation_status
```

As fronteiras temporais serão explicitadas com início inclusivo e fim exclusivo. Intervalos desconhecidos serão sinalizados, nunca preenchidos silenciosamente. Quando aplicabilidade depender de regime ou de outra condição, essa condição integrará o cenário da pergunta e a anotação; a data sozinha não resolverá o caso.

A curadoria deverá conferir textos e histórico em fontes oficiais, distinguir publicação, vigência e aplicabilidade e preservar versões revogadas necessárias a consultas históricas. Os dispositivos centrais do teste terão anotação temporal completa e revisada; casos não resolvidos ficarão fora da avaliação principal ou serão tratados separadamente.

As relações serão explícitas e rastreáveis, por exemplo, fundamento constitucional e regulamentação. A hierarquia não será reduzida a uma regra de que toda norma de nível superior deve ocupar o topo do ranking.

### 3.2 Construção das perguntas

Cada pergunta terá, no mínimo:

```text
question_id, family_id, split, question, reference_date,
scenario, category, gold_support_ids,
version_targets, reference_answer, annotation_rationale
```

- `gold_support_ids`: conjunto revisado de unidades dispositivo-versão suficientes para a resposta; alternativas equivalentes deverão ser explicitadas antes da avaliação.
- `version_targets`: dispositivos de interesse e versões aceitáveis para medir seleção de versão.
- `family_id`: reúne perguntas que compartilham situação, redação-base ou cadeia de evidências; toda a família fica em uma única partição.
- Perguntas multi-hop deverão requerer a combinação de pelo menos duas evidências complementares. Apenas mencionar duas normas não basta para classificar uma pergunta como multi-hop.

Construir o corpus e as evidências de referência conjuntamente, garantindo que as respostas possíveis estejam documentadas. Incluir distratores: versões inadequadas à data, dispositivos semelhantes e regulamentações relacionadas que não respondem à consulta. Não selecionar apenas evidências corretas para o corpus.

Os pares temporais conterão casos em que a evidência esperada muda e controles em que ela permanece estável. Data, cenário e resposta esperada devem ser compatíveis segundo a curadoria, sem pressupor que qualquer mudança de data implica mudança de resposta.

### 3.3 Separação entre desenvolvimento e teste

Usar desenvolvimento para ajustar fatores, limites de difusão e montagem de contexto. Congelar o teste antes desses ajustes. As anotações de referência serão acessadas apenas pela avaliação, nunca pelo cálculo de sementes, pesos ou rankings dos métodos.

## 4. Métodos e comparação controlada

### 4.1 Matriz experimental

| Código | Método | Papel |
|---|---|---|
| V | Busca vetorial sobre as mesmas unidades | Referência simples. |
| Q | QAFD-RAG original | Comparador principal. |
| QF | QAFD-RAG com filtro temporal | Controle para avaliar se basta filtrar o corpus elegível pela data e pelo cenário. |
| LTH | Legal-QAFD-RAG com fatores temporal e hierárquico | Método proposto. |
| LT | Legal-QAFD-RAG apenas temporal | Ablação recomendada. |
| LH | Legal-QAFD-RAG apenas hierárquico | Ablação recomendada. |

O núcleo mínimo contém V, Q, QF e LTH. Incluir LT e LH é recomendado para atribuir efeitos aos componentes; se forem omitidos por tempo ou custo, declarar que não foi possível isolar cada contribuição.

O filtro de QF usará somente metadados do corpus e campos da consulta disponíveis aos demais métodos. A política de elegibilidade deverá lidar com referências históricas e condições de regime sem consultar o gabarito. Sua posição no fluxo — antes das sementes e da difusão — ficará documentada.

### 4.2 Implementação da ponderação

Formalização de trabalho, a detalhar e congelar no protocolo:

```text
peso_legal(u,v,q,t) = peso_QAFD(u,v,q)
                    × fator_temporal(u,v,t,cenário)
                    × fator_hierárquico(u,v,q)
```

Os fatores deverão ser finitos e não negativos, com modo neutro igual a 1. Definir penalidades temporais suaves como primeiro candidato, para preservar a possibilidade de alcançar referências históricas. A função de hierarquia usará tipos de relação documentados e relevância para a consulta, sem favorecer indiscriminadamente toda norma superior.

A forma exata dos fatores, seus hiperparâmetros e uma pequena grade de candidatos serão escritos antes do piloto. O conjunto de teste não poderá orientar a escolha. O plano não fixa uma fórmula jurídica de aplicabilidade antes da curadoria.

No código local consultado, a difusão normaliza os pesos entre vizinhos ao distribuir fluxo. Portanto, multiplicar todas as arestas de saída pelo mesmo fator pode cancelar o efeito. O teste da extensão deverá verificar que ela altera as proporções de roteamento nos casos pretendidos, e não apenas os pesos registrados.

### 4.3 Condições comuns

- Mesmo corpus textual, segmentação, modelo e configuração de embeddings.
- Mesmo grafo base nos métodos em grafo. Se a anotação hierárquica exigir novas arestas, todos esses métodos receberão a mesma topologia; Q ignorará os fatores jurídicos. Documentar essa decisão ao descrever o baseline.
- Mesma pergunta, data e descrição de cenário. O método proposto não recebe informações de referência indisponíveis aos comparadores.
- Mesmo algoritmo de sementes e seleção de fatos entre Q, LT, LH e LTH; reusar resultados comuns em cache quando os inputs forem idênticos.
- Mesmos limites de iteração e critérios de parada entre métodos de difusão. QF muda apenas a elegibilidade definida no protocolo.
- Recuperação avaliada em k = 1, 5 e 10, com resultados principais em 5 e 10.
- Mesmo teto de tokens, ordem de montagem, deduplicação e prompt de geração. Não completar contexto truncado com mais texto apenas para um método.
- Registrar contexto efetivamente fornecido e avaliar também sua cobertura: uma evidência recuperada em top-10 pode ficar fora do contexto final.
- Separar a latência de carregamento/indexação da latência de recuperação e geração.

Verificar correspondência entre artigo e implementação antes de chamar Q de baseline original. Fixar o commit e descrever eventuais diferenças. Não apresentar um resultado adaptado ao novo corpus como reprodução integral dos benchmarks publicados.

## 5. Métricas e análise

### 5.1 Recuperação

Para cada consulta, converter os resultados em uma sequência de IDs dispositivo-versão, deduplicada por primeira ocorrência. Seja G o conjunto de suporte e R_k o conjunto dos k primeiros resultados:

```text
Recall@k = |G ∩ R_k| / |G|
SuporteCompleto@k = 1 se todas as evidências necessárias estiverem em R_k; 0 caso contrário.
```

Caso existam caminhos de resposta alternativos, anotá-los como conjuntos suficientes e fixar antecipadamente a regra de cálculo; não exigir simultaneamente evidências de alternativas equivalentes. Nenhuma consulta respondível terá G vazio.

**AcuráciaVersão@k:** para cada dispositivo-alvo anotado, verificar se a primeira versão desse dispositivo entre os k resultados é aceitável para a consulta. Ausência do dispositivo ou primeira versão inadequada recebe 0. Calcular a proporção por consulta e depois a média entre consultas. Essa métrica penaliza a versão errada acima da correta, mesmo quando o Recall@k encontra a correta em posição inferior.

**Contaminação temporal:** proporção de unidades recuperadas incompatíveis com a data e o cenário, considerando a função que cumprem na evidência. Uma versão revogada hoje não é automaticamente incorreta para uma pergunta histórica. Julgamentos indeterminados serão informados separadamente.

Reportar também SuporteCompleto no contexto final de geração, falhas de API e proporção de consultas com não convergência. Scores do recuperador não serão tratados como probabilidades de verdade.

### 5.2 Geração e fundamentação

Avaliar as respostas de Q e LTH no mesmo teste, com rubrica curta: correção factual, adequação temporal, cobertura da resposta e sustentação das afirmações pelas citações. A avaliação humana deve consultar as fontes e, quando viável, ocultar o método que produziu a resposta. Se houver somente um avaliador, declarar essa limitação.

Um juiz LLM poderá complementar a análise, mas não substituirá o gabarito de recuperação nem a validação documental. A geração será análise secundária: o desfecho principal do projeto continua sendo recuperação.

### 5.3 Estratégia analítica

1. Executar os métodos sobre as mesmas consultas e produzir diferenças pareadas, principalmente LTH − Q e LTH − QF.
2. Apresentar resultados por consulta e agregados, separando perguntas simples e multi-hop, pares com mudança temporal e controles estáveis.
3. Se a difusão variar com a semente, usar três sementes predefinidas para todos os métodos em grafo; reportar variação sem tratar repetições como novas perguntas independentes.
4. Quando calcular intervalos de confiança exploratórios por bootstrap, reamostrar famílias completas, preservando seus pares temporais. O tamanho amostral é o de famílias, não consultas × sementes.
5. Não depender apenas de significância estatística. Reportar magnitude da diferença, casos resolvidos, regressões e incerteza; a amostra pequena limita generalização.
6. Manter falhas e não convergência identificadas. Não excluir seletivamente consultas ou comparar apenas o subconjunto favorável a um método.

O resultado será considerado favorável à hipótese quando houver melhora conjunta e interpretável de cobertura e seleção de versão no teste. Melhora de uma métrica acompanhada de piora de outra será tratada como resultado misto. Melhorar sobre Q sem superar QF limita a evidência de vantagem da ponderação sobre um filtro simples.

## 6. Etapas, entregáveis e critérios de avanço

Todos os caminhos abaixo que ainda não existem são entregáveis planejados, não comandos ou artefatos já implementados.

| Etapa | Trabalho | Entregável planejado | Critério de conclusão |
|---|---|---|---|
| E1 — Protocolo | Definir fatores, métricas, elegibilidade temporal, modelos, contexto e limites. | `gestao/protocolo-experimental.md` | Definições operacionais completas e revisadas pelo autor. |
| E2 — Curadoria | Selecionar fontes e versões; anotar relações e cenários. | `dataset/corpus.jsonl`, `dataset/relations.jsonl`, manifesto | IDs únicos, fontes rastreáveis e anotações dos casos de teste resolvidas. |
| E3 — Referência | Escrever famílias, pares temporais, evidências e respostas. | `dataset/questions-dev.jsonl`, `dataset/questions-test.jsonl` | Evidências presentes no corpus; partições por família; teste congelado. |
| E4 — Implementação | Construção comum, métodos V/Q/QF/LTH, ablações e avaliação em lote. | `src/legal_qafd/`, `notebooks/Legal_QAFD_RAG.ipynb` | Cada método produz rankings com IDs e contexto auditável. |
| E5 — Piloto | Testar só desenvolvimento, medir uso e corrigir implementação. | Manifesto do piloto, configurações e resumo de erros | Pipeline executável em sessão limpa; parâmetros e orçamento congelados. |
| E6 — Avaliação | Executar teste, calcular métricas e revisar respostas/casos. | `results/`, tabelas e figuras | Resultados brutos rastreáveis e comparação pareada completa. |
| E7 — Artigo | Integrar método, resultados, discussão e referências. | `texto-LaTex/artigo-legal-qafd-rag.tex` | PDF entre 6 e 8 páginas, sem resultados presumidos ou referências pendentes. |
| E8 — Entrega | Revisão, relatório de IA, apresentação e reprodução. | Relatório de IA, quatro slides, README final | Pacote reproduzível, revisão concluída e ensaio em até cinco minutos. |

Fluxo principal: E1 → E2/E3 → E4 → E5 → E6 → E7 → E8. Literatura e documentação de IA começam em E1; a estrutura do artigo pode ser preparada em paralelo. Não é necessário esperar os experimentos para organizar a redação.

### Verificações essenciais antes de E6

- Fronteiras temporais e condições de cenário verificadas em casos conhecidos.
- Metadados ausentes geram sinalização explícita, sem adivinhar vigência.
- Fatores neutros reproduzem Q com as mesmas entradas e semente, dentro de tolerância numérica declarada.
- Um grafo controlado mostra alteração real do roteamento quando um fator muda.
- Cache de pesos é isolado por consulta/data; consultas históricas sucessivas não compartilham pesos indevidos.
- Gold não é lido pela recuperação; snippets e IDs retornados pertencem ao corpus congelado.
- Métricas conferidas em exemplos pequenos, incluindo versão errada acima da certa e fragmentos duplicados.
- Não convergência, exceções e custos são registrados por método e consulta.

O limite de execução de cada etapa será estimado com o piloto. Processos terão progresso, log e cancelamento; experimentos com falha não serão repetidos automaticamente com novas configurações.

## 7. Plano de redação do artigo

### 7.1 Estrutura e orçamento de espaço

Alvo: aproximadamente 7,5 páginas compiladas, incluindo figuras e referências. A paginação do PDF prevalece sobre qualquer estimativa de palavras. O formato seguirá o modelo IEEE conferência em duas colunas, com referências ABNT autor-data conforme o enunciado da disciplina.

| Seção | Páginas previstas | Propósito e conteúdo | Evidência necessária |
|---|---:|---|---|
| Título, resumo e palavras-chave | 0,50 | Identificar problema, método, desenho e achado principal. Redigir o resumo por último. | Resultado efetivamente medido; não antecipar ganho. |
| 1. Introdução | 0,75 | Delimitar o problema temporal, apresentar pergunta e contribuição escolhida. | Proposta, exemplo documental revisado e artigo QAFD-RAG. |
| 2. Trabalhos relacionados | 0,75 | Explicar recuperação em grafo e avaliação; diferenciar a extensão do trabalho original. | QAFD-RAG e GraphRAG-Bench em suas versões publicadas na ICLR 2026. |
| 3. Metodologia | 1,75 | Corpus/versionamento, representação, fatores, comparação e controles. Incluir a fórmula e um exemplo do fluxo. | Protocolo congelado, fontes oficiais, código e manifesto. |
| 4. Experimentos e resultados | 2,00 | Descrever conjunto de referência, parâmetros, métricas e comparações; apresentar ganhos e regressões. | Arquivos brutos, tabelas e figuras calculados a partir de E6. |
| 5. Discussão e limitações | 0,75 | Interpretar contribuição dos fatores, vantagem sobre filtro e limites de validade. | Ablações, erros documentados e incerteza. |
| 6. Conclusão | 0,25 | Responder à pergunta no alcance do experimento e indicar o próximo passo. | Síntese coerente com as métricas e limitações. |
| Referências | 0,75 | Referências completas, consistentes com as citações. | Bibliografia verificada e fontes realmente utilizadas. |
| **Total previsto** | **7,50** | | |

O problema leva ao método; o método define o que será medido; os resultados apresentam essas medidas; a discussão interpreta o que elas permitem concluir. Evitar fundamentação genérica extensa sobre LLMs que retire espaço da inovação e da avaliação.

### 7.2 Figuras e tabelas prioritárias

1. Figura do fluxo: pergunta/data → pesos semânticos → fatores jurídicos → difusão → evidências/contexto.
2. Tabela de corpus e conjunto de referência: unidades, versões, relações, famílias e partições.
3. Tabela principal: Recall@5/@10, SuporteCompleto e AcuráciaVersão, por método.
4. Figura ou tabela compacta de ablações e diferenças pareadas.
5. Dois casos documentados: melhoria e regressão/ausência de melhoria. Se não houver melhoria, escolher casos que expliquem o resultado observado.

As figuras científicas serão geradas de arquivos de resultados, com scripts reproduzíveis; imagens do Gephi serão ilustrativas, não evidência de superioridade do método.

### 7.3 Correspondência entre afirmação e evidência

| Afirmação possível | Evidência exigida antes de escrevê-la como resultado |
|---|---|
| A extensão melhora a recuperação | Diferença pareada de Recall e SuporteCompleto no teste. |
| A extensão seleciona versões melhores | AcuráciaVersão e análise dos erros temporais. |
| A ponderação agrega ao filtro simples | Comparação LTH × QF nas mesmas condições. |
| Hierarquia contribui para o ganho | Ablação LT × LTH, com condições comuns. |
| Vigência contribui para o ganho | Ablação LH × LTH, com condições comuns. |
| As respostas ficam mais fundamentadas | Rubrica documental e conferência das citações de Q × LTH. |
| O método é viável no experimento | Uso de tokens, tempo e recursos efetivamente registrados. |

Não alegar superioridade geral em direito, validade jurídica das respostas ou manutenção das garantias teóricas originais a partir deste estudo controlado.

### 7.4 Ordem prática de escrita

1. Durante E1: montar o esqueleto do artigo e registrar o uso de IA.
2. Durante E2/E3: redigir corpus, anotações, perguntas e métricas.
3. Durante E4/E5: redigir método e setup; ajustar o texto ao que foi realmente implementado.
4. Após E6: preencher resultados diretamente das saídas calculadas.
5. Redigir discussão, conclusão e introdução final; verificar correspondência entre afirmações e evidências.
6. Escrever resumo; revisar citações, referências, paginação e consistência de nomes/parâmetros.

A bibliografia central será QAFD-RAG e GraphRAG-Bench. O fichamento foi alinhado a esse recorte. Outras referências da ICLR poderão entrar apenas se necessárias, respeitando a seleção de 1–4 artigos correlatos do enunciado. Verificar PDFs publicados e metadados antes da redação final; não tratar o fichamento como substituto da leitura das fontes.

## 8. Organização prevista e reprodução

```text
projeto-02-Legal-QAFD-RAG/
├── README.md
├── gestao/
│   ├── PLANO-EXECUCAO-E-REDACAO.md
│   └── protocolo-experimental.md
├── dataset/                                # corpus pequeno e anotações versionados
├── src/legal_qafd/                          # integração e extensão a implementar
├── notebooks/
│   ├── QAFD_RAG.ipynb                       # referência atual
│   └── Legal_QAFD_RAG.ipynb                 # a produzir
├── results/                                 # resultados, manifestos e análises auditáveis
├── fichamentos/
└── texto-LaTex/
    ├── proposta-projeto2-qafd-temporal.tex
    ├── artigo-legal-qafd-rag.tex             # primeira versão compilada
    ├── relatorio-uso-ia.tex                 # 2 páginas técnicas + declaração
    ├── referencias-projeto2.bib
    ├── figuras/                             # figura do teste final
    ├── out/
    └── aux/
```

O `.gitignore` atual ignora pastas chamadas `data/` e `runs/`; por isso, os insumos pequenos da avaliação usarão `dataset/` e as saídas auditáveis usarão `results/`. Grafos volumosos e caches podem permanecer no Drive, acompanhados de manifesto e procedimento de reconstrução.

Registrar commit do código, revisão/hash das fontes, corpus, perguntas, prompts, parâmetros e ambiente. O notebook do Colab deve executar a integração versionada e permitir reconstruir resultados a partir dos insumos publicados. Não depender de um arquivo existente somente na VM temporária.

## 9. Relatório de IA e apresentação

Manter desde o início um registro com ferramenta/modelo efetivamente usado, data, finalidade, entrada relevante, saída aproveitada, validação humana e limitações. Separar uso de IA como componente do sistema de uso como apoio a planejamento, programação e redação. Esse registro sustentará o relatório de duas páginas; não inventar versões ausentes do histórico.

Apresentação de quatro slides:

1. Problema, exemplo temporal e pergunta.
2. Método e diferença em relação ao QAFD-RAG original.
3. Desenho experimental e resultado principal.
4. Conclusão, limitações e disponibilidade dos artefatos.

Ensaio alvo de cinco minutos; exemplo e resultado devem ser legíveis sem demonstração ao vivo.

## 10. Sequência de execução e conclusão da entrega

| Período relativo | Foco | Escrita em paralelo |
|---|---|---|
| Dias 1–2 | E1: protocolo; início da curadoria e auditoria do baseline. | Esqueleto e delimitação da introdução. |
| Dias 3–4 | E2/E3: corpus e conjunto de referência. | Corpus, anotações e métricas. |
| Dias 5–6 | E4: métodos e avaliação automatizada. | Método e setup. |
| Dia 7 | E5: piloto de desenvolvimento e congelamento. | Revisão de método e parâmetros. |
| Dias 8–9 | E6: teste e análise. | Resultados, figuras e casos. |
| Dias 10–11 | E7: integração do artigo e revisão. | Discussão, conclusão, resumo e referências. |
| Dia 12 | E8: PDFs, reprodução e apresentação. | Relatório de IA e revisão final. |

O calendário é uma proposta de organização, dependente da disponibilidade do autor e da complexidade da curadoria. Com menos tempo, reduzir corpus e famílias antes de executar o teste, mantendo comparação controlada, gabarito e rastreabilidade. Não usar todo o acervo legislativo como condição para entregar a disciplina.

### Critérios finais de conclusão

- [ ] Escopo e hipótese consistentes entre proposta, protocolo, implementação e artigo.
- [ ] Corpus e referências temporais verificáveis, com conjunto de teste congelado.
- [ ] Comparação Q × LTH e controle QF executados e documentados; omissões de comparadores/ablações declaradas.
- [ ] Mesmos modelos e orçamento de contexto efetivamente aplicados.
- [ ] Métricas reproduzíveis, falhas visíveis e análise de pelo menos dois casos.
- [x] Primeira versão do artigo compilada em sete páginas, incluindo figuras e referências; revisão do autor pendente.
- [x] Relatório de uso de IA compilado: duas páginas técnicas e uma declaração pessoal adicional, conforme orientação posterior do docente; conferência/assinatura pendente.
- [ ] Quatro slides e ensaio de cinco minutos concluídos.
- [ ] Repositório e instruções citados no artigo, com dependências e versões registradas.

**Próxima ação:** conferir e assinar a declaração do relatório de IA e preparar os quatro slides. O autor informou ter concluído a revisão humana do código, dados, gabaritos, resultados e referências; essa confirmação pessoal não constitui revisão jurídica independente. Não ampliar as fontes, retomar períodos controversos ou ajustar fatores pelos resultados de teste.
