#!/usr/bin/env python3
"""Build the bounded documentary dataset; no LLM calls or retrieval experiments.

Existing sources/candidates remain untouched. The only extra act is Decree
11.137/2022, necessary to document a simple development-time textual change.
"""
import argparse
import copy
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from coletar_piloto_senado import Collector, as_list, article, canonical, plain, sha, write_json, write_jsonl

ROOT = Path(__file__).resolve().parents[1]
START, END = '2022-01-26', '2023-06-28'
REVIEWER = 'Codex; revisão documental assistida por IA, sem revisão jurídica independente'


def build(root, offline):
    sources = {}
    for name in ['manifesto-fontes.json', 'manifesto-piloto-senado.json']:
        for row in json.loads((root/name).read_text())['sources']:
            sources[row['source_id']] = row
    collector = Collector(root, offline, 'manifesto-recorte-48h.json')
    urn = 'urn:lex:br:federal:decreto:2022-07-18;11137'
    raw, _ = collector.get('decreto11137-metadados', 'senado',
        'https://legis.senado.leg.br/dadosabertos/legislacao/urn?urn=urn%3Alex%3Abr%3Afederal%3Adecreto%3A2022-07-18%3B11137',
        '.json', 'norm_metadata', urn_norma=urn)
    if not raw:
        raise RuntimeError('Metadados do Decreto 11.137 indisponíveis; consultar manifesto')
    doc = as_list(json.loads(raw)['DetalheDocumento']['documentos']['documento'])[0]
    pub = next(p for p in as_list(doc['publicacoes']['publicacao']) if p['tipo']=='PUB')
    if pub['data'] != '19/07/2022':
        raise ValueError('Data de publicação diferente da conferida no protocolo')
    raw, extra = collector.get('decreto11137-original','senado',
        f"https://legis.senado.leg.br/norma/{doc['id']}/publicacao/{pub['idBinario']}",
        '.html','original',publication_date='2022-07-19',urn_norma=urn)
    if not raw:
        raise RuntimeError('Publicação original indisponível')
    sources.update({r['source_id']:r for r in collector.manifest['sources']})
    all_candidates = [json.loads(l) for l in (root/'curadoria/unidades-candidatas.jsonl').read_text().splitlines()]
    old = {r['unit_id']:r for r in all_candidates}
    chosen = []
    for row in all_candidates:
        n,p,v = row['norm_id'],row['provision_id'],row['version_id']
        keep = (n=='br-cf-1988' or
                n=='br-lei-8666-1993' and p in ['art-2','art-66'] or
                n=='br-lei-14133-2021' and v in ['original','mp-1167'] or
                n=='br-decreto-10818-2021' or
                n=='br-decreto-10947-2022' and p!='art-1-caput')
        if keep:
            r=copy.deepcopy(row)
            r.update(role='index',annotation_status='document_checked_single_ai_reviewer',reviewer=REVIEWER,
                     reviewed_at='2026-12-05',reviewed_window={'from_inclusive':START,'to_exclusive':END},
                     source_ids=[r['source_id']],applicability_conditions=[])
            # Historical contracts are explicitly constrained in the question.
            if n=='br-lei-8666-1993':
                r.update(valid_from='1993-06-22',valid_to_exclusive=None,
                         scenario_conditions=[],annotation_rationale='Redação literal conferida nas publicações original e consolidada; uso restrito à janela do experimento e, para o art. 66, ao regime contratual expressamente informado.')
                r['verification_source_ids']=['lei8666-publicacao-15718520','lei8666-consolidada']
                original_src=sources['lei8666-publicacao-15718520']
                original_text=article((root/original_src['snapshot']).read_text(encoding=original_src['encoding']),p)
                if p=='art-2':
                    r.update(unit_id='br-lei-8666-1993__art-2__original',version_id='original',text=original_text,
                        source_id=original_src['source_id'],source_snapshot=original_src['snapshot'],source_hash=original_src['sha256'],
                        official_url=original_src['official_url'],source_ids=[original_src['source_id']],
                        annotation_rationale='Distrator com texto da publicação original do Senado. Diferença editorial preservada: original traz acordo de vontades; consolidação da Câmara traz acordo de vontade. Não tratada como alteração normativa.')
                else:
                    assert canonical(original_text)==canonical(r['text']), 'Art. 66 divergiu da publicação original'
            r['temporal_status']='reviewed_within_bounded_window_not_global_history'
            if n!='br-lei-8666-1993':
                r['annotation_rationale']='Texto conferido nas fontes preservadas para as datas do recorte; revisão documental assistida restrita à janela declarada, sem afirmar histórico global completo.'
            chosen.append(r)
    def add(source, norm, provision, version, text, start, end=None, provenance=None):
        r=copy.deepcopy(source)
        r.update(unit_id=f'{norm}__{provision}__{version}',norm_id=norm,provision_id=provision,version_id=version,
                 text=text,valid_from=start,valid_to_exclusive=end,role='index',source_ids=provenance or [source['source_id']],
                 annotation_status='document_checked_single_ai_reviewer',reviewer=REVIEWER,reviewed_at='2026-12-05',
                 reviewed_window={'from_inclusive':START,'to_exclusive':END},temporal_status='reviewed_within_bounded_window_not_global_history',
                 scenario_conditions=[],applicability_conditions=[])
        chosen.append(r)
        return r
    caput=old['br-decreto-10947-2022__art-1-caput__original']
    add(caput,'br-decreto-10947-2022','art-1','original',caput['text'],'2022-01-26','2022-07-19')
    full=plain(raw.decode(extra['encoding']))
    paragraph=full[full.index('Parágrafo único.'):full.index('Art. 2º')]
    paragraph=re.sub(r'[”"]\s*\(NR\)\s*$','',paragraph).strip()
    revised=add(caput,'br-decreto-10947-2022','art-1','decreto-11137',caput['text']+' '+paragraph,
                '2022-07-19',provenance=['decreto10947-original','decreto11137-original'])
    revised.update(source_id='decreto11137-original',source_snapshot=extra['snapshot'],source_hash=extra['sha256'],
                   official_url=extra['official_url'],publication_date='2022-07-19',
                   annotation_rationale='Reconstrução explícita: caput original preservado + parágrafo único inserido pelo art. 1º do Decreto 11.137; vigência pela publicação, conforme art. 2º. Dispensa o decreto, sem dispensar o princípio do planejamento.')
    mp=(root/sources['mp1167-original']['readable_snapshot']).read_text()
    mp=' '.join(mp.split())
    a=mp.index('Art. 191.');b=mp.index('Art. 193.',a)
    text=mp[a:b].strip().rstrip('"').strip()
    text=re.sub(r'[”"]\s*\(NR\)\s*["“]?\s*$','',text).strip()
    source=old['br-lei-14133-2021__art-191__original']
    revised=add(source,'br-lei-14133-2021','art-191','mp-1167',text,'2023-03-31',provenance=['mp1167-original','lei14133-normas'])
    src=sources['mp1167-original']
    revised.update(source_id=src['source_id'],source_snapshot=src['snapshot'],source_hash=src['sha256'],official_url=src['official_url'],
                   publication_date='2023-03-31',annotation_rationale='Artigo completo da MP, inclusive incisos e §§ 1º/2º. Anotação usada somente até 27/06/2023; sem decidir perda de eficácia ou restauração posteriores.')
    for r in chosen:
        r['text_sha256']=sha(r['text'].encode())
        # Retrieval uses the declared scenario; there is no hidden list of gold IDs.
        if r['norm_id']=='br-decreto-10947-2022':
            r['applicability_conditions']=[{'kind':'institutional_scope','evidence_role':'governing_scope_rule' if r['provision_id']=='art-1' else 'operational_requirement','military_commands_exempt_from':'2022-07-19',
                'exception':'Princípio legal do planejamento permanece; a dispensa refere-se ao cumprimento deste decreto.',
                'evidence_source_ids':['decreto11137-original']}]
    byid={r['unit_id']:r for r in chosen}
    def uid(norm, provision, version='original'):
        key=f'{norm}__{provision}__{version}'
        assert key in byid,key
        return key
    law,oldlaw,lux,plan='br-lei-14133-2021','br-lei-8666-1993','br-decreto-10818-2021','br-decreto-10947-2022'
    questions=[]
    def pair(family,split,stem,dates,scenario,supports,answers,kind,category='multi_hop',variant='a'):
        for i,(date,support,answer) in enumerate(zip(dates,supports,answers),1):
            targets={byid[u]['norm_id']+':'+byid[u]['provision_id']:[u] for u in support}
            questions.append(dict(question_id=f'{family}-{variant}-{i}',family_id=family,split=split,question=stem,
                reference_date=date,scenario=scenario,category=category,temporal_pair_type=kind,
                sufficient_support_sets=[support],gold_support_ids=support,version_targets=targets,reference_answer=answer,
                annotation_status='document_checked_single_ai_reviewer',reviewer=REVIEWER,reviewed_at='2026-12-05',
                annotation_rationale='Cada suporte responde a uma parte explícita da consulta; sem usar atos posteriores à data. Datas afastadas dos dias de mudança para evitar precisão intradiária.'))
    before_after=['2022-07-18','2022-07-20']
    scopeold=uid(plan,'art-1');scopenew=uid(plan,'art-1','decreto-11137');principle=uid(law,'art-5');legalplan=uid(law,'art-12')
    pair('D01-planejamento','dev','O Comando da Marinha precisa cumprir o Decreto nº 10.947 na data indicada? Explique a relação com a autorização legal do plano anual e se o princípio do planejamento continua exigível.',before_after,
         {'institution':'Comando da Marinha','chosen_regime':'Lei 14.133/2021'},
         [[scopeold,legalplan,principle],[scopenew,legalplan,principle]],
         ['O âmbito original alcança a administração federal, sem a dispensa posterior para os Comandos; o art. 12, VII, prevê o plano na forma de regulamento e o art. 5º mantém o planejamento como princípio.',
          'O parágrafo único dispensa o Comando de cumprir este decreto. A dispensa não afasta o princípio do planejamento do art. 5º; o art. 12, VII, é o fundamento legal do plano anual.'],'text_change')
    pair('D01-planejamento','dev','Um ministério civil federal está dispensado de cumprir o Decreto nº 10.947 na data indicada? Relacione seu âmbito com a autorização legal para o plano anual.',before_after,
         {'institution':'Ministério civil federal','chosen_regime':'Lei 14.133/2021'},[[scopeold,legalplan],[scopenew,legalplan]],
         ['Não há dispensa nesse recorte: o caput alcança a administração federal e regulamenta o art. 12, VII.',
          'A dispensa incluída é específica dos Comandos militares, não do ministério civil; caput e art. 12, VII, permanecem como suporte.'],'stable_answer_changed_version',variant='b')
    pair('D01-planejamento','dev','Para um ministério civil federal, qual fundamento legal autoriza o plano de contratações anual e qual é o prazo regulamentar para elaborá-lo, consolidá-lo e aprová-lo?',before_after,
         {'institution':'Ministério civil federal','chosen_regime':'Lei 14.133/2021'},[[legalplan,uid(plan,'art-6')]]*2,
         ['Art. 12, VII: elaboração na forma de regulamento. Art. 6º do decreto: até a primeira quinzena de maio; seu § 2º inclui elaboração, consolidação e aprovação.']*2,'stable_control',variant='c')
    pair('D02-principios','dev','Qual dispositivo da Lei nº 14.133 enumera planejamento, transparência e segregação de funções entre os princípios aplicáveis?',before_after,
         {'chosen_regime':'Lei 14.133/2021'},[[principle]]*2,['Art. 5º da Lei nº 14.133/2021.']*2,'stable_control',category='factual')
    transition=['2023-03-15','2023-04-15'];v191=uid(law,'art-191');mp191=uid(law,'art-191','mp-1167');v193=uid(law,'art-193-inc-II');mp193=uid(law,'art-193-inc-II','mp-1167')
    pair('T01-transicao','test','Como a regra de opção entre regimes de contratação se articula com o prazo de revogação anunciado na data indicada? Informe as condições da opção e o limite previsto naquele momento, sem aplicar mudanças posteriores.',transition,
         {'institution':'Órgão federal civil','procedure':'novo procedimento','chosen_regime':'opção ainda em análise'},[[v191,v193],[mp191,mp193]],
         ['A redação original permite opção até o prazo do art. 193, II: após dois anos da publicação oficial da lei. Exige indicação expressa da opção no edital ou instrumento indicado e veda combinação de regimes.',
          'A MP permite opção condicionada à publicação do edital/ato autorizativo até 29/12/2023 e indicação expressa do regime. O art. 193, II, anuncia revogação em 30/12/2023; o § 2º do art. 191 veda combinação.'],'text_change')
    pair('T01-transicao','test','Como a Lei nº 14.133 define sua própria entrada em vigor e o prazo de revogação das leis anteriores na redação disponível nesta data? Distinga vigência da nova lei e revogação anunciada.',transition,
         {'scope':'redação disponível na data, sem retrospectiva'},[[uid(law,'art-194'),v193],[uid(law,'art-194'),mp193]],
         ['Art. 194: entrada em vigor na publicação. Art. 193, II, original: revogação após dois anos da publicação oficial, portanto não simultânea à entrada em vigor.',
          'Art. 194: entrada em vigor na publicação. Redação da MP para o art. 193, II: revogação anunciada em 30/12/2023. Não confundir essa data futura com a entrada em vigor da lei.'],'text_change',variant='b')
    stable=['2022-08-15','2023-04-15'];legalquality=uid(law,'art-20')
    pair('T02-bens','test','Para um ministério civil federal, como a regra legal de qualidade dos bens de consumo se combina com a definição regulamentar de luxo e a exceção por preço equivalente ao bem comum?',stable,
         {'institution':'Ministério civil federal','chosen_regime':'Lei 14.133/2021'},[[legalquality,uid(lux,'art-2'),uid(lux,'art-4')]]*2,
         ['A lei exige qualidade comum e veda luxo. O decreto define luxo por alta elasticidade-renda e características indicadas; seu art. 4º exclui do enquadramento, entre outras hipóteses, aquisição por preço equivalente ou inferior ao bem comum da mesma natureza.']*2,'stable_control')
    pair('T02-bens','test','Na classificação de um bem de consumo por órgão federal civil, quais critérios econômicos e temporais complementam a definição de luxo, e como se relacionam com a exigência legal de qualidade comum?',stable,
         {'institution':'Ministério civil federal','chosen_regime':'Lei 14.133/2021'},[[legalquality,uid(lux,'art-2'),uid(lux,'art-3')]]*2,
         ['Art. 20 exige qualidade comum. A definição do art. 2º do decreto é aplicada considerando a relatividade econômica e temporal do art. 3º, incluindo logística, evolução tecnológica, tendências, disponibilidade e suprimento.']*2,'stable_control',variant='b')
    pair('T02-bens','test','No planejamento de compras de um ministério civil federal, qual é o fundamento legal do plano anual e o que deve ocorrer com demandas por bens de luxo identificadas antes de sua elaboração?',stable,
         {'institution':'Ministério civil federal','chosen_regime':'Lei 14.133/2021'},[[legalplan,uid(lux,'art-6'),uid(lux,'art-5')]]*2,
         ['Art. 12, VII, fundamenta o plano anual. O art. 6º do Decreto 10.818 exige identificar bens de luxo e devolver a demanda para supressão/substituição; o art. 5º veda sua aquisição.']*2,'stable_control',variant='c')
    pair('T03-contrato','test','Um contrato federal assinado em 2020 sob a Lei nº 8.666 continua em execução. Qual dispositivo preserva seu regime e qual exige execução fiel às cláusulas e às normas desse regime?',stable,
         {'contract_signed_on':'2020-06-01','chosen_regime':'Lei 8.666/1993','scope':'contrato anterior à Lei 14.133'},[[uid(law,'art-190'),uid(oldlaw,'art-66','consolidada-coletada')]]*2,
         ['Art. 190 da Lei 14.133 preserva o regime do contrato anterior à sua entrada em vigor; art. 66 da Lei 8.666 exige execução fiel às cláusulas e às normas e responsabiliza pela inexecução.']*2,'stable_control')
    pair('T04-modalidades','test','Um órgão civil federal adotou expressamente a Lei nº 14.133 para comprar bens com padrões de desempenho e qualidade objetivamente definidos no edital por especificações usuais de mercado. Qual modalidade da lista legal deve adotar e qual critério legal fundamenta essa escolha?',stable,
         {'institution':'Órgão federal civil','chosen_regime':'Lei 14.133/2021','object':'bens comuns, conforme descrição da pergunta'},[[uid(law,'art-28'),uid(law,'art-29')]]*2,
         ['Art. 28 enumera pregão, concorrência, concurso, leilão e diálogo competitivo. Para o objeto descrito, pregão: o art. 29 estabelece sua adoção quando desempenho e qualidade podem ser objetivamente definidos no edital por especificações usuais de mercado.']*2,'stable_control')
    pair('T05-ambito','test','Qual dispositivo da Lei nº 14.133 estabelece sua aplicação às administrações públicas diretas, autárquicas e fundacionais da União, Estados, Distrito Federal e Municípios?',stable,
         {'scope':'âmbito administrativo geral da Lei 14.133'},[[uid(law,'art-1')]]*2,['Art. 1º da Lei nº 14.133/2021.']*2,'stable_control',category='factual')
    relations=[]
    def relation(a,b,kind,source_ids,rationale,hierarchical=False):
        relations.append(dict(relation_id=f'R48-{len(relations)+1:03}',source_unit_id=a,target_unit_id=b,relation_type=kind,
            evidence_source_ids=source_ids,annotation_rationale=rationale,hierarchy_factor_eligible=hierarchical,
            annotation_status='document_checked_single_ai_reviewer',reviewer=REVIEWER))
    for version in ['original','decreto-11137']:
        relation(uid(plan,'art-1',version),legalplan,'regulates',['decreto10947-original'],'O caput explicita regulamentação do art. 12, VII.',True)
    relation(uid(lux,'art-1'),legalquality,'regulates',['decreto10818-original'],'O art. 1º explicita regulamentação do art. 20.',True)
    relation(uid(lux,'art-6'),legalplan,'implements',['decreto10818-original'],'Remissão explícita ao art. 12, VII, da lei; plano anual.',True)
    relation(scopenew,principle,'preserves_principle',['decreto11137-original'],'A dispensa do decreto ressalva expressamente o art. 5º da lei.',True)
    for a,b in [(v191,v193),(mp191,mp193)]:relation(a,b,'refers_to',['lei14133-original' if a==v191 else 'mp1167-original'],'Remissão explícita ao prazo do art. 193, II.')
    for norm in [law,lux,plan]:
        units=[r for r in chosen if r['norm_id']==norm]
        # Same-norm links are structural connectors, not superior-law assertions.
        for a,b in zip(units,units[1:]):relation(a['unit_id'],b['unit_id'],'same_norm',[a['source_id'],b['source_id']],'Conector estrutural do corpus; fator hierárquico neutro.')
    for r in relations:
        a,b=byid[r['source_unit_id']],byid[r['target_unit_id']]
        r['valid_from']=max(a['valid_from'],b['valid_from'])
        ends=[v for v in [a['valid_to_exclusive'],b['valid_to_exclusive']] if v]
        r['valid_to_exclusive']=min(ends) if ends else None
        r['materialization_status']='annotation_only_no_graph_implementation_yet'
    relations=[r for r in relations if not r['valid_to_exclusive'] or r['valid_from'] < r['valid_to_exclusive']]
    write_jsonl(root/'corpus.jsonl',chosen)
    write_jsonl(root/'relations.jsonl',relations)
    for split in ['dev','test']:write_jsonl(root/f'questions-{split}.jsonl',[q for q in questions if q['split']==split])
    exclusion=dict(excluded_reference_dates_from='2023-06-28',reason='Adia LC 198 e a perda de eficácia/restauração da MP; nenhuma pergunta ou resposta poderá depender desses eventos.',
        omitted_candidate_ids=[r['unit_id'] for r in all_candidates if r['unit_id'] not in byid],
        excluded_evaluation_claims=['generalização a todo o direito brasileiro','isolamento dos efeitos temporal/hierárquico sem ablações','resultados inferenciais com uma família temporal no teste'])
    exclusion['omitted_records']=[dict(unit_id=r['unit_id'], reason=(
        'provenance_only_not_indexed' if r.get('role')=='provenance_only' else
        'replaced_by_two_full_article_versions' if r['provision_id']=='art-1-caput' else
        'LC_period_outside_evaluation_window' if r['version_id']=='lc-198' else
        'replaced_by_original_publication_due_editorial_difference' if r['norm_id']=='br-lei-8666-1993' and r['provision_id']=='art-2' else
        'not_required_by_reduced_questions')) for r in all_candidates if r['unit_id'] not in byid]
    write_json(root/'curadoria/exclusoes-recorte-48h.json',exclusion)
    files={name:sha((root/name).read_bytes()) for name in ['corpus.jsonl','relations.jsonl','questions-dev.jsonl','questions-test.jsonl']}
    sourceids=sorted({s for r in chosen for s in r['source_ids']}|{'decreto11137-metadados'})
    for sid in sourceids:
        r=sources[sid];assert sha((root/r['snapshot']).read_bytes())==r['sha256']
    write_json(root/'manifesto-dataset-48h.json',dict(schema_version='1.0',status='inputs_fixed_for_engineering_pilot_not_final_run',
        reviewed_window={'from_inclusive':START,'to_exclusive':END},source_ids=sourceids,source_hashes={s:sources[s]['sha256'] for s in sourceids},
        files=files,counts=dict(units=len(chosen),relations=len(relations),dev=sum(q['split']=='dev' for q in questions),test=sum(q['split']=='test' for q in questions),families=len({q['family_id'] for q in questions})),
        annotation_review=dict(reviewer=REVIEWER,human_review_completed=False,independent_review_completed=False),
        parameter_policy=dict(temporal_lambda=0.1,hierarchy_beta=1.5,selection='fixed_before_runs_no_test_tuning'),
        excluded_reference_dates_from='2023-06-28',experiment_execution_status='not_run'))
    print('Recorte preparado:',len(chosen),'unidades;',len(questions),'consultas;',len(relations),'relações. Nenhum experimento executado.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset-dir',type=Path,default=ROOT/'dataset')
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    build(args.dataset_dir.resolve(),args.offline)
