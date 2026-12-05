# Relatório de cobertura — piloto Senado/LexML

Gerado pelo coletor a partir dos snapshots. Consulta das fontes: 2026-12-05T12:26:48.992357+00:00 a 2026-12-05T12:29:30.216782+00:00.

**Estado:** piloto de aquisição e comparação textual; corpus e gabaritos ainda não congelados.

## Cobertura observada

| Norma | Metadados | Partições estruturadas solicitadas/localizadas | Publicação indicada pelo usuário |
|---|---|---|---|
| br-cf-1988 | Obtidos | 1/1 localizadas | 16434817 (ATMVA) |
| br-lei-8666-1993 | Obtidos | 0/4 localizadas | 34620005 (ATMVACD) |
| br-lei-14133-2021 | Obtidos | 11/11 localizadas | 34147981 (VEP) |

A resposta estruturada é JSON-LD do Normas.leg.br, com `hasPart`, `workExample` e, em determinadas versões, `temporalCoverage`. Fragmentos contêm marcação do namespace LexML, mas esta coleta não comprova exportação integral em XML LexML. A ausência de árvore na resposta da Lei nº 8.666 limita este piloto; não prova inexistência em outros serviços.

A publicação 34147981 da Lei nº 14.133 é classificada como VEP; a original é 33383820. A publicação 34620005 da Lei nº 8.666 é ATMVACD, texto atualizado multivigente da Câmara, hospedado pelo Senado. Não constitui conferência editorial independente da Câmara. A publicação 16434817 da Constituição é ATMVA. Os tipos e IDs completos estão em `publicacoes-senado.jsonl`.

## Comparação com a curadoria existente

- 18 unidades comparadas; 16 coincidências de tokens normalizados; 2 versões não reconstruídas; 0 divergências textuais nos recortes reconstruídos.
- Normalização: NFKC Unicode, caixa e tokens de palavras/números; pontuação ignorada. Coincidência não demonstra equivalência jurídica ou vigência. Os textos completos e o indicador de igualdade estrita permanecem no JSONL.
- A comparação estruturada reconstrói apenas a redação de origem, sem concatenar todas as versões. As redações MP/LC do art. 193, II, ainda exigem reconstrução e revisão dos filhos/alíneas.
- IDs, textos, intervalos e fontes textuais atuais foram preservados. Acrescentou-se somente `urn_norma` nas unidades destas três normas.

## Escolha das fontes

| Grupo | Decisão do piloto |
|---|---|
| Constituição e Lei nº 14.133, redações originais selecionadas | Senado/Normas é candidato preferencial para estrutura; manter a fonte atual até revisão temporal e aprovação da unidade. |
| Lei nº 8.666 | Manter Câmara para os textos selecionados; usar Senado para metadados/publicações e conferir histórico por ato modificador. |
| Art. 193, II, redações MP/LC | Manter os recortes atuais dos atos modificadores, em revisão; não aplicar automaticamente a cronologia do Normas. |
| Demais normas/decretos | Fora deste piloto; permanecem na coleta da Câmara. |
| LexML | Identificação e metadados; nenhum texto do catálogo foi indexado como dispositivo. |

## Pendências dos arts. 191 e 193, II

Foram preservados 26 registros de versões dos dois recortes e de seus filhos, com texto, URN, ponteiro JSON e intervalos exatamente como recebidos. Eles não equivalem a esse número de dispositivos independentes.

1. **Art. 191:** o Normas registra alteração em 31/03/2023 e restauração em 03/08/2023; o Congresso e o Ato nº 51 informam encerramento da vigência da MP em 28/07/2023. Distinguir o evento jurídico e a data do ato declaratório antes de definir intervalos. Não adotar o marco de agosto como fim da vigência da MP sem revisão.
2. **Art. 193, II:** o Normas registra a alteração da LC nº 198 em 28/06/2023 e depois uma restauração do texto original em 03/08/2023. Essa sequência entra em conflito com a redação da LC já preservada no corpus e com a leitura do prazo de 30/12/2023. Não concluir que a LC deixou de produzir efeitos por causa desse registro: conferir o ato declaratório, a LC e a compilação de outras fontes.
3. **Convenção dos intervalos:** o campo `temporalCoverage` foi preservado sem converter fim inclusivo/exclusivo. A semântica do campo deve ser confirmada antes de mapear para `valid_to_exclusive`.
4. **Versão de artigo completo:** recompor caput, incisos e parágrafos da mesma data, com as relações de inclusão/supressão; o caput isolado não é uma versão completa do art. 191.

A comparação textual não resolve essas pendências. As datas candidatas e os rascunhos de gabarito não foram promovidos a dados validados.

## Evidência e reprodução

- [lei14133-normas](https://normas.leg.br/api/public/normas?urn=urn%3Alex%3Abr%3Afederal%3Alei%3A2021-04-01%3B14133&tipo_documento=maior-detalhe); [cf1988-normas](https://normas.leg.br/api/public/normas?urn=urn%3Alex%3Abr%3Afederal%3Aconstituicao%3A1988-10-05%3B1988&tipo_documento=maior-detalhe); [lei8666-normas](https://normas.leg.br/api/public/normas?urn=urn%3Alex%3Abr%3Afederal%3Alei%3A1993-06-21%3B8666&tipo_documento=maior-detalhe).
- [mp1167-tramitacao](https://www.congressonacional.leg.br/materias/medidas-provisorias/-/mpv/156662); [ato51-metadados](https://legis.senado.leg.br/dadosabertos/legislacao/urn?urn=urn%3Alex%3Abr%3Apresidente.congresso.nacional%3Aato%3A2023-08-03%3B51).
- [LC nº 198 — texto oficial](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp198.htm); cópia da Câmara já preservada no manifesto principal.
- [Manifesto do piloto](../manifesto-piloto-senado.json), [comparações](comparacao-fontes-piloto.jsonl), [histórico bruto](historico-arts-191-193-senado.jsonl).

Falhas de aquisição nesta execução: 0. Tentativas anteriores permanecem no campo `errors` do manifesto, mesmo quando o documento foi obtido depois. Snapshots com aviso de enquadramento HTTP têm o aviso registrado; representações JSON foram analisadas integralmente e streams gzip foram descomprimidos com validação de integridade.

O endpoint do frontend Normas é uma dependência observada, sem garantia de estabilidade da API pública. Usar os snapshots e o modo offline para reproduzir o piloto.

```bash
python3 scripts/coletar_piloto_senado.py
python3 scripts/coletar_piloto_senado.py --offline
```

Os comandos partem da raiz do projeto. O caminho padrão do dataset é resolvido pela localização do script; `--dataset-dir` permite indicar outra cópia. Chamadas à OpenAI, construção de grafo e execução de benchmark não integram este piloto.
