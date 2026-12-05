# Teste final — recuperação de dispositivos jurídico-temporais

16 consultas, cinco famílias, quatro métodos; configuração e insumos congelados. Métricas principais: média dentro da família e depois entre as cinco famílias. Nenhuma consulta excluída.

| Método | Recall@5 | Versão@5 | Suporte completo@5 | Contaminação@5 |
|---|---:|---:|---:|---:|
| V | 70.83% | 65.83% | 55.00% | 15.00% |
| Q | 70.83% | 68.33% | 45.00% | 15.00% |
| QF | 74.44% | 74.44% | 53.33% | 0.00% |
| LTH | 73.33% | 73.33% | 50.00% | 1.00% |

## Diferenças pareadas principais

| Comparação | Recall@5 (p.p.) | Versão@5 (p.p.) | Contaminação@5 (p.p.) |
|---|---:|---:|---:|
| LTH - Q | +2.50 | +5.00 | -14.00 |
| LTH - QF | -1.11 | -1.11 | +1.00 |
| LTH - V | +2.50 | +7.50 | -14.00 |

## Interpretação

LTH melhorou cobertura e seleção de versão em relação a Q, mas não superou QF. O filtro simples teve os maiores Recall@5 e acurácia de versão@5 agregados e contaminação zero. O resultado é compatível com benefício de incorporar informação temporal neste recorte, sem demonstrar valor adicional da ponderação conjunta sobre filtragem. Sem LT/LH não se isolam as contribuições temporal e hierárquica.

Na família temporal T01, QF e LTH recuperaram todos os suportes em top-5 e atingiram acurácia de versão 1.0; Q obteve Recall@5 0.875 e versão@5 0.75. A contaminação de LTH nessa família foi 0.05, pois sua penalidade é suave. Há somente uma mudança normativa no teste; as quatro consultas dessa família não são quatro eventos independentes.

As regressões também foram preservadas: T03-contrato permaneceu com Recall@5 0.5 nos métodos em grafo, contra 1.0 em V. Em T02-bens, QF teve Recall@5 0.7222 contra 0.6667 de LTH. Em T04-modalidades os métodos em grafo tiveram Recall@5 1.0, enquanto V teve 0.0 em top-5. Não há superioridade uniforme entre tarefas.

As 48 execuções em grafo atingiram 5.000 iterações sem convergir; a interpretação é de rankings sob orçamento fixo, não de ótimos convergidos ou das garantias teóricas do artigo. Não houve falhas de API. A geração de respostas finais não foi executada: não se conclui sobre correção ou fundamentação de respostas geradas.

A amostra tem cinco famílias, corpus pequeno, revisão documental assistida por IA e nenhuma revisão jurídica independente. Não foram calculados testes de significância ou feitas alegações de generalização ampla. Diferenças de latência não isolam velocidade do método, pois chamadas compartilhadas reutilizam cache.

## Artefatos

- [Métricas por método](metrics-by-method.csv), [por família](metrics-by-family.csv) e [diferenças pareadas](paired-differences.csv).
- [Casos favoráveis e regressões](cases.json), [rankings originais](../rankings.jsonl) e [manifesto original](../manifest.json).
- [Figura PDF](primary-metrics.pdf), [PNG](primary-metrics.png) e [tabela LaTeX](primary-table.tex).
