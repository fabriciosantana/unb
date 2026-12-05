# Recorte de entrega em dois dias e avaliação do progresso

Data: 05/12/2026. Revisão autorizada pelo autor diante do prazo de dois dias. A pergunta e a intervenção da [proposta](../texto-LaTex/proposta-projeto2-qafd-temporal.tex) permanecem; reduzimos amostra, janela e esforço de ajuste antes de executar o teste.

## Decisão e limite da redução

Não precisamos resolver toda a perda de eficácia da MP nº 1.167 para avaliar um recorte anterior a essa controvérsia. Usaremos redações original e da MP em março/abril de 2023, sem depender da LC nº 198, do encerramento em julho ou de restaurações de agosto. Não se afirma que as pendências jurídicas foram solucionadas.

Uma única fonte adicional foi necessária: publicação do Decreto nº 11.137/2022, que oferece uma mudança textual simples para desenvolvimento. A consulta de 18/07 e de 20/07 confronta ausência/presença da dispensa aos Comandos militares, mantendo o planejamento legal. O ato foi publicado em 19/07; assinatura em 18/07 não foi usada como início de vigência.

O experimento terá duas cadeias explícitas de regulamentação, Lei nº 14.133 → Decreto nº 10.818 e Lei nº 14.133 → Decreto nº 10.947. A hierarquia não significa prioridade universal da lei ou da Constituição; fatores só se aplicam a relações anotadas. O corpus preserva distratores e versões concorrentes para não entregar somente as evidências corretas. O art. 2º da Lei nº 8.666 usa a publicação original do Senado: a diferença editorial de plural em “acordo de vontades” foi registrada, sem ser classificada como alteração normativa.

## Artefatos preparados

- [Corpus](../dataset/corpus.jsonl): 29 dispositivos-versão.
- [Relações](../dataset/relations.jsonl): 28 registros anotados; a materialização no grafo ainda está pendente.
- [Desenvolvimento](../dataset/questions-dev.jsonl): oito consultas em duas famílias.
- [Teste](../dataset/questions-test.jsonl): dezesseis consultas em cinco famílias.
- [Manifesto](../dataset/manifesto-dataset-48h.json): hashes, fontes, janela, contagens e estado de execução.
- [Exclusões](../dataset/curadoria/exclusoes-recorte-48h.json): períodos e registros omitidos.
- [Preparação reproduzível](../scripts/preparar_recorte_48h.py): gera os insumos sem chamar LLM ou executar recuperação; pode reutilizar fontes offline.

Os rascunhos e o corpus candidato anteriores permanecem em `dataset/curadoria/`. Não foram apagados ou apresentados como se fossem as decisões finais da redução. A revisão desta etapa foi documental e assistida por IA, sem revisão jurídica independente ou revisão humana declarada. Os gabaritos são um conjunto de trabalho rastreável, não um benchmark jurídico validado externamente.

## Comparação com o planejamento inicial

| Aspecto | Planejado inicialmente | Recorte atual e implicação |
|---|---|---|
| Corpus | 40–100 unidades | 29; cobertura menor, com versões concorrentes e fontes rastreáveis |
| Perguntas | 40 em 20 famílias | 24 em sete famílias; oito dev e dezesseis teste |
| Mudanças temporais | Diversas famílias com mudança e controles | Dois eventos documentados: decreto no dev e MP no teste; teste temporal restrito a uma família |
| Comparadores | V, Q, QF, LTH; LT/LH recomendados | Manter os quatro centrais; ablações somente se houver tempo, com omissão declarada |
| Ajuste | Pequena grade no desenvolvimento | λ = 0.1 e β = 1.5 fixos; sem otimização ou seleção pelo teste |
| Repetições | Até três sementes | Uma semente, 42; sem alegar variabilidade não medida |
| Estatística | Diferenças pareadas e bootstrap por família | Diferenças descritivas e resultados por família; sem significância ou generalização ampla |
| Cronograma | Doze dias relativos | Dois dias informados pelo autor; priorizar implementação, resultados e redação |
| Entregas da disciplina | Artigo, relatório de IA e apresentação | Permanecem obrigatórias; nenhuma foi reduzida |

A macro-média principal será calculada primeiro dentro de cada família e depois entre famílias. Isso impede que os seis casos sobre bens dominem a média por terem mais paráfrases/casos relacionados. A média por consulta será secundária e identificada.

## Progresso após a preparação do recorte

**Atualização posterior:** os quatro comparadores já foram integrados e o piloto empírico de desenvolvimento foi concluído. A situação vigente inclui também o [teste final concluído](resultado-teste-final.md), com tabelas e figuras; restam artigo, relatório de IA e slides. O [relatório de desenvolvimento](resultado-piloto-desenvolvimento.md) preserva a etapa anterior. A tabela abaixo preserva o estado ao concluir a preparação, para comparação histórica.

### Estado registrado na preparação

| Etapa do plano | Situação atual | Evidência / trabalho restante |
|---|---|---|
| E1 — Protocolo | Atualizado para o recorte; definições de integração ainda a conferir | [Protocolo v0.2](protocolo-experimental.md); manter igualdade de modelo/contexto e fatores neutros |
| E2 — Curadoria | Núcleo documental preparado para piloto de engenharia | Corpus, relações e hashes disponíveis; não equivale a validação jurídica independente |
| E3 — Referência | Suportes e respostas preparados; partições fixadas nos arquivos | 24 consultas com gabaritos documentais; não ajustar após observar o teste |
| E4 — Implementação | **Pendente** | Integração V/Q/QF/LTH e projeção dos fatores nas arestas reais ainda não implementadas |
| E5 — Piloto experimental | **Pendente** | Piloto de aquisição de fontes já existe, mas não é piloto de recuperação/geração |
| E6 — Avaliação comparativa | **Pendente** | Nenhum resultado do Legal-QAFD-RAG foi medido |
| E7 — Artigo | **Pendente** | Há proposta, bibliografia e fichamento; falta artigo com experimentos e análise |
| E8 — Entrega | **Pendente** | Faltam relatório de IA de duas páginas, quatro slides e pacote final de reprodução |

Não atribuímos percentual de conclusão: coleta e planejamento avançaram, mas implementação, resultados e redação concentram a maior parte do trabalho restante. A preparação de fontes ficou mais extensa que o necessário para o prazo. A partir de agora, a prioridade é produzir a evidência empírica exigida pelo enunciado, sem ampliar novamente o acervo.

## Sequência restante e critérios de parada

| Bloco | Trabalho | Critério de saída |
|---|---|---|
| Hoje, próximo bloco | Auditar pontos de extensão do QAFD e integrar V/Q/QF/LTH | Rankings rastreáveis; conjunto neutro reproduz Q; teste de roteamento relativo |
| Hoje, restante | Rodar desenvolvimento, conferir métricas e registrar configuração | Pipeline funciona; hashes, contexto e parâmetros registrados; erros resolvidos ou delimitados |
| Amanhã, primeiro bloco | Rodar teste uma vez com configuração congelada e analisar | Tabelas por consulta/família; cobertura, versão, contaminação e falhas visíveis |
| Amanhã, segundo bloco | Redigir e compilar artigo de 6–8 páginas e relatório de IA de duas páginas | PDFs completos, sem resultados inventados; referências e instruções de reprodução |
| Amanhã, fechamento | Preparar quatro slides e conferir arquivos | Material consistente com resultados e roteiro para cinco minutos |

O enunciado exige contribuição demonstrada por resultados sobre 1–4 artigos da ICLR 2026. Um coletor ou grafo visualizado sozinho não satisfaz essa exigência. O estudo poderá apresentar resultado misto ou nulo, com análise honesta; não pode substituir a avaliação por expectativa de ganho.

Se a integração revelar problema estrutural, limitar a redação ao que efetivamente foi implementado e medido e declarar a limitação. Não chamar filtragem de difusão modificada, nem atribuir resultados de MuSiQue ao novo corpus. O teste não será usado como conjunto de ajuste.

## Pendências adiadas explicitamente

- Aplicabilidade e histórico a partir de 28/06/2023 nos arts. 191 e 193, II.
- Cobertura completa da Lei nº 8.666 em formato estruturado.
- Ampliação de normas, metadados e fontes.
- Validação jurídica independente e estudo maior, com mais eventos temporais.
- Otimização de hiperparâmetros e ablações adicionais, salvo disponibilidade após o núcleo funcionar.
