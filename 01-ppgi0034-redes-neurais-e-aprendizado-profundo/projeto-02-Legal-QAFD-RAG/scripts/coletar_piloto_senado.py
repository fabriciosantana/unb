#!/usr/bin/env python3
"""Collect the bounded Senado/LexML pilot; standard library only, Colab compatible.

Source snapshots and existing candidate texts are never overwritten. Re-running
uses hash-checked snapshots. --offline reconstructs derived outputs without HTTP.
The undocumented Normas frontend endpoint is isolated here and may change.
"""
import argparse
import difflib
import gzip
from http.client import HTTPException, IncompleteRead
import hashlib
import json
import re
import time
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

NORMS = [
    {'key': 'cf1988', 'norm_id': 'br-cf-1988', 'urn': 'urn:lex:br:federal:constituicao:1988-10-05;1988', 'code': '579494', 'date': '1988-10-05', 'provided_publication': '16434817', 'parts': ['art37_cpt_inc21']},
    {'key': 'lei8666', 'norm_id': 'br-lei-8666-1993', 'urn': 'urn:lex:br:federal:lei:1993-06-21;8666', 'code': '550542', 'date': '1993-06-22', 'provided_publication': '34620005', 'parts': ['art1', 'art2', 'art22', 'art66']},
    {'key': 'lei14133', 'norm_id': 'br-lei-14133-2021', 'urn': 'urn:lex:br:federal:lei:2021-04-01;14133', 'code': '33382036', 'date': '2021-04-01', 'provided_publication': '34147981', 'parts': ['art1', 'art2', 'art5', 'art12', 'art20', 'art28', 'art29', 'art190', 'art191', 'art193_cpt_inc2', 'art194']},
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')


def as_list(value):
    return value if isinstance(value, list) else [] if value is None else [value]


class TextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.skip = 0
        self.jsonld = []
        self.ld = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('script', 'style', 'noscript'):
            self.skip += 1
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.ld = []
        if tag in ('p', 'br', 'div', 'li', 'h1', 'h2'):
            self.text.append('\n')

    def handle_endtag(self, tag):
        if tag == 'script' and self.ld is not None:
            self.jsonld.append(''.join(self.ld))
            self.ld = None
        if tag in ('script', 'style', 'noscript'):
            self.skip = max(0, self.skip - 1)
        if tag in ('p', 'div', 'li', 'h1', 'h2'):
            self.text.append('\n')

    def handle_data(self, data):
        if self.ld is not None:
            self.ld.append(data)
        if not self.skip:
            self.text.append(data)


def plain(text):
    p = TextParser()
    p.feed(text)
    return ' '.join(''.join(p.text).split())


def canonical(text):
    text = unicodedata.normalize('NFKC', plain(text)).casefold()
    return ' '.join(re.findall(r'\w+', text))


class Collector:
    def __init__(self, root, offline, manifest_name="manifesto-piloto-senado.json"):
        self.root = root
        self.path = root / manifest_name
        self.manifest = json.loads(self.path.read_text()) if self.path.exists() else {
            'schema_version': '1.0', 'status': 'pilot_not_frozen', 'sources': [], 'errors': []}
        self.offline = offline
        self.used = set()
        self.failures = []

    def get(self, sid, provider, url, suffix, kind, **extra):
        old = next((x for x in self.manifest['sources'] if x['source_id'] == sid), None)
        if old:
            data = (self.root / old['snapshot']).read_bytes()
            if sha(data) != old['sha256'] or len(data) != old['bytes'] or old['official_url'] != url:
                raise ValueError(f'Snapshot altered or URL changed: {sid}')
            self.used.add(sid)
            return data, old
        if self.offline:
            raise FileNotFoundError(f'No cached snapshot: {sid}')
        try:
            req = Request(url, headers={'Accept-Encoding': 'gzip' if 'normas.leg.br/' in url else 'identity', 'Accept': 'application/json' if suffix == '.json' else 'text/html', 'User-Agent': 'Legal-QAFD-RAG academic pilot/1.0'})
            with urlopen(req, timeout=45) as response:
                transport_warning = None
                try:
                    data = response.read()
                except IncompleteRead as error:
                    data = error.partial
                    transport_warning = 'HTTP chunk framing incomplete; representation completeness checked below'
                content_type = response.headers.get('Content-Type', '')
                if response.headers.get('Content-Encoding') == 'gzip':
                    data = gzip.decompress(data)
                final_url = response.url
                charset = response.headers.get_content_charset() or 'utf-8'
            if transport_warning and suffix == '.html' and not data.rstrip().lower().endswith(b'</html>'):
                raise ValueError('Incomplete HTML representation')
            if suffix == '.json':
                json.loads(data)  # Never preserve a truncated JSON as a successful source.
            path = Path('fontes') / provider / (sid + suffix)
            if (self.root / path).exists():
                raise FileExistsError(path)
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_bytes(data)
            row = dict(source_id=sid, provider=provider, source_type=kind, official_url=url,
                       final_url=final_url, retrieved_at=datetime.now(timezone.utc).isoformat(),
                       snapshot=str(path), sha256=sha(data), bytes=len(data), content_type=content_type,
                       encoding=charset, transport_warning=transport_warning, storage='HTTP representation after decompression; no JSON normalization', **extra)
            self.manifest['sources'].append(row)
            self.used.add(sid)
            write_json(self.path, self.manifest)
            print('Obtido:', sid, len(data), 'bytes', flush=True)
            time.sleep(0.2)
            return data, row
        except (OSError, ValueError, EOFError, HTTPException) as error:
            issue = dict(source_id=sid, official_url=url, retrieved_at=datetime.now(timezone.utc).isoformat(), error=str(error))
            self.manifest['errors'].append(issue)
            self.failures.append(issue)
            write_json(self.path, self.manifest)
            print('Falha registrada:', sid, str(error), flush=True)
            return None, None


def tree_nodes(node, pointer=''):
    if not isinstance(node, dict):
        return
    yield node, pointer
    children = node.get('hasPart')
    if isinstance(children, list):
        for i, child in enumerate(children):
            yield from tree_nodes(child, pointer + f'/hasPart/{i}')
    elif isinstance(children, dict):
        yield from tree_nodes(children, pointer + '/hasPart')


def original_text(node, original_date):
    """Reconstruct only original-date versions, never concatenate all histories."""
    versions = [v for v in as_list(node.get('workExample')) if isinstance(v, dict) and v.get('legislationDate') == original_date]
    if len(versions) > 1:
        raise ValueError('Ambiguous original version at ' + node.get('@id', ''))
    parts = []
    if versions:
        v = versions[0]
        parts.extend([plain(v.get('name', '')), plain(v.get('text', ''))])
    for child in as_list(node.get('hasPart')):
        if isinstance(child, dict):
            parts.append(original_text(child, original_date))
    return ' '.join(p for p in parts if p)


def article(text, provision):
    """HTML fallback: bounded articles; cannot identify legal versions by itself."""
    text = plain(text)
    if provision == 'art-37-inc-XXI':
        body = article(text, 'art-37')
        m = re.search(r'XXI\s*[-–—]\s*ressalvados', body, re.I)
        return re.split(r'§\s*1[ºo]', body[m.start():])[0].strip() if m else ''
    m = re.fullmatch(r'art-(\d+)', provision)
    if not m:
        return ''
    start = re.search(r'\bArt\.\s*' + m[1] + r'(?![\d-])(?:[ºo.]|\s)+', text)
    if not start:
        return ''
    end = re.search(r'\bArt\.\s*\d+(?:-[A-Z]+)?(?:[ºo.]|\s)+', text[start.end():])
    body = text[start.start():start.end() + end.start()] if end else text[start.start():]
    return body.split('Brasília,')[0].strip()


def run(root, offline):
    collector = Collector(root, offline)
    coverage, structures, histories, publications, lexmeta = [], [], [], [], []
    comparisons = []
    candidates = [json.loads(line) for line in (root / 'curadoria/unidades-candidatas.jsonl').read_text().splitlines()]
    norm_by_id = {n['norm_id']: n for n in NORMS}
    comparison_inputs = {}
    for norm in NORMS:
        key, urn = norm['key'], norm['urn']
        common = dict(norm_id=norm['norm_id'], urn_norma=urn)
        api_url = 'https://legis.senado.leg.br/dadosabertos/legislacao/urn?' + urlencode({'urn': urn})
        raw, metadata_source = collector.get(key+'-metadados', 'senado', api_url, '.json', 'norm_metadata', **common)
        doc = {}
        if raw:
            docs = as_list(json.loads(raw).get('DetalheDocumento', {}).get('documentos', {}).get('documento'))
            doc = next((d for d in docs if str(d.get('id')) == norm['code']), {})
        pubs = as_list(doc.get('publicacoes', {}).get('publicacao'))
        for pub in pubs:
            publications.append(dict(**common, source_id=metadata_source['source_id'], **pub))
        original = next((p for p in pubs if p.get('tipo') == 'PUB' and p.get('data') == datetime.fromisoformat(norm['date']).strftime('%d/%m/%Y')), None)
        original_pub_id = str(original['idBinario']) if original and original.get('idBinario') else None
        publication_texts = {}
        for pubid in dict.fromkeys([original_pub_id, norm['provided_publication']]):
            if not pubid:
                continue
            url = f"https://legis.senado.leg.br/norma/{norm['code']}/publicacao/{pubid}"
            body, source = collector.get(key+'-publicacao-'+pubid, 'senado', url, '.html', 'publication_html', publication_id=pubid, **common)
            if body:
                publication_texts[pubid] = (body.decode(source['encoding'], errors='strict'), source)
        norm_url = 'https://normas.leg.br/api/public/normas?' + urlencode({'urn': urn, 'tipo_documento': 'maior-detalhe'})
        body, structure_source = collector.get(key+'-normas', 'senado', norm_url, '.json', 'normas_jsonld', endpoint_stability='observed_frontend_endpoint_not_documented_public_API', **common)
        model = json.loads(body) if body else {}
        index = {node.get('legislationIdentifier', '').split('!')[-1]: (node, pointer) for node, pointer in tree_nodes(model) if '!' in node.get('legislationIdentifier', '')}
        for part in norm['parts']:
            if part not in index:
                continue
            node, pointer = index[part]
            extracted = original_text(node, norm['date'] if key != 'lei8666' else '1993-06-21')
            structures.append(dict(**common, partition=part, source_id=structure_source['source_id'], source_pointer=pointer, structural_id=node.get('legislationIdentifier'), original_text_candidate=extracted, annotation_status='pending_temporal_review'))
            if key == 'lei14133' and part in ('art191', 'art193_cpt_inc2'):
                for child, child_pointer in tree_nodes(node, pointer):
                    for i, version in enumerate(as_list(child.get('workExample'))):
                        histories.append(dict(**common, anchor=part, partition=child.get('legislationIdentifier'), source_id=structure_source['source_id'], source_pointer=child_pointer + '/workExample' + (f'/{i}' if isinstance(child.get('workExample'), list) else ''), version=version, interval_policy='raw_source_interval_not_converted', annotation_status='requires_cross_source_review'))
        lex_url = 'https://www.lexml.gov.br/urn/' + urn
        lex_raw, lex_source = collector.get(key+'-lexml', 'lexml', lex_url, '.html', 'urn_catalogue', **common)
        if lex_raw:
            p = TextParser();p.feed(lex_raw.decode(lex_source['encoding']))
            parsed = []
            for item in p.jsonld:
                try:
                    parsed.append(json.loads(item))
                except ValueError:
                    parsed.append({'unparsed_jsonld': item})
            lexmeta.append(dict(**common, source_id=lex_source['source_id'], jsonld=parsed, catalogue_url=lex_url))
        found = [part for part in norm['parts'] if part in index]
        coverage.append(dict(**common, metadata_found=bool(doc), original_publication_id=original_pub_id, provided_publication_id=norm['provided_publication'], provided_publication_type=next((p.get('tipo') for p in pubs if str(p.get('idBinario'))==norm['provided_publication']), 'not_classified_in_metadata'), structured_parts_found=found, requested_parts=norm['parts'], structure_available=bool(found), structure_source_id=structure_source['source_id'] if structure_source else None))
        comparison_inputs[norm['norm_id']] = (index, original_pub_id, publication_texts, structure_source)
    for row in candidates:
        norm = norm_by_id.get(row['norm_id'])
        if not norm:
            continue
        index, original_pub_id, htmls, structure_source = comparison_inputs[row['norm_id']]
        part = 'art37_cpt_inc21' if row['provision_id']=='art-37-inc-XXI' else 'art193_cpt_inc2' if row['provision_id']=='art-193-inc-II' else row['provision_id'].replace('-', '')
        candidate_text, sid, kind = '', None, None
        # MP/LC versions require separate reconstruction; never compare to original text.
        if row['version_id'] == 'original' and part in index:
            candidate_text = original_text(index[part][0], norm['date'])
            sid, kind = structure_source['source_id'], 'same_original_version_candidate'
        elif norm['key'] == 'lei8666':
            pubid = norm['provided_publication']
            if pubid in htmls:
                html, source = htmls[pubid]
                candidate_text = article(html, row['provision_id'])
                sid, kind = source['source_id'], 'consolidated_html_comparison_history_unverified'
        if not candidate_text and row['version_id']=='original' and original_pub_id in htmls:
            html, source = htmls[original_pub_id]
            candidate_text = article(html, row['provision_id'])
            sid, kind = source['source_id'], 'original_publication_html_fallback'
        equal = bool(candidate_text) and canonical(candidate_text) == canonical(row['text'])
        status = 'normalized_text_match' if equal else 'text_difference_review' if candidate_text else 'version_not_reconstructed'
        comparisons.append(dict(unit_id=row['unit_id'], urn_norma=norm['urn'], current_source_id=row['source_id'], candidate_source_id=sid, comparison_kind=kind, status=status, current_text=row['text'], candidate_text=candidate_text or None, normalization_policy='Unicode NFKC, casefold and word/number tokens; punctuation ignored; not semantic equivalence', strict_text_match=plain(row['text']) == plain(candidate_text) if candidate_text else None, similarity_ratio=round(difflib.SequenceMatcher(None,canonical(row['text']),canonical(candidate_text)).ratio(),4) if candidate_text else None, selected_source_id=row['source_id'], selection_status='retain_current_pending_temporal_review', selection_rationale='Text agreement is not validation of legal applicability; no automatic source replacement.'))
    # Bounded supporting documents for the temporal conflict; no crawl of the acervo.
    ato_urn = 'urn:lex:br:presidente.congresso.nacional:ato:2023-08-03;51'
    raw, ato_source = collector.get('ato51-metadados', 'senado',
        'https://legis.senado.leg.br/dadosabertos/legislacao/urn?' + urlencode({'urn': ato_urn}),
        '.json', 'temporal_review_metadata', urn_norma=ato_urn)
    if raw:
        for doc in as_list(json.loads(raw).get('DetalheDocumento', {}).get('documentos', {}).get('documento')):
            pub = next((p for p in as_list(doc.get('publicacoes', {}).get('publicacao')) if p.get('tipo')=='PUB' and p.get('idBinario')), None)
            if pub:
                collector.get('ato51-publicacao-'+str(pub['idBinario']), 'senado',
                    f"https://legis.senado.leg.br/norma/{doc['id']}/publicacao/{pub['idBinario']}",
                    '.html', 'temporal_review_publication', urn_norma=ato_urn)
                break
    collector.get('mp1167-tramitacao', 'senado',
        'https://www.congressonacional.leg.br/materias/medidas-provisorias/-/mpv/156662',
        '.html', 'temporal_review_proceedings')
    out = root/'curadoria'
    write_json(out/'cobertura-piloto-senado.json', {'norms': coverage, 'current_run_failures': collector.failures})
    write_jsonl(out/'publicacoes-senado.jsonl', publications)
    write_jsonl(out/'dispositivos-senado.jsonl', structures)
    write_jsonl(out/'historico-arts-191-193-senado.jsonl', histories)
    write_jsonl(out/'metadados-lexml.jsonl', lexmeta)
    write_jsonl(out/'comparacao-fontes-piloto.jsonl', comparisons)
    # Enrich identities only; preserve all candidate texts and source selections.
    for row in candidates:
        if row['norm_id'] in norm_by_id:
            row['urn_norma'] = norm_by_id[row['norm_id']]['urn']
    write_jsonl(out/'unidades-candidatas.jsonl', candidates)
    collector.manifest['last_run'] = dict(generated_at=datetime.now(timezone.utc).isoformat(), offline=offline, source_ids=sorted(collector.used), failures=collector.failures)
    write_json(collector.path, collector.manifest)
    generate_report(root, coverage, comparisons, histories, collector)
    return coverage, comparisons, histories, collector



def generate_report(root, coverage, comparisons, histories, collector):
    matches = sum(r['status']=='normalized_text_match' for r in comparisons)
    pending = sum(r['status']=='version_not_reconstructed' for r in comparisons)
    source_by_id = {r['source_id']:r for r in collector.manifest['sources']}
    def link(sid):
        if sid not in source_by_id:
            return sid + ' (não obtido; consultar erros do manifesto)'
        r=source_by_id[sid]
        return f"[{sid}]({r['official_url']})"
    lines = [
        '# Relatório de cobertura — piloto Senado/LexML', '',
        'Gerado pelo coletor a partir dos snapshots. Consulta das fontes: ' +
        min(r['retrieved_at'] for r in source_by_id.values()) + ' a ' +
        max(r['retrieved_at'] for r in source_by_id.values()) + '.', '',
        '**Estado:** piloto de aquisição e comparação textual; corpus e gabaritos ainda não congelados.', '',
        '## Cobertura observada', '',
        '| Norma | Metadados | Partições estruturadas solicitadas/localizadas | Publicação indicada pelo usuário |',
        '|---|---|---|---|']
    for r in coverage:
        lines.append(f"| {r['norm_id']} | {'Obtidos' if r['metadata_found'] else 'Ausentes'} | {len(r['structured_parts_found'])}/{len(r['requested_parts'])} localizadas | {r['provided_publication_id']} ({r['provided_publication_type']}) |")
    lines += ['',
        'A resposta estruturada é JSON-LD do Normas.leg.br, com `hasPart`, `workExample` e, em determinadas versões, `temporalCoverage`. Fragmentos contêm marcação do namespace LexML, mas esta coleta não comprova exportação integral em XML LexML. A ausência de árvore na resposta da Lei nº 8.666 limita este piloto; não prova inexistência em outros serviços.', '',
        'A publicação 34147981 da Lei nº 14.133 é classificada como VEP; a original é 33383820. A publicação 34620005 da Lei nº 8.666 é ATMVACD, texto atualizado multivigente da Câmara, hospedado pelo Senado. Não constitui conferência editorial independente da Câmara. A publicação 16434817 da Constituição é ATMVA. Os tipos e IDs completos estão em `publicacoes-senado.jsonl`.', '',
        '## Comparação com a curadoria existente', '',
        f'- {len(comparisons)} unidades comparadas; {matches} coincidências de tokens normalizados; {pending} versões não reconstruídas; ' + str(sum(r['status']=='text_difference_review' for r in comparisons)) + ' divergências textuais nos recortes reconstruídos.',
        '- Normalização: NFKC Unicode, caixa e tokens de palavras/números; pontuação ignorada. Coincidência não demonstra equivalência jurídica ou vigência. Os textos completos e o indicador de igualdade estrita permanecem no JSONL.',
        '- A comparação estruturada reconstrói apenas a redação de origem, sem concatenar todas as versões. As redações MP/LC do art. 193, II, ainda exigem reconstrução e revisão dos filhos/alíneas.',
        '- IDs, textos, intervalos e fontes textuais atuais foram preservados. Acrescentou-se somente `urn_norma` nas unidades destas três normas.', '',
        '## Escolha das fontes', '',
        '| Grupo | Decisão do piloto |', '|---|---|',
        '| Constituição e Lei nº 14.133, redações originais selecionadas | Senado/Normas é candidato preferencial para estrutura; manter a fonte atual até revisão temporal e aprovação da unidade. |',
        '| Lei nº 8.666 | Manter Câmara para os textos selecionados; usar Senado para metadados/publicações e conferir histórico por ato modificador. |',
        '| Art. 193, II, redações MP/LC | Manter os recortes atuais dos atos modificadores, em revisão; não aplicar automaticamente a cronologia do Normas. |',
        '| Demais normas/decretos | Fora deste piloto; permanecem na coleta da Câmara. |',
        '| LexML | Identificação e metadados; nenhum texto do catálogo foi indexado como dispositivo. |', '',
        '## Pendências dos arts. 191 e 193, II', '',
        f'Foram preservados {len(histories)} registros de versões dos dois recortes e de seus filhos, com texto, URN, ponteiro JSON e intervalos exatamente como recebidos. Eles não equivalem a esse número de dispositivos independentes.', '',
        '1. **Art. 191:** o Normas registra alteração em 31/03/2023 e restauração em 03/08/2023; o Congresso e o Ato nº 51 informam encerramento da vigência da MP em 28/07/2023. Distinguir o evento jurídico e a data do ato declaratório antes de definir intervalos. Não adotar o marco de agosto como fim da vigência da MP sem revisão.',
        '2. **Art. 193, II:** o Normas registra a alteração da LC nº 198 em 28/06/2023 e depois uma restauração do texto original em 03/08/2023. Essa sequência entra em conflito com a redação da LC já preservada no corpus e com a leitura do prazo de 30/12/2023. Não concluir que a LC deixou de produzir efeitos por causa desse registro: conferir o ato declaratório, a LC e a compilação de outras fontes.',
        '3. **Convenção dos intervalos:** o campo `temporalCoverage` foi preservado sem converter fim inclusivo/exclusivo. A semântica do campo deve ser confirmada antes de mapear para `valid_to_exclusive`.',
        '4. **Versão de artigo completo:** recompor caput, incisos e parágrafos da mesma data, com as relações de inclusão/supressão; o caput isolado não é uma versão completa do art. 191.', '',
        'A comparação textual não resolve essas pendências. As datas candidatas e os rascunhos de gabarito não foram promovidos a dados validados.', '',
        '## Evidência e reprodução', '',
        '- ' + link('lei14133-normas') + '; ' + link('cf1988-normas') + '; ' + link('lei8666-normas') + '.',
        '- ' + link('mp1167-tramitacao') + '; ' + link('ato51-metadados') + '.',
        '- [LC nº 198 — texto oficial](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp198.htm); cópia da Câmara já preservada no manifesto principal.',
        '- [Manifesto do piloto](../manifesto-piloto-senado.json), [comparações](comparacao-fontes-piloto.jsonl), [histórico bruto](historico-arts-191-193-senado.jsonl).', '',
        f"Falhas de aquisição nesta execução: {len(collector.failures)}. Tentativas anteriores permanecem no campo `errors` do manifesto, mesmo quando o documento foi obtido depois. Snapshots com aviso de enquadramento HTTP têm o aviso registrado; representações JSON foram analisadas integralmente e streams gzip foram descomprimidos com validação de integridade.", '',
        'O endpoint do frontend Normas é uma dependência observada, sem garantia de estabilidade da API pública. Usar os snapshots e o modo offline para reproduzir o piloto.', '',
        '```bash', 'python3 scripts/coletar_piloto_senado.py', 'python3 scripts/coletar_piloto_senado.py --offline', '```', '',
        'Os comandos partem da raiz do projeto. O caminho padrão do dataset é resolvido pela localização do script; `--dataset-dir` permite indicar outra cópia. Chamadas à OpenAI, construção de grafo e execução de benchmark não integram este piloto.', '']
    (root/'curadoria/relatorio-piloto-senado.md').write_text('\n'.join(lines), encoding='utf-8')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset-dir', type=Path, default=Path(__file__).resolve().parents[1]/'dataset')
    parser.add_argument('--offline', action='store_true', help='Rebuild outputs using verified cached snapshots only')
    args=parser.parse_args()
    coverage, comparisons, histories, collector = run(args.dataset_dir.resolve(), args.offline)
    print('Normas:',len(coverage),'Comparações:',len(comparisons),'Registros históricos:',len(histories),'Falhas nesta execução:',len(collector.failures))
    if collector.failures:
        raise SystemExit(1)


if __name__=='__main__':
    main()
