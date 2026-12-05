# Resultado do piloto de desenvolvimento — Legal-QAFD-RAG

Execução empírica concluída em 05/12/2026, somente nas oito consultas de desenvolvimento. O conjunto de teste não foi executado. [Relatório gerado](../results/dev-20261205T130608389528Z/report.md), [rankings e contextos](../results/dev-20261205T130608389528Z/rankings.jsonl), [manifesto da execução](../results/dev-20261205T130608389528Z/manifest.json).

## Implementação e controles efetivamente executados

- Integração em `src/legal_qafd/`, sem alterar o checkout do QAFD-RAG.
- Checkout fixado no commit `2a3a42c8ea4e9c416de0a7fe53c04fab50b756ef`, com hashes de nove módulos em [upstream-lock.json](upstream-lock.json). Não é reprodução integral dos benchmarks do artigo.
- Reuso de `KGBuilder`, OpenIE, reranking de fatos, seleção de sementes e `IGraphQAFD` do pipeline passage-entity desse checkout. O modo neutro coincidiu em ranking e scores, tolerância absoluta de 1e-12, nas oito consultas.
- Grafo comum aumentado pelas mesmas relações curadas para Q e LTH. QF reconstrói a topologia a partir de extrações já armazenadas e elegíveis para a consulta, sem reextrair com LLM; filtra passagens, entidades/fatos associados e relações antes das sementes/difusão.
- A intervenção modifica `_get_edge_weight`, usado na distribuição de massa, preservando a acumulação por peso estrutural do upstream. Não há reranking jurídico posterior disfarçado de difusão.
- Temporalidade modula a unidade de destino. Hierarquia usa pares anotados incidentes às três maiores sementes de passagem, com janela temporal da relação. O corpus já marcava `regulates`, `implements` e `preserves_principle` como elegíveis; conectores `same_norm` permanecem neutros.
- Mesmos fragmentos (máximo de 512 tokens, sobreposição 64), embeddings Jina-v3 e consultas com data/cenário em V/Q/QF/LTH. Fragmentos identificados por unidade para não colapsar versões de texto semelhante.
- Jina-v3 na revisão `ab036b023d30b4d1138c4c3bfa9f0c445ab455d6`, lote 2. Snapshot efetivo de OpenAI: `gpt-4o-mini-2024-07-18`. A execução local usou CPU, pois CUDA não estava disponível.
- Contextos gerados com teto real de 3.000 tokens do tokenizador `o200k_base`, IDs incluídos. Para cobertura no contexto, uma unidade truncada não conta como integralmente coberta: critério conservador, não inspeção manual de trechos mínimos.
- Geração final de respostas não foi executada. O LLM foi usado em extração/seleção de fatos. Esse piloto avalia recuperação, não qualidade de respostas geradas.

## Resultado observado

Macro-média entre as duas famílias de desenvolvimento, depois de média dentro de cada família:

| Método | Recall@5 | AcuráciaVersão@5 | SuporteCompleto@5 | ContaminaçãoTemporal@5 | Não convergência |
|---|---:|---:|---:|---:|---:|
| V | 0,8750 | 0,8750 | 0,7500 | 0,2167 | Não se aplica |
| Q | 0,7778 | 0,7083 | 0,5000 | 0,1500 | 8/8 |
| QF | 0,7778 | 0,7778 | 0,5000 | 0,0000 | 8/8 |
| LTH | 0,7778 | 0,7778 | 0,5000 | 0,0000 | 8/8 |

Neste piloto, a busca vetorial teve o maior Recall@5 e a maior acurácia de versão. LTH melhorou seleção de versão e contaminação em relação a Q, mas não aumentou cobertura e não superou QF nesses desfechos. Portanto, **o desenvolvimento não demonstra vantagem da ponderação sobre filtragem temporal**. O resultado não autoriza antecipar a conclusão do teste.

Os fatores λ=0.1 e β=1.5 permanecem os definidos antes da execução; nenhum parâmetro foi escolhido pelos resultados acima. Existem somente duas famílias de desenvolvimento, com tamanhos diferentes. Não tratamos suas oito consultas como oito cenários independentes.

## Não convergência e interpretação

Todos os 24 casos de difusão chegaram ao limite de 5.000 iterações. Foram mantidos no cálculo e identificados nos registros. O piloto permite comparar rankings sob o mesmo orçamento de iterações, mas não soluções convergidas ou ótimos garantidos.

O código upstream injeta massa proporcional a α=1.5 e à capacidade total dos sumidouros e redistribui o excesso quase conservando massa. Isso é compatível com o excesso remanescente observado; aumentar o limite cegamente não assegura convergência. Não alteramos o algoritmo para retirar o aviso. A limitação precisa constar do artigo e do teste final.

## Uso de API, caches e rastreabilidade

- 32 execuções de recuperação: oito consultas × quatro métodos; nenhuma falha de API.
- Grafo comum: 251 nós e 845 arestas, sendo 817 arestas antes da adição das relações curadas. A auditoria registra 29 materializações e cinco pares hierárquicos; sobreposições de relações não criam obrigatoriamente novas arestas distintas.
- 75 chamadas novas de LLM; 52.078 tokens de entrada e 7.305 de saída medidos. O manifesto também registra as respostas reutilizadas em cache. Nenhuma chave foi incluída nos artefatos.
- Tempo observado: cerca de 135 segundos, dos quais 103 na indexação; dependente do ambiente e dos caches.
- Latências de consulta não devem ser interpretadas como ganho de velocidade entre métodos: parte das chamadas comuns de Q/QF é reutilizada em LTH. O piloto não estima custo isolado de construção para cada método.
- O perfil `engineering_fixture_not_empirical` existente em `results/engineering-fixture-*` é apenas um teste de integração com vetores/extrações artificiais. Não misturar seus números com esta execução real.

**Atualização posterior:** o [teste final](resultado-teste-final.md) foi concluído com esta configuração, sem ajuste pelos resultados. A tabela abaixo preserva o estado ao encerrar o desenvolvimento.

## Situação ao encerrar o desenvolvimento

| Etapa | Estado após esta execução |
|---|---|
| E1–E3 | Protocolo, corpus reduzido e referências preparados; revisão documental assistida, sem validação jurídica independente |
| E4 | Quatro métodos integrados e executáveis; nove testes técnicos passaram, inclusive roteamento relativo, neutralidade e métricas |
| E5 | Piloto real de desenvolvimento concluído, com não convergência documentada |
| E6 | Teste de dezesseis consultas ainda não executado |
| E7–E8 | Artigo, relatório de IA, apresentação e pacote final ainda pendentes |

A [configuração vinculada ao piloto](configuracao-congelada.json) fixa hashes do dataset/configuração/código e o limite conhecido de iterações. A próxima ação é executar o teste com essa configuração, sem ajustar pelos seus resultados, e produzir as tabelas/figuras para a redação. A geração pode ser analisada secundariamente, com mesmo modelo e contexto, mas não faz parte dos resultados deste piloto.
