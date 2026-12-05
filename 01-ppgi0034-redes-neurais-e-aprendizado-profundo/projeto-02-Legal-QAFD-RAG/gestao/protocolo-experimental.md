# Protocolo experimental — Legal-QAFD-RAG

## Material Passport

- Versão: 0.1, de 05/12/2026; estado: preparação, sem teste final ou resultados.
- Origem: planejamento experimental com ARS-Codex, conforme as decisões do autor.
- Autoridade de escopo: [proposta](../texto-LaTex/proposta-projeto2-qafd-temporal.tex); organização: [plano de execução e redação](PLANO-EXECUCAO-E-REDACAO.md).
- Evidência disponível: textos obtidos de fontes oficiais, manifesto com hashes e seleção inicial em [dataset](../dataset/README.md).
- Limite de verificação: fontes e recortes iniciais conferidos nesta etapa; histórico completo, condições de aplicabilidade e gabaritos aguardam revisão. Os registros de curadoria não são um corpus de teste validado.

## 1. Pergunta, hipótese e unidade de análise

**Pergunta:** incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?

**Hipótese:** LTH melhora a cobertura dos dispositivos de suporte e a seleção de versões em relação a Q. A comparação LTH × QF verifica se a ponderação acrescenta benefício a um filtro temporal simples. Ganhos são hipóteses; efeitos mistos ou nulos serão reportados.

A unidade documental e de avaliação é **dispositivo-versão**, não a norma inteira nem um fragmento arbitrário. A unidade de análise estatística é a família de perguntas, com seus pares temporais mantidos juntos.

## 2. Corpus mínimo e recorte temporal

### 2.1 Núcleo selecionado

O inventário com IDs e recortes está em [unidades-candidatas.jsonl](../dataset/curadoria/unidades-candidatas.jsonl). Incluem-se somente os trechos selecionados; baixar uma norma completa para proveniência não significa indexá-la integralmente.

| Norma | Dispositivos inicialmente selecionados | Versões e função |
|---|---|---|
| Constituição de 1988 | Art. 37, XXI | Texto de origem; fundamento constitucional, controle estável. |
| Lei nº 8.666/1993 | Arts. 1º, 2º, 22 e 66 | Recortes da consolidação oficial; regime anterior, modalidades e execução contratual. A redação histórica de cada recorte precisa ser confirmada para as datas das perguntas. |
| Lei nº 14.133/2021 | Arts. 1º, 2º, 5º, 12, 20, 28, 29, 190, 191, 193 e 194 | Texto original dos dispositivos selecionados; art. 193, II, também nas redações da MP nº 1.167/2023 e da LC nº 198/2023. Art. 191 requer reconstrução adicional do histórico antes de integrar o teste. |
| Decreto nº 10.818/2021 | Arts. 1º a 6º e 8º | Regulamentação do art. 20: âmbito, classificação, exceções, vedação, planejamento e vigência. |
| Decreto nº 10.947/2022 | Art. 1º, caput; arts. 5º, 6º, 22 e 24 | Regulamentação do art. 12, VII: objetivos, elaboração, transição e vigência. O parágrafo único posterior do art. 1º não integra o recorte inicial. |
| LC nº 198/2023 | Arts. 3º e 4º | Fonte da alteração do art. 193, II, e de sua entrada em vigor. |
| MP nº 1.167/2023 | Redação do art. 193, II, inserida pelo art. 1º; art. 3º | Fonte da etapa intermediária do histórico; não omitir sua passagem entre a redação original e a LC. |

Os arts. 3º e 4º da LC e o art. 3º da MP ficam inicialmente como apoio documental, fora da indexação, evitando duplicar o inciso reconstruído. A LC é usada como ato modificador; sua espécie não determina uma superioridade geral sobre leis ordinárias. Alteração, regulamentação e fundamento constitucional serão relações diferentes.

Recorte de perguntas: **01/04/2021 a 31/12/2024**, com eventos anteriores apenas quando necessários ao cenário, como assinatura de contrato em 2020. O núcleo é uma seleção de partida, menor que a meta de 40–100 unidades do plano. Expandir apenas para completar suportes, versões e distratores necessários às famílias; registrar a lista final antes do teste.

### 2.2 Fontes e histórico

Política de fontes: Senado/Normas.leg.br será a fonte preferencial para estrutura e histórico quando a cobertura for verificada no piloto; LexML servirá à identificação por URN e descoberta de publicações; Câmara e Planalto apoiarão a conferência e a cobertura complementar. A coleta local disponível continua sendo a da Câmara, agora em `dataset/fontes/camara/`, preservando publicações originais quando disponíveis; a Lei nº 8.666 foi obtida em consolidação. O [piloto Senado/LexML](../dataset/curadoria/relatorio-piloto-senado.md) foi executado: há fontes preservadas nesses diretórios e comparação textual de 18 unidades. A estrutura obtida cobre os recortes da Constituição e da Lei nº 14.133; a resposta da Lei nº 8.666 não trouxe árvore de dispositivos. Os textos correntes do corpus candidato ainda são os da Câmara, sem promoção automática das fontes do piloto. A fonte textual será escolhida por dispositivo-versão após revisão; documentos de várias origens não serão indexados como duplicatas. Todos os métodos receberão o mesmo corpus curado. Ver [manifesto-fontes.json](../dataset/manifesto-fontes.json), com URL efetivamente obtida, data de coleta, tipo de texto, codificação, caminho e SHA-256 dos bytes.

A Lei nº 14.133 distingue continuidade de contratos anteriores (art. 190), opção de regime (art. 191) e revogação (art. 193). A LC nº 198 alterou o art. 193, II. Esses eventos devem ser representados separadamente, com fonte, em vez de converter “revogado” em “sempre inaplicável”. [Lei nº 14.133](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/lei/l14133.htm), [LC nº 198](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp198.htm).

O art. 193, II, original previa um prazo contado da publicação; as redações da MP e da LC especificam 30/12/2023. O fim do intervalo da redação não é a data de revogação das normas que ela menciona. A cronologia da MP, cuja vigência se encerrou em 28/07/2023, deverá ser conferida também no [registro do Congresso](https://www.congressonacional.leg.br/materias/medidas-provisorias/-/mpv/156662). O piloto preservou divergência entre o encerramento da MP em 28/07/2023, declarado pelo Ato nº 51, e registros de restauração em 03/08/2023 no Normas, incluindo o art. 193, II. Não usar o art. 191 nem promover a cronologia do art. 193, II, a gabarito final enquanto a revisão dessas fontes estiver pendente.

As cadeias de regulamentação são explícitas nos arts. 1º dos decretos: [Decreto nº 10.818 → art. 20](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2021/decreto/d10818.htm) e [Decreto nº 10.947 → art. 12, VII](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2022/decreto/d10947.htm). No texto original, as entradas em vigor são 29/09/2021 e data da publicação, respectivamente; esta última consta em 26/01/2022 na fonte coletada.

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

### 3.1 Construção e partições

Meta: 20 famílias × 2 datas = 40 consultas. Cinco famílias de desenvolvimento (10 consultas) e quinze de teste (30 consultas), sem dividir uma família entre partições. A quantidade é de viabilidade, sem alegação de poder estatístico.

As cinco famílias abaixo constituem o desenvolvimento inicial. Seus exemplos estão em [perguntas-dev-rascunho.jsonl](../dataset/curadoria/perguntas-dev-rascunho.jsonl), com suportes candidatos e estado de revisão explícito.

| Família | Datas | Cenário e evidências esperadas, a revisar |
|---|---|---|
| DEV01 — prazo de revogação | 01/03/2022 e 01/09/2023 | Qual prazo estabelecia a redação vigente do art. 193, II, e qual era sua relação com a entrada em vigor da Lei nº 14.133? Art. 193, II, na versão de cada data + art. 194. Mudança de redação esperada. |
| DEV02 — contrato anterior | 01/03/2022 e 01/03/2024 | Contrato assinado em 2020 sob a Lei nº 8.666: qual regra preserva o regime e qual dispositivo determina o cumprimento contratual? Art. 190 da Lei nº 14.133 + art. 66 da Lei nº 8.666. Controle de aplicação histórica, mesmo após revogação. |
| DEV03 — bens de luxo | 01/03/2022 e 01/03/2024 | Órgão federal civil: como combinar a regra legal de qualidade, a definição de luxo e a exceção por preço equivalente? Art. 20 + arts. 2º e 4º do Decreto nº 10.818. Controle estável previsto. |
| DEV04 — planejamento anual | 01/03/2022 e 01/03/2024 | Órgão federal civil: qual autorização legal e qual regra regulamentar definem a elaboração e o prazo anual do plano? Art. 12 da Lei nº 14.133 + art. 6º do Decreto nº 10.947. Controle estável previsto. |
| DEV05 — modalidade e regime | 01/03/2022 e 01/03/2024 | Novo procedimento, sem vínculo com contratação anterior: quais modalidades pertencem ao regime expressamente escolhido no cenário? Primeira data com opção pela Lei nº 8.666; segunda sob a Lei nº 14.133. Art. 22 da primeira ou art. 28 da segunda, com as regras de transição pertinentes. Par contrasta data e regime; analisar separadamente dos pares que mudam apenas a data. |

Para DEV05, o cenário é intencionalmente diferente entre datas; não atribuir a diferença exclusivamente à data. Pares de teste com mudança apenas temporal deverão conter informações suficientes para resolver a transição sem pressupor opção de regime não informada.

Reservar as quinze famílias de teste para formulações independentes dentro dos temas de modalidades, planejamento, bens de consumo e continuidade contratual, evitando paráfrases das cinco famílias de desenvolvimento. Meta de composição: 12 famílias multi-hop e 3 factuais; ao menos 5 pares com mudança temporal e 5 controles estáveis. Se o núcleo não sustentar essa diversidade, ampliar a curadoria ou registrar redução antes do congelamento. Não fabricar perguntas para atingir a contagem.

Uma família que compartilhe cenário e cadeia de evidências com desenvolvimento ficará nessa partição, mesmo com nova redação. É permitido compartilhar dispositivos entre partições: a avaliação é dentro do mesmo corpus; não se alegará generalização para normas inéditas.

### 3.2 Registro e revisão

```text
question_id, family_id, split, question, reference_date, scenario,
category, temporal_pair_type, sufficient_support_sets,
version_targets, reference_answer, annotation_rationale,
annotation_status, reviewer, reviewed_at
```

Cada consulta deve ser respondível a partir do corpus, ter pelo menos um conjunto suficiente de evidências e apresentar resposta de referência com citações. Cada suporte deve contribuir para uma parte da resposta; citar duas normas sem necessidade de combiná-las não caracteriza multi-hop.

`version_targets` mapeia cada dispositivo-alvo para os `unit_id` aceitáveis. `sufficient_support_sets` permite caminhos alternativos de resposta, anotados antes da execução. Distratores não integram o gabarito. Gabaritos e respostas não podem orientar sementes, pesos, prompts de recuperação ou elegibilidade.

Antes do teste: revisar pertinência temporal, cenário, suficiência dos suportes e classificação multi-hop; congelar perguntas, corpus e relações por hash. Registrar avaliação por um único revisor se não houver segundo avaliador; não alegar concordância interanotador inexistente.

## 4. Comparadores e intervenção

| Código | Recuperador | Diferença operacional |
|---|---|---|
| V | Busca vetorial | Similaridade cosseno, mesmos textos e embeddings; sem filtro jurídico. |
| Q | QAFD-RAG original | Difusão sem fatores jurídicos, sobre o grafo base comum. |
| QF | QAFD-RAG com filtro temporal | Elegibilidade por data e cenário antes de sementes e difusão; demais etapas iguais a Q. |
| LTH | Legal-QAFD-RAG | Fatores temporal e hierárquico nos pesos usados pelo roteamento da difusão. |

LT e LH são ablações recomendadas. A ausência delas limita a atribuição individual dos efeitos e será declarada. Todos recebem a mesma pergunta, data e descrição de cenário.

**Elegibilidade de QF:** uma unidade é elegível se a redação corresponde à data pertinente ou se sua aplicação histórica é expressamente autorizada pelo cenário e pelas regras curadas. Para contrato preservado, a data do contrato e o regime informado podem conservar evidências antigas. A função é única e usa apenas consulta e metadados revisados; nunca IDs do gabarito. Casos indeterminados não entram no teste principal. Nós auxiliares sem intervalo permanecem como conectores; somente unidades elegíveis podem ser semeadas como evidência ou retornar no ranking. Remover incidências de unidades inelegíveis antes de difundir, preservando a correspondência dos IDs. Fatos usados na seleção e no reranking devem possuir ao menos uma passagem de origem elegível; registrar a projeção dessa regra sobre entidades e fatos compartilhados.

**Ponderação candidata a implementar:**

```text
w_LTH(u,v,q) = w_Q(u,v,q) × T(v, data, cenário) × H(u,v,q)
T = 1 se a unidade de destino for elegível; λ se incompatível;
    1 para conector sem intervalo próprio.
H = β para travessia de relação jurídica documentada incidente a uma
    âncora relevante da consulta; 1 nos demais casos.
```

Âncoras são identificadas pelo mesmo procedimento de sementes semânticas de Q, sem consultar a família ou o gabarito. Aplicar H apenas a relações curadas de fundamento constitucional ou regulamentação; alteração e pertencimento são neutros. O sentido de travessia e a correspondência das relações com arestas efetivas serão registrados na auditoria da implementação. Se H não puder ser materializado na topologia comum sem outra intervenção, rever o desenho antes do piloto; não adicionar uma heurística oculta de reranking.

Grade de desenvolvimento: `λ ∈ {0,1; 0,5}` e `β ∈ {1,25; 2,0}`, quatro combinações. Valores usam vírgula decimal nesta notação. Escolher pela média de Recall@5 no desenvolvimento; desempatar por AcuráciaVersão@5, menor contaminação@5 e, persistindo empate, menor β e maior λ. Em LT, fixar β = 1; em LH, λ = 1. O modo neutro λ = β = 1 deverá reproduzir Q.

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
| Difusão | Mesmos limites e tolerância. Candidato inicial: 5.000 iterações; tolerância herdada do commit e registrada antes do piloto. Ajuste de estabilidade apenas no desenvolvimento, para todos os métodos. |
| Aleatoriedade | Sementes 17, 42 e 2026 se houver componente estocástico; se a recuperação for determinística, uma execução e registro dessa condição. |
| Cache | Compartilhar somente chamadas de entrada idêntica; chave inclui modelo, prompt, parâmetros, pergunta, data, cenário e hashes pertinentes. |
| API e falhas | Mesma política de chamadas; registrar erros e consumo real. Sem reconstruções pagas repetidas apenas para um método. |
| Ambiente | Colab + Drive, Conda `qafd-rag`; registrar GPU, bibliotecas, tokenizer, commits, revisões dos modelos e manifesto de cada execução. |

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

Reportar macro-média por consulta; como cada família possui duas consultas, isso dá peso igual às famílias. Reportar também cobertura dos suportes no contexto efetivamente enviado à geração; só contar uma unidade truncada quando o trecho necessário estiver presente. O simples ID no cabeçalho não comprova cobertura.

**Falhas:** uma tentativa de recuperação sem resultado por erro conta como ranking vazio nas métricas de cobertura e versão, com flag de falha. Calcular também análise somente das execuções bem-sucedidas, identificada como secundária. Não convergência com ranking disponível mantém suas métricas e flag; nenhuma exclusão seletiva.

**Geração, secundária:** avaliar Q e LTH com a mesma rubrica: resposta correta, adequação temporal, cobertura e afirmações sustentadas pelas citações. Usar julgamento documental, com método oculto quando viável; juiz LLM não substitui o suporte anotado. Registrar latência de indexação/recuperação/geração separadamente, tokens, custo medido e não convergência.

## 7. Análise e congelamento

Comparações pareadas: LTH − Q e LTH − QF, sem selecionar apenas consultas favoráveis. Separar multi-hop/factual, mudança temporal/controle estável e pares com mudança de cenário. Apresentar média, diferenças por família e regressões. Havendo aleatoriedade, agregar primeiro as sementes da mesma consulta.

Intervalos exploratórios: bootstrap de 10.000 reamostragens de famílias completas, semente 42, percentis 2,5 e 97,5. Não tratar consultas pareadas ou sementes como observações independentes; a amostra pequena limita inferências e não sustenta generalização para todo o direito brasileiro.

A hipótese recebe apoio empírico quando a comparação apresenta diferenças positivas nos dois desfechos coprimários e não depende apenas de um caso, de contexto adicional ou de exclusão de falhas. Melhorar apenas um desfecho é resultado misto. Não superar QF limita a evidência de vantagem sobre filtragem. Apresentar valores e incerteza sem converter esse critério descritivo em teste de significância.

### Portas de avanço

- [ ] Textos e históricos revisados; intervalos e aplicabilidade dos casos de teste resolvidos.
- [ ] Gabaritos revisados, famílias separadas e teste congelado antes do ajuste.
- [ ] Q auditado; topologia e extrações comuns documentadas.
- [ ] Modo neutro reproduz Q; fatores alteram o roteamento pretendido.
- [ ] Métricas verificadas com duplicatas, versão incorreta antes da correta, ranking vazio e suporte truncado.
- [ ] Piloto somente em desenvolvimento; parâmetros e tolerância registrados.
- [ ] Manifesto final com hashes do corpus, relações, perguntas, código, prompts e configuração.
- [ ] Teste executado após congelamento; qualquer mudança posterior registrada como desvio e nova versão.

**Próxima ação:** revisar as unidades e relações candidatas, completar o histórico do art. 191, validar os cinco pares de desenvolvimento e ampliar o núcleo somente conforme os suportes necessários ao teste.
