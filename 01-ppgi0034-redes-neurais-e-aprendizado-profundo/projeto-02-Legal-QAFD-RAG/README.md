
# Legal-QAFD-RAG — Projeto Individual 2

Disciplina Redes Neurais e Aprendizado Profundo, UnB, 2026/2.

**Pergunta de pesquisa:** incorporar vigência e relações hierárquicas melhora a recuperação dos dispositivos pertinentes à data consultada, comparado ao QAFD-RAG original, mantendo o mesmo modelo e orçamento de contexto?

A definição do escopo está em [proposta-projeto2-qafd-temporal.tex](texto-LaTex/proposta-projeto2-qafd-temporal.tex). O PDF da proposta existente na raiz foi preservado como documento de referência.

## Organização

- `texto-LaTex/`: fontes `.tex`, referências `.bib` e configuração de compilação.
- `texto-LaTex/out/`: PDFs gerados pela compilação.
- `texto-LaTex/aux/`: arquivos auxiliares de compilação.
- `notebooks/`: notebooks de execução e testes.
- `fichamentos/`: fichamentos de artigos, com referências à bibliografia em `texto-LaTex/`.
- `projeto2-rnap-2026_2.pdf`: enunciado da disciplina.

Os materiais do protótipo de discursos foram preservados para revisão antes de sua eventual remoção: `senado_pipeline.py`, `notebooks/QAFD_RAG_Discursos_Senado.ipynb`, `Chatbot Legislativo com RAG - final.pdf` e `fabricio-santana-tecnicas-avaliacao-rag-1.pdf`.

## Compilar a proposta

Com TeX Live e `latexmk` instalados, execute a partir desta pasta:

```bash
cd texto-LaTex
latexmk proposta-projeto2-qafd-temporal.tex
```

A configuração `.latexmkrc` gera `out/proposta-projeto2-qafd-temporal.pdf` e mantém os auxiliares em `aux/`. Os produtos gerados são ignorados pelo Git. A configuração aplica-se aos demais documentos `.tex` compilados a partir desse diretório.

## Registro da definição inicial do projeto

Entrega inicial: 1 página, formato livre, até 23h59 do dia 04/11/26, contendo:

    o título de projeto final;
    a pergunta de pesquisa; adicionando um breve resumo do que pretende;
    as referências completas relacionadas, retiradas somente do ICLR 2026 como indicado;
