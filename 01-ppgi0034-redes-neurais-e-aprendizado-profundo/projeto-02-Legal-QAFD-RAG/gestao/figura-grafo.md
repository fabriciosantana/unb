# Figura ilustrativa do grafo experimental

A figura foi gerada exclusivamente a partir dos arquivos armazenados do teste `test-20261205T190656451578Z`, sem chamadas a modelos, reindexação ou reexecução de consultas.

- Arquivos: `texto-LaTex/figuras/grafo-experimento.pdf` e `.png`.
- Proveniência e hashes: `texto-LaTex/figuras/grafo-experimento.json`.
- Reprodução: `python scripts/ilustrar_grafo.py`, no ambiente `qafd-rag` com igraph e matplotlib.

O painel A mostra a topologia de 251 nós e 845 arestas após as anotações normativas, compartilhada pelos comparadores Q e LTH. O painel B é um subgrafo induzido por nove nós selecionados para legibilidade, com 17 arestas reais. Ele inclui as passagens do art. 20 da Lei nº 14.133/2021 e do art. 1º do Decreto nº 10.818/2021, sete entidades extraídas e a relação anotada `R48-003` de regulamentação. Os contornos roxos no painel A localizam as duas passagens ampliadas no painel B. Apenas o rótulo normalizado `art  20` foi formatado como `art. 20`; os identificadores e dados originais foram preservados.

A disposição espacial é ilustrativa e determinística (semente 42). Arestas são desenhadas sem direção, conforme o grafo armazenado. Cor e espessura destacam categorias de conexão; não codificam pesos de difusão, importância, temporalidade ou relevância para uma consulta. O painel B não é resultado de recuperação nem trajetória de difusão. A relação decreto–lei não deve ser interpretada como efeito causal isolado do componente hierárquico.

Legenda sugerida para o artigo:

> Grafo comum do experimento após a inclusão das relações normativas anotadas. (A) Visão geral, com 221 entidades e 30 passagens. (B) Recorte de nove nós e 17 arestas, mostrando duas passagens conectadas pela entidade “bens de consumo” e por uma relação anotada de regulamentação. Os contornos roxos em A localizam as passagens ampliadas. A disposição espacial é ilustrativa; a figura representa a topologia armazenada, sem pesos ou fluxo de difusão.

A figura foi inserida, por solicitação do autor, na subseção “Índice neural e grafo comum”, com chamada no texto, legenda e identificador `fig:grafo-experimento`.
