# Resultado do teste final — Legal-QAFD-RAG

Execução de 05/12/2026, uma vez sobre as dezesseis consultas reservadas, com quatro métodos e cinco famílias. **Configuração, corpus e referências mantidos como congelados; nenhum ajuste após observar o teste.**

[Análise reproduzível e tabelas](../results/test-20261205T190656451578Z/analysis/report.md) · [Rankings originais](../results/test-20261205T190656451578Z/rankings.jsonl) · [Manifesto](../results/test-20261205T190656451578Z/manifest.json) · [Auditoria independente das métricas principais](../results/test-20261205T190656451578Z/analysis/audit.json).

## Resultado principal

Valores percentuais: média das consultas dentro de cada família e depois macro-média entre as cinco famílias. Não são contagens de perguntas acertadas nem intervalos de confiança.

| Método | Recall@5 | AcuráciaVersão@5 | SuporteCompleto@5 | ContaminaçãoTemporal@5 |
|---|---:|---:|---:|---:|
| V — vetorial | 70,83 | 65,83 | 55,00 | 15,00 |
| Q — QAFD original no grafo comum adaptado | 70,83 | 68,33 | 45,00 | 15,00 |
| QF — filtro temporal antes da difusão | **74,44** | **74,44** | 53,33 | **0,00** |
| LTH — ponderação temporal e hierárquica | 73,33 | 73,33 | 50,00 | 1,00 |

Em relação a Q, LTH apresentou **+2,50 pontos percentuais em Recall@5**, **+5,00 em acurácia de versão** e **−14,00 em contaminação temporal**. Em relação a QF, ficou **1,11 ponto abaixo** em Recall@5 e acurácia de versão, **3,33 pontos abaixo** em suporte completo e **1,00 ponto acima** em contaminação.

Em k=10, V teve Recall de 90%, contra 80% dos três métodos em grafo. A cobertura completa do contexto também foi 80% em V e 70% nos métodos em grafo, pelo critério conservador de dispositivo integralmente incluído. Portanto, o benefício não é uniforme entre métricas e cortes de ranking.

**Conclusão permitida:** no corpus controlado e sob orçamento fixo de iterações, acrescentar a ponderação conjunta melhorou dois desfechos em relação a Q, mas não demonstrou vantagem sobre um filtro temporal simples. Não há evidência para afirmar superioridade geral de Legal-QAFD-RAG, nem benefício isolado do componente hierárquico, pois não foram executadas as ablações LT e LH.

## Casos que explicam os agregados

### Ganho sobre Q: T01-transicao-a-1

Data consultada: 15/03/2023, antes da MP nº 1.167. O suporte requer as redações originais dos arts. 191 e 193, II.

- Q colocou a redação da MP do art. 191 em primeiro lugar e deixou a redação original do art. 193, II, em sexto. Recall@5 = 0,5; acurácia de versão = 0.
- LTH colocou o art. 191 original em primeiro e o art. 193, II, original em quinto. Recall@5 = 1 e acurácia de versão = 1. Ainda preservou uma versão inadequada da MP em quarto, evidenciando o caráter suave da penalidade.
- QF também obteve Recall@5 = 1 e acurácia de versão = 1, sem versões incompatíveis no ranking.

Esse caso é o único com aumento de Recall@5 e de acurácia de versão de LTH sobre Q entre as dezesseis consultas. O ganho agregado não deve ser descrito como melhoria distribuída por várias famílias ou eventos temporais independentes.

### Regressão perante QF: T02-bens-a-2

Data consultada: 15/04/2023. O suporte requer art. 20 da Lei nº 14.133 e arts. 2º e 4º do Decreto nº 10.818.

- QF incluiu o art. 20 em quinto, completando os três suportes: Recall@5 = 1.
- LTH deixou o art. 20 em sexto: Recall@5 = 2/3, como Q.

Não atribuímos essa regressão exclusivamente à hierarquia: a comparação envolve penalização suave versus filtragem e diferenças na topologia elegível; seriam necessárias ablações para separar mecanismos.

A [lista completa de melhorias e regressões](../results/test-20261205T190656451578Z/analysis/cases.json) foi preservada. Também há inversões de comportamento entre V e os métodos em grafo em contratos, modalidades e âmbito administrativo.

## Validação da execução e limites

- 64 recuperações concluídas; nenhum erro de API ou ranking vazio.
- Dezesseis verificações de equivalência neutra de Q com o algoritmo upstream passaram.
- Hashes de código, insumos e configuração coincidem com o congelamento.
- O snapshot efetivo do LLM coincide com desenvolvimento: `gpt-4o-mini-2024-07-18`. Jina-v3 permanece na revisão fixada no manifesto.
- Todos os contextos respeitaram o teto de 3.000 tokens, incluindo cabeçalhos.
- As 48 execuções em grafo atingiram 5.000 iterações sem convergir. Compararam-se rankings sob orçamento fixo; não soluções convergidas ou garantias teóricas herdadas do artigo.
- A execução reaproveitou a indexação comum. Foram 25 novas chamadas de seleção de fatos e 23 reutilizações, com 40.381 tokens de entrada e 1.920 de saída medidos. Tempo total observado: aproximadamente 60 segundos, dependente dos caches e do ambiente.
- Geração final de respostas não foi executada. O LLM participou de extração e seleção de fatos; os resultados não medem qualidade das respostas geradas.
- Há cinco famílias de teste e apenas uma família temporal, com quatro consultas relacionadas. Revisão documental assistida por IA, sem revisão jurídica independente. Não há inferência de significância ou generalização para toda a legislação.

## Artefatos para redação

- [Tabela principal em LaTeX](../results/test-20261205T190656451578Z/analysis/primary-table.tex).
- [Figura em PDF vetorial](../results/test-20261205T190656451578Z/analysis/primary-metrics.pdf) e [PNG](../results/test-20261205T190656451578Z/analysis/primary-metrics.png).
- [Métricas por método](../results/test-20261205T190656451578Z/analysis/metrics-by-method.csv), [por família](../results/test-20261205T190656451578Z/analysis/metrics-by-family.csv), [diferenças agregadas](../results/test-20261205T190656451578Z/analysis/macro-differences.csv) e [pareadas por consulta](../results/test-20261205T190656451578Z/analysis/paired-differences.csv).
- [Script de análise](../scripts/analisar_teste_final.py): reprocessa resultados armazenados sem fazer chamadas a modelos ou reexecutar o experimento.

## Progresso e próxima entrega

E6 — avaliação comparativa — está concluída no recorte definido. E1–E5 têm os artefatos e limitações registrados anteriormente. Permanecem E7 — artigo IEEE de 6–8 páginas — e E8 — relatório de IA de duas páginas, quatro slides e revisão final de reprodução.

O próximo trabalho é redigir o artigo a partir destes resultados, incluindo o resultado misto, o controle QF, as regressões e a não convergência. Não serão ajustados fatores nem ampliados os gabaritos para tentar melhorar os números do teste.
