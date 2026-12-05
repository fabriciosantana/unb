# Desenvolvimento — empirical_test

Execução de teste com configuração congelada.

| Método | Recall@5 | Versão@5 | Completo@5 | Contaminação@5 | Não convergência |
|---|---:|---:|---:|---:|---:|
| V | 0.7083 | 0.6583 | 0.5500 | 0.1500 | 0 |
| Q | 0.7083 | 0.6833 | 0.4500 | 0.1500 | 16 |
| QF | 0.7444 | 0.7444 | 0.5333 | 0.0000 | 16 |
| LTH | 0.7333 | 0.7333 | 0.5000 | 0.0100 | 16 |

Macro-média entre famílias, após média dentro de cada família. Não convergência não foi excluída.

Baseline: algoritmo do checkout fixado, grafo comum com relações curadas; não é reprodução integral do artigo.

Cobertura do contexto usa critério conservador: dispositivo integralmente incluído. Geração é opcional e separada.
