# Protocolo experimental — Legal-QAFD-RAG

## Material Passport

- Versão: 0.4, de 05/12/2026; recorte de execução em dois dias autorizado pelo autor; desenvolvimento e teste empíricos concluídos; esta revisão atualiza somente o estado, sem alterar o desenho ou os parâmetros congelados.
- Origem: planejamento experimental com ARS-Codex, conforme as decisões do autor.
- Autoridade de escopo: [proposta](../texto-LaTex/proposta-projeto2-qafd-temporal.tex); organização: [plano de execução e redação](PLANO-EXECUCAO-E-REDACAO.md).
- Evidência disponível: textos obtidos de fontes oficiais, manifesto com hashes e seleção inicial em [dataset](../dataset/README.md).
- Limite de verificação: revisão documental assistida por IA nas datas selecionadas, sem revisão jurídica independente ou revisão humana declarada. Insumos fixados por hash para o piloto de engenharia; código/configuração vinculados ao piloto em `configuracao-congelada.json`, com não convergência declarada; execução final realizada e validada contra o congelamento. Não se afirma validação de todo o histórico.
- Revisão de escopo: [recorte e progresso em 48 horas](recorte-e-progresso-48h.md). As metas anteriores de 40 perguntas e 40–100 unidades foram substituídas pelo conjunto abaixo, antes de qualquer avaliação numérica.

## 1. Pergunta, hipótese e unidade de análise

**Pergunta:** incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?

**Hipótese:** LTH melhora a cobertura dos dispositivos de suporte e a seleção de versões em relação a Q. A comparação LTH × QF verifica se a ponderação acrescenta benefício a um filtro temporal simples. Ganhos são hipóteses; efeitos mistos ou nulos serão reportados.

A unidade documental e de avaliação é **dispositivo-versão**, não a norma inteira nem um fragmento arbitrário. A unidade de análise estatística é a família de perguntas, com seus pares temporais mantidos juntos.

## 2. Corpus mínimo e recorte temporal

### 2.1 Seleção para os dois dias

Arquivos preparados: [corpus](../dataset/corpus.jsonl), [relações](../dataset/relations.jsonl), [desenvolvimento](../dataset/questions-dev.jsonl), [teste](../dataset/questions-test.jsonl) e [manifesto com hashes](../dataset/manifesto-dataset-48h.json). A curadoria inicial e os snapshots foram preservados separadamente.

| Grupo | Unidades selecionadas | Quantidade |
|---|---|---:|
| Constituição | Art. 37, XXI, como contexto/distrator pertinente | 1 |
| Lei nº 8.666 | Arts. 2º e 66; uso antes de 28/06/2023 ou em contrato anterior explicitamente descrito | 2 |
| Lei nº 14.133 | Arts. 1º, 2º, 5º, 12, 20, 28, 29, 190 e 194; arts. 191 e 193, II, nas redações original e da MP nº 1.167 | 13 |
| Decreto nº 10.818 | Arts. 1º a 6º e 8º | 7 |
| Decreto nº 10.947 | Art. 1º integral antes/depois do Decreto nº 11.137; arts. 5º, 6º, 22 e 24 | 6 |
| **Total** | **Dispositivos-versão indexáveis** | **29** |

O Decreto nº 11.137/2022 é a única coleta adicional necessária ao recorte: seu art. 1º acrescenta ao Decreto nº 10.947 a dispensa de cumprimento pelos Comandos militares, preservando o princípio do planejamento; art. 2º e publicação indicam entrada em vigor em 19/07/2022. A publicação original está preservada no [manifesto de fontes do recorte](../dataset/manifesto-recorte-48h.json). Não se adicionou uma busca ampla de novas normas. [Texto oficial do ato modificador](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/decreto/d11137.htm).

As 28 relações anotadas incluem regulamentação, remissões e conectores estruturais. Somente relações explicitamente marcadas admitem o fator hierárquico. `same_norm` não expressa superioridade jurídica, e nenhum desses registros é apresentado como grafo já implementado.

### 2.2 Janela segura e exclusões

A janela documental é **26/01/2022 a 27/06/2023**, com limite superior exclusivo em 28/06/2023. As consultas usam datas afastadas dos dias de mudança. Dados históricos fora da janela são apenas antecedentes necessários à situação descrita.

- Desenvolvimento temporal: 18/07/2022 × 20/07/2022, em torno da inclusão da dispensa para Comandos militares.
- Teste temporal: 15/03/2023 × 15/04/2023, em torno da entrada em vigor da MP nº 1.167. A alteração do art. 191 é reconstruída com caput, incisos e parágrafos; a do art. 193, II, com alíneas. [MP nº 1.167](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/mpv/mpv1167.htm).
- Controles estáveis: 15/08/2022 × 15/04/2023, ou datas da comparação de desenvolvimento.
- Excluídos: efeitos da LC nº 198 a partir de 28/06/2023, perda de eficácia da MP em julho, restaurações de agosto e revogação geral de dezembro. As perguntas não pedem aplicação desses eventos; menções a dezembro são apenas o prazo futuro anunciado pela redação vigente na data consultada, sem aplicar alterações posteriores.

A pendência foi adiada para períodos específicos, não declarada resolvida. [Exclusões registradas](../dataset/curadoria/exclusoes-recorte-48h.json).

Os campos `reviewed_window` limitam o alcance da anotação. Um fim desconhecido/aberto em `valid_to_exclusive` não autoriza uso fora da janela. A avaliação deve rejeitar consultas fora dela. O parágrafo militar restringe aplicabilidade do decreto ao cenário; não revoga a lei nem o princípio do planejamento.

As fontes textuais permanecem majoritariamente as da Câmara, com a publicação original já coletada do Senado para o art. 2º da Lei nº 8.666, a publicação do único ato adicional e reconstruções explicitamente rastreadas. No art. 2º, a diferença editorial “acordo de vontades” na publicação original versus “acordo de vontade” na consolidação motivou selecionar o original; isso não foi tratado como mudança normativa. URNs, fontes complementares e hashes permanecem disponíveis. O [piloto Senado/LexML](../dataset/curadoria/relatorio-piloto-senado.md) continua como evidência de cobertura, não como validação automática dos intervalos.

### 2.3 Metadados obrigatórios

```text
unit_id, norm_id, provision_id, version_id, text,
publication_date, valid_from, valid_to_exclusive, temporal_status,
scenario_conditions, source_id, official_url,
source_snapshot, source_hash, source_locator, text_sha256,
annotation_rationale, annotation_status, reviewer, reviewed_at
```

- Intervalos: início inclusivo, fim exclusivo, no calendário civil brasileiro, com precisão de dia. `null` não será interpretado automaticamente como “desde sempre” ou “para sempre”: `temporal_status` distingue desconhecido de aberto revisado.
- Separar vigência da redação, revogação da norma e aplicabilidade ao cenário. Guardar condições de regime, data de assinatura e opção de contratação quando necessárias.
- A ausência de alterações visíveis numa publicação original não prova vigência ininterrupta. Confirmar o histórico para cada data usada.
- Identificar o fragmento por `unit_id + chunk_id` sem perder o dispositivo-versão. Evitar sobrepor artigo integral e seus incisos como unidades independentes que duplicam o mesmo suporte. Nesta etapa, o art. 193 é recortado apenas no inciso II, com suas alíneas.
- Cabeçalhos, notas editoriais e atos modificadores não podem ser confundidos com o corpo da versão reconstruída.
- O corpus final terá textos relevantes e distratores: outras modalidades, dispositivos vizinhos e versões temporalmente inadequadas. Não montar um corpus exclusivo de respostas corretas.

Relações terão `relation_id`, origem/destino, tipo, direção, fonte/localizador, intervalo e estado da anotação. Os exemplos iniciais estão em [relacoes-candidatas.jsonl](../dataset/curadoria/relacoes-candidatas.jsonl). Na etapa inicial, os extremos são dispositivos lógicos; a materialização em versões exige interseção dos intervalos e conferência da relação naquela data.

## 3. Perguntas e evidências esperadas

O conjunto contém **24 consultas em sete famílias: oito de desenvolvimento e dezesseis de teste**. As famílias têm tamanhos diferentes porque perguntas que compartilham a mesma cadeia/situação foram mantidas juntas, sem simular independência por paráfrases.

| Família | Partição | Consultas | Conteúdo e suportes |
|---|---|---:|---|
| D01-planejamento | Desenvolvimento | 6 | Comandos militares, controle civil e prazo do plano; art. 12 e art. 5º da lei, art. 1º versionado e art. 6º do Decreto nº 10.947 |
| D02-principios | Desenvolvimento | 2 | Controle factual no art. 5º da Lei nº 14.133 |
| T01-transicao | Teste | 4 | Opção de regimes/prazo e entrada em vigor/revogação anunciada; arts. 191, 193, II, e 194 |
| T02-bens | Teste | 6 | Qualidade comum, definição, exceções e planejamento de bens de luxo; art. 20/art. 12 e Decreto nº 10.818 |
| T03-contrato | Teste | 2 | Contrato assinado em 2020: art. 190 e art. 66 da Lei nº 8.666 |
| T04-modalidades | Teste | 2 | Lista das modalidades e critério para pregão: arts. 28 e 29 |
| T05-ambito | Teste | 2 | Controle factual no art. 1º da Lei nº 14.133 |

Cada pergunta já contém cenário, data, conjunto de suportes, alvos de versão, resposta de referência, justificativa e identificação da revisão. Há 20 consultas de composição de evidências e quatro factuais, contando desenvolvimento e teste. As perguntas multi-hop exigem partes complementares da resposta; não basta acrescentar uma citação redundante.

A família temporal de teste explora uma única mudança normativa, a MP nº 1.167. Seus quatro exemplos não são quatro mudanças independentes. A mudança do Decreto nº 11.137 fica somente em desenvolvimento. A interpretação do resultado temporal terá alcance exploratório e restrito a esse evento no teste.

Gabaritos e respostas ficam em arquivos de avaliação, não entram em sementes, elegibilidade ou pesos. Dados textuais podem ser compartilhados entre partições, mas famílias e paráfrases da mesma cadeia ficam juntas. Não se alegará generalização para normas inéditas. O manifesto fixa hashes dos insumos antes da execução; alterações posteriores exigem registrar nova versão e motivo.

## 4. Comparadores e intervenção

| Código | Recuperador | Diferença operacional |
|---|---|---|
| V | Busca vetorial | Similaridade cosseno, mesmos textos e embeddings; sem filtro jurídico. |
| Q | QAFD-RAG original | Difusão sem fatores jurídicos, sobre o grafo base comum. |
| QF | QAFD-RAG com filtro temporal | Elegibilidade por data e cenário antes de sementes e difusão; demais etapas iguais a Q. |
| LTH | Legal-QAFD-RAG | Fatores temporal e hierárquico nos pesos usados pelo roteamento da difusão. |

LT e LH são ablações recomendadas. A ausência delas limita a atribuição individual dos efeitos e será declarada. Todos recebem a mesma pergunta, data e descrição de cenário.

**Elegibilidade de QF:** uma unidade é elegível se a redação corresponde à data pertinente ou se sua aplicação histórica é expressamente autorizada pelo cenário e pelas regras curadas. Para contrato preservado, a data do contrato e o regime informado podem conservar evidências antigas. A função é única e usa apenas consulta e metadados revisados; nunca IDs do gabarito. Casos indeterminados não entram no teste principal. Regras que definem o próprio âmbito, como o art. 1º do Decreto nº 10.947, continuam recuperáveis para explicar uma dispensa; a dispensa pode excluir exigências operacionais do decreto, mas não sua regra de âmbito como evidência da resposta. Nós auxiliares sem intervalo permanecem como conectores; somente unidades elegíveis podem ser semeadas como evidência ou retornar no ranking. Remover incidências de unidades inelegíveis antes de difundir, preservando a correspondência dos IDs. Fatos usados na seleção e no reranking devem possuir ao menos uma passagem de origem elegível; registrar a projeção dessa regra sobre entidades e fatos compartilhados.

**Ponderação candidata a implementar:**

```text
w_LTH(u,v,q) = w_Q(u,v,q) × T(v, data, cenário) × H(u,v,q)
T = 1 se a unidade de destino for elegível; λ se incompatível;
    1 para conector sem intervalo próprio.
H = β para travessia de relação jurídica documentada incidente a uma
    âncora relevante da consulta; 1 nos demais casos.
```

Âncoras são as três maiores sementes de passagem produzidas pela seleção upstream de Q, sem consultar a família ou o gabarito. A ordenação usa peso decrescente e nome do nó para desempate. Aplicar H somente às relações já marcadas `hierarchy_factor_eligible` no corpus: `regulates`, `implements` e `preserves_principle`, todas documentando vínculos explícitos de decreto com lei. Alteração, remissão simples e pertencimento são neutros. A explicitação dos três tipos alinha o texto à anotação que já existia antes da execução. O sentido de travessia e a correspondência das relações com arestas efetivas serão registrados na auditoria da implementação. Se H não puder ser materializado na topologia comum sem outra intervenção, rever o desenho antes do piloto; não adicionar uma heurística oculta de reranking.

Para caber no prazo, os fatores serão **fixados antes das execuções**: `λ = 0.1` e `β = 1.5`. Desenvolvimento servirá a verificar funcionamento, neutralidade e erros, sem busca de hiperparâmetros. Esses valores são escolhas operacionais não otimizadas. Em LT, β = 1; em LH, λ = 1, se houver tempo para as ablações. O modo neutro λ = β = 1 deverá reproduzir Q. Toda mudança de parâmetro será registrada e ocorrerá antes de abrir resultados de teste.

A temporalidade de unidades será projetada nos nós de passagem; entidades compartilhadas não herdam um intervalo arbitrário de um único documento. O fator deve alterar as proporções relativas de roteamento, pois multiplicar todos os pesos de saída pelo mesmo valor pode cancelar após normalização. Essa verificação é requisito antes do piloto. Não se alegará que a extensão mantém as garantias teóricas do artigo.

## 5. Controles de execução

| Item | Regra comum |
|---|---|
| Textos e fragmentação | Mesmo corpus; unidades curtas sem divisão, longas em até 512 tokens, sobreposição de 64; mesmo tokenizador registrado. |
| Embeddings | `jina-v3`, revisão e tarefa de codificação fixadas; mesma normalização e configuração para todos. |
| Extração e geração | `gpt-4o-mini`; mesmo identificador efetivamente usado, prompts e parâmetros compatíveis. Confirmar acesso antes do piloto. |
| Contexto de geração | Máximo de 3.000 tokens incluindo IDs, cabeçalhos e texto de evidência; tokenizador registrado. Instruções e pergunta comuns ficam fora desse teto e são contabilizadas separadamente. |
| Montagem do contexto | Até 10 dispositivos-versão por ordem de recuperação, deduplicados; truncar somente a última unidade para respeitar o teto, registrando o trecho incluído. Sem reposição com evidências do gabarito. |
| Grafo | Mesmo grafo base, extrações, topologia e sementes entre métodos em grafo, salvo remoções de elegibilidade em QF. Metadados ficam inertes em Q. |
| Baseline | Fixar commit do QAFD e auditar diferenças em relação ao artigo. Se forem necessárias arestas curadas adicionais, disponibilizá-las a Q, QF e LTH e declarar Q como algoritmo original em grafo adaptado. |
| Difusão | Mesmos limites e tolerância. 5.000 iterações, epsilon 0.01, alpha 1.5 e esquema multiply, comuns aos três métodos. Todos os casos de desenvolvimento atingiram o limite sem convergir; resultados serão interpretados sob orçamento fixo, sem excluir esses casos. |
| Aleatoriedade | Semente 42 nesta versão reduzida; se a recuperação for determinística, registrar essa condição. Não apresentar variabilidade entre execuções que não foram realizadas. |
| Cache | Compartilhar somente chamadas de entrada idêntica; chave inclui modelo, prompt, parâmetros, pergunta, data, cenário e hashes pertinentes. |
| API e falhas | Mesma política de chamadas; registrar erros e consumo real. Sem reconstruções pagas repetidas apenas para um método. |
| Ambiente | Notebook disponível para Colab + Drive e Conda `qafd-rag`. Piloto efetivamente realizado localmente em CPU no mesmo ambiente Conda, com bibliotecas/tokenizer/commits/revisões registrados. Não alegar execução em GPU ou Colab que não ocorreu. |

Os nomes acima são configurações do protocolo, não garantias de parâmetros CLI já disponíveis. A implementação deverá torná-los verificáveis. O teto de contexto é igual, sem preencher artificialmente contextos curtos para igualar exatamente seu tamanho. Reportar tokens efetivos por método.

## 6. Métricas e regras de cálculo

Converter o ranking de fragmentos numa sequência de `unit_id`, preservando a primeira ocorrência. Avaliar em k = 1, 5 e 10, com Recall@5 e AcuráciaVersão@5 como desfechos coprimários e @10 como análise de sensibilidade.

Para cada consulta q, sejam R_k os primeiros k IDs distintos e S_q a lista de conjuntos suficientes de suporte:

```text
Recall@k(q) = máximo, para G em S_q, de |G ∩ R_k| / |G|
SuporteCompleto@k(q) = 1 se existir G em S_q com G ⊆ R_k; 0 caso contrário.
```

Nenhum G pode ser vazio. A regra de máximo permite respostas por caminhos alternativos preanotados, sem exigir todos os caminhos simultaneamente. Não escolher alternativas após observar resultados.

**AcuráciaVersão@k:** para cada dispositivo-alvo, localizar sua primeira versão no top-k. Recebe 1 se estiver entre as versões aceitáveis anotadas e 0 se ausente ou inadequada. Fazer a média dos alvos por consulta. Recuperar a versão correta abaixo de uma incorreta não repara esse erro de prioridade.

**ContaminaçãoTemporal@k:** número de unidades retornadas incompatíveis com data e cenário dividido pelo número efetivamente retornado, até k. Ranking vazio recebe valor não definido, com contagem de rankings vazios separada; não premiar ausência de recuperação como contaminação zero. Unidades históricas pertinentes ao cenário não são contaminantes. Indeterminadas serão reportadas separadamente e resolvidas antes de compor o resultado principal.

Calcular primeiro a média das consultas de cada família e depois a macro-média entre famílias, dando o mesmo peso às cinco famílias de teste. Reportar também a média por consulta como análise secundária, identificada, pois os tamanhos das famílias diferem. Reportar também cobertura dos suportes no contexto efetivamente enviado à geração; a implementação usa uma regra conservadora de unidade integralmente incluída, sem contar a unidade truncada como suporte completo. A inspeção manual de trechos mínimos não foi realizada. O simples ID no cabeçalho não comprova cobertura.

**Falhas:** uma tentativa de recuperação sem resultado por erro conta como ranking vazio nas métricas de cobertura e versão, com flag de falha. Calcular também análise somente das execuções bem-sucedidas, identificada como secundária. Não convergência com ranking disponível mantém suas métricas e flag; nenhuma exclusão seletiva.

**Geração, secundária:** avaliar Q e LTH com a mesma rubrica: resposta correta, adequação temporal, cobertura e afirmações sustentadas pelas citações. Usar julgamento documental, com método oculto quando viável; juiz LLM não substitui o suporte anotado. Registrar latência de indexação/recuperação/geração separadamente, tokens, custo medido e não convergência.

## 7. Análise e congelamento

Comparações pareadas: LTH − Q e LTH − QF, sem selecionar apenas consultas favoráveis. Separar multi-hop/factual, mudança temporal/controle estável e pares com mudança de cenário. Apresentar média, diferenças por família e regressões. Havendo aleatoriedade, agregar primeiro as sementes da mesma consulta.

A análise principal será descritiva e pareada, sem testes de significância ou intervalos apresentados como evidência robusta. Há apenas cinco famílias no teste e uma família temporal. Não tratar paráfrases, pares ou sementes como observações independentes. Resultados não sustentam generalização para todo o direito brasileiro.

A hipótese recebe apoio empírico quando a comparação apresenta diferenças positivas nos dois desfechos coprimários e não depende apenas de um caso, de contexto adicional ou de exclusão de falhas. Melhorar apenas um desfecho é resultado misto. Não superar QF limita a evidência de vantagem sobre filtragem. Apresentar valores e incerteza sem converter esse critério descritivo em teste de significância.

### Portas de avanço

- [ ] Textos e históricos revisados; intervalos e aplicabilidade dos casos de teste resolvidos.
- [x] Respostas e suportes preparados por revisão documental assistida; famílias separadas e hashes dos insumos fixados antes das execuções. Sem revisão independente declarada.
- [ ] Q auditado; topologia e extrações comuns documentadas.
- [x] Modo neutro reproduziu Q nas oito consultas; testes controlados demonstraram alteração das proporções reais de roteamento pelos fatores.
- [x] Métricas verificadas com duplicatas, versão incorreta antes da correta, ranking vazio, contexto truncado e famílias de tamanhos diferentes.
- [x] Piloto real somente em desenvolvimento concluído; parâmetros, tolerância e não convergência registrados no manifesto e no [relatório](resultado-piloto-desenvolvimento.md).
- [ ] Manifesto final com hashes do corpus, relações, perguntas, código, prompts e configuração.
- [x] Teste executado uma vez após congelamento, sem alteração de insumos ou parâmetros; [resultado e auditoria](resultado-teste-final.md).

**Próxima ação:** redigir os resultados do [teste final](resultado-teste-final.md), preservando o desenho congelado e suas limitações. A ampliação das fontes e os períodos controversos continuam adiados. LTH melhorou sobre Q nos desfechos principais, mas não superou QF; todos os casos de difusão foram mantidos apesar da não convergência.
