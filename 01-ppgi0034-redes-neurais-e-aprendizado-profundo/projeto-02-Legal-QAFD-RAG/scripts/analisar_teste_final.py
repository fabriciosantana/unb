#!/usr/bin/env python3
"""Post-process frozen test artifacts; no retrieval, model calls or parameter changes."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
METHODS=['V','Q','QF','LTH']
KEYS=['recall@1','recall@5','recall@10','version@1','version@5','version@10','complete@5','complete@10','contamination@5','contamination@10','context_complete']


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def average(values):
    values=[v for v in values if v is not None]
    return sum(values)/len(values) if values else None


def write_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def analyze(run_dir):
    manifest=json.loads((run_dir/'manifest.json').read_text())
    frozen=json.loads((PROJECT/'gestao/configuracao-congelada.json').read_text())
    rows=[json.loads(l) for l in (run_dir/'rankings.jsonl').read_text().splitlines()]
    gold={r['question_id']:r for r in [json.loads(l) for l in (PROJECT/'dataset/questions-test.jsonl').read_text().splitlines()]}
    corpus={r['unit_id']:r for r in [json.loads(l) for l in (PROJECT/'dataset/corpus.jsonl').read_text().splitlines()]}
    assert manifest['status']=='complete' and manifest['run_kind']=='empirical_test' and manifest['split']=='test'
    assert manifest['dataset_files']==frozen['dataset_files']
    assert manifest['integration_module_hashes']==frozen['integration_module_hashes']
    assert manifest['response_models']==frozen['expected_response_models']
    assert manifest['upstream_commit']==frozen['upstream_commit']
    assert hashlib.sha256((PROJECT/'gestao/configuracao-piloto.json').read_bytes()).hexdigest()==frozen['config_sha256']
    for name,h in frozen['dataset_files'].items():assert digest(PROJECT/'dataset'/name)==h
    assert len(rows)==64 and len({(r['question_id'],r['method']) for r in rows})==64
    assert {(q,m) for q in gold for m in METHODS}=={(r['question_id'],r['method']) for r in rows}
    assert not any(r['error'] for r in rows)
    assert all(r['diffusion'].get('neutral_matches_upstream') for r in rows if r['method']=='Q')
    assert all(r['context']['tokens']<=3000 for r in rows)
    # Independent checks of the two primary metrics, without calling the evaluated implementation.
    for r in rows:
        top=list(dict.fromkeys(r['ranking']))[:5];g=gold[r['question_id']]
        recall=max(sum(u in top for u in support)/len(support) for support in g['sufficient_support_sets'])
        values=[]
        for target,acceptable in g['version_targets'].items():
            first=next((u for u in top if corpus[u]['norm_id']+':'+corpus[u]['provision_id']==target),None)
            values.append(int(first in acceptable))
        assert abs(recall-r['metrics']['recall@5'])<1e-12
        assert abs(average(values)-r['metrics']['version@5'])<1e-12
    families=sorted({r['family_id'] for r in rows})
    out=run_dir/'analysis';out.mkdir(exist_ok=True)
    table=[];family_table=[]
    summaries=json.loads((run_dir/'summary.json').read_text())
    for method in METHODS:
        for family in families:
            subset=[r for r in rows if r['method']==method and r['family_id']==family]
            family_table.append({'method':method,'family_id':family,'questions':len(subset),**{k:average([r['metrics'][k] for r in subset]) for k in KEYS}})
        record={'method':method,**{k:average([r[k] for r in family_table if r['method']==method]) for k in KEYS},
                'failures':sum(r['error'] is not None for r in rows if r['method']==method),
                'nonconverged':sum(r['diffusion'].get('converged') is False for r in rows if r['method']==method)}
        for k in KEYS:assert abs(record[k]-summaries[method]['family_macro'][k])<1e-12
        table.append(record)
    write_csv(out/'metrics-by-method.csv',table);write_csv(out/'metrics-by-family.csv',family_table)
    method_map={r['method']:r for r in table}
    diffs=[];paired=[];bykey={(r['question_id'],r['method']):r for r in rows}
    for other in ['Q','QF','V']:
        diff={'comparison':'LTH - '+other,**{k:method_map['LTH'][k]-method_map[other][k] for k in KEYS}}
        diffs.append(diff)
        for question in gold:
            paired.append({'comparison':diff['comparison'],'question_id':question,'family_id':gold[question]['family_id'],
                           **{k:bykey[question,'LTH']['metrics'][k]-bykey[question,other]['metrics'][k] for k in KEYS}})
    write_csv(out/'macro-differences.csv',diffs);write_csv(out/'paired-differences.csv',paired)
    # Keep all improvements and regressions, not just favorable case studies.
    cases={other:{'improved_recall':[r['question_id'] for r in paired if r['comparison']=='LTH - '+other and r['recall@5']>1e-12],
                  'worse_recall':[r['question_id'] for r in paired if r['comparison']=='LTH - '+other and r['recall@5']<-1e-12],
                  'improved_version':[r['question_id'] for r in paired if r['comparison']=='LTH - '+other and r['version@5']>1e-12],
                  'worse_version':[r['question_id'] for r in paired if r['comparison']=='LTH - '+other and r['version@5']<-1e-12]}
           for other in ['Q','QF','V']}
    (out/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
    percent=lambda v:f'{100*v:.2f}%'
    report=['# Teste final — recuperação de dispositivos jurídico-temporais','',
            '16 consultas, cinco famílias, quatro métodos; configuração e insumos congelados. Métricas principais: média dentro da família e depois entre as cinco famílias. Nenhuma consulta excluída.','',
            '| Método | Recall@5 | Versão@5 | Suporte completo@5 | Contaminação@5 |', '|---|---:|---:|---:|---:|']
    for r in table:report.append('| '+r['method']+' | '+' | '.join(percent(r[k]) for k in ['recall@5','version@5','complete@5','contamination@5'])+' |')
    report+=['','## Diferenças pareadas principais','',
             '| Comparação | Recall@5 (p.p.) | Versão@5 (p.p.) | Contaminação@5 (p.p.) |','|---|---:|---:|---:|']
    for d in diffs:report.append('| '+d['comparison']+' | '+' | '.join(f"{100*d[k]:+.2f}" for k in ['recall@5','version@5','contamination@5'])+' |')
    report+=['','## Interpretação','',
        'LTH melhorou cobertura e seleção de versão em relação a Q, mas não superou QF. O filtro simples teve os maiores Recall@5 e acurácia de versão@5 agregados e contaminação zero. O resultado é compatível com benefício de incorporar informação temporal neste recorte, sem demonstrar valor adicional da ponderação conjunta sobre filtragem. Sem LT/LH não se isolam as contribuições temporal e hierárquica.', '',
        'Na família temporal T01, QF e LTH recuperaram todos os suportes em top-5 e atingiram acurácia de versão 1.0; Q obteve Recall@5 0.875 e versão@5 0.75. A contaminação de LTH nessa família foi 0.05, pois sua penalidade é suave. Há somente uma mudança normativa no teste; as quatro consultas dessa família não são quatro eventos independentes.', '',
        'As regressões também foram preservadas: T03-contrato permaneceu com Recall@5 0.5 nos métodos em grafo, contra 1.0 em V. Em T02-bens, QF teve Recall@5 0.7222 contra 0.6667 de LTH. Em T04-modalidades os métodos em grafo tiveram Recall@5 1.0, enquanto V teve 0.0 em top-5. Não há superioridade uniforme entre tarefas.', '',
        'As 48 execuções em grafo atingiram 5.000 iterações sem convergir; a interpretação é de rankings sob orçamento fixo, não de ótimos convergidos ou das garantias teóricas do artigo. Não houve falhas de API. A geração de respostas finais não foi executada: não se conclui sobre correção ou fundamentação de respostas geradas.', '',
        'A amostra tem cinco famílias, corpus pequeno, revisão documental assistida por IA e nenhuma revisão jurídica independente. Não foram calculados testes de significância ou feitas alegações de generalização ampla. Diferenças de latência não isolam velocidade do método, pois chamadas compartilhadas reutilizam cache.', '',
        '## Artefatos','',
        '- [Métricas por método](metrics-by-method.csv), [por família](metrics-by-family.csv) e [diferenças pareadas](paired-differences.csv).',
        '- [Casos favoráveis e regressões](cases.json), [rankings originais](../rankings.jsonl) e [manifesto original](../manifest.json).',
        '- [Figura PDF](primary-metrics.pdf), [PNG](primary-metrics.png) e [tabela LaTeX](primary-table.tex).','']
    (out/'report.md').write_text('\n'.join(report))
    latex=['% Generated from frozen test artifacts; values in percent. Requires booktabs.',r'\begin{tabular}{lrrrr}',r'\toprule',r'Método & Recall@5 & Versão@5 & Completo@5 & Contam.@5 \\',r'\midrule']
    for r in table:latex.append(r['method']+' & '+' & '.join(f"{100*r[k]:.2f}" for k in ['recall@5','version@5','complete@5','contamination@5'])+r' \\')
    latex += [r'\bottomrule',r'\end{tabular}']
    (out/'primary-table.tex').write_text('\n'.join(latex)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    fig,axes=plt.subplots(1,3,figsize=(9,3.1),layout='constrained')
    for ax,key,title in zip(axes,['recall@5','version@5','contamination@5'],['Recall@5','Acurácia de versão@5','Contaminação temporal@5']):
        vals=[r[key] for r in table]
        bars=ax.bar(METHODS,vals,color=['#7b8794','#496b8a','#27836d','#bb6a25'],width=.65)
        ax.set_title(title,fontsize=10);ax.yaxis.set_major_formatter(PercentFormatter(1))
        ax.set_ylim(0,1 if key!='contamination@5' else .2)
        ax.spines[['top','right']].set_visible(False)
        ax.set_axisbelow(True);ax.grid(axis='y',alpha=.2)
        ax.bar_label(bars,labels=[f'{100*v:.1f}' for v in vals],padding=3,fontsize=8)
    fig.savefig(out/'primary-metrics.pdf',bbox_inches='tight')
    fig.savefig(out/'primary-metrics.png',dpi=200,bbox_inches='tight');plt.close(fig)
    audit={'input_hashes':{name:digest(run_dir/name) for name in ['manifest.json','rankings.jsonl','summary.json']},
           'analysis_code_sha256':digest(Path(__file__)),'configuration_matches_freeze':True,'model_matches_development':True,
           'primary_metrics_independently_recomputed':True,'matrix_rows':64,'neutral_equivalence_checks':16,
           'test_repetitions':1,'frozen_parameters_changed':False,'matplotlib_version':matplotlib.__version__}
    (out/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print('Análise e validação concluídas:',out)
    print(json.dumps(diffs,indent=2))
    print('Casos:',json.dumps(cases,ensure_ascii=False))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True)
    args=p.parse_args();analyze(args.run_dir.resolve())
