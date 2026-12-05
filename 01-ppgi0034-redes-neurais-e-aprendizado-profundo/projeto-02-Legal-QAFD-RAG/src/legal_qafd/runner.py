import argparse
import ast
import copy
import hashlib
import json
import logging
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch
import numpy as np

from .backends import CachedLLM,CachedEmbedding,StoreView,digest,save_json
from .upstream import load
from .temporal import eligible,query_input,query_text
from .metrics import distinct,evaluate,aggregate
from .diffusion import run as diffuse
from .graph import origin_data,filtered_builder,augment

PROJECT=Path(__file__).resolve().parents[2]


def read_rows(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines()]


def make_chunks(units,tokenizer,config,compute_id):
    records=[]
    for unit in units:
        tokens=tokenizer.encode(unit['text'])
        start=0;number=0
        while start<len(tokens):
            header=f"[{unit['unit_id']} | fragmento {number}]\n"
            length=config['chunk_tokens']-len(tokenizer.encode(header))
            if length<=config['chunk_overlap']:raise ValueError('Cabeçalho excede limite do fragmento')
            end=min(len(tokens),start+length)
            text=header+tokenizer.decode(tokens[start:end])
            records.append({'chunk_id':compute_id(text,'chunk-'),'unit_id':unit['unit_id'],'number':number,'text':text,'token_start':start,'token_end':end})
            if end==len(tokens):break
            start=end-config['chunk_overlap'];number+=1
    if len({r['chunk_id'] for r in records})!=len(records):raise ValueError('Fragmentos colapsaram IDs de versões')
    return records


def make_context(ranking,corpus,tokenizer,budget):
    text='';complete=[];included=[]
    for uid in distinct(ranking)[:10]:
        document=f"[{uid}]\n{corpus[uid]['text']}\n\n"
        combined=text+document
        if len(tokenizer.encode(combined))<=budget:
            text=combined;complete.append(uid);included.append({'unit_id':uid,'complete':True})
        else:
            # Tokenize the combined string; BPE boundaries can change on concatenation.
            text=tokenizer.decode(tokenizer.encode(combined)[:budget])
            included.append({'unit_id':uid,'complete':False})
            break
    assert len(tokenizer.encode(text))<=budget
    return {'text':text,'tokens':len(tokenizer.encode(text)),'units':included,'complete_units':complete}


class FixtureOpenIE:
    """Engineering fixture only; never a substitute for empirical OpenAI extraction."""
    def __init__(self,upstream):self.upstream=upstream
    def batch_openie(self,chunks):
        import re
        ner={};triples={}
        for cid,row in chunks.items():
            words=list(dict.fromkeys(re.findall(r'[a-zA-Z]{4,}',row['content'].lower())))
            entities=words[:6] or ['fixture','document']
            facts=[[entities[0],'fixture relation',word] for word in entities[1:]]
            ner[cid]=self.upstream.utils.NerRawOutput(cid,'fixture',entities,{})
            triples[cid]=self.upstream.utils.TripleRawOutput(cid,'fixture',facts,{})
        return ner,triples


class FixtureReranker:
    def __call__(self,query,facts,indices,len_after_rerank=None):
        return indices[:len_after_rerank],facts[:len_after_rerank],{'fixture':True}


def make_retriever(upstream,config,embedding,reranker,builder,graph,hierarchy,chunk_units,unit_elig,public_query,method):
    outer={}
    class Retriever(upstream.retriever.PassageEntityRetriever):
        def _get_fact_scores(self,query):
            return np.atleast_1d(super()._get_fact_scores(query))
        def _graph_search(self,*args,**kwargs):
            def intercepted(**parameters):
                reference=upstream.graph_adapter.run_igraph_qafd(**parameters) if method=='Q' else None
                result=diffuse(upstream,parameters,{c:unit_elig[u] for c,u in chunk_units.items()},hierarchy,
                    public_query['reference_date'],config['temporal_lambda'] if method=='LTH' else 1.0,
                    config['hierarchy_beta'] if method=='LTH' else 1.0,config['anchor_top_k'])
                order,scores,trace=result
                if reference is not None:
                    trace['neutral_matches_upstream']=bool(np.array_equal(reference[0],order) and np.allclose(reference[1],scores,rtol=0,atol=1e-12))
                    if not trace['neutral_matches_upstream']:raise AssertionError('Modo neutro divergiu do upstream')
                outer.update(trace)
                return order,scores
            # Single-process scoped interception; original seed selection is executed unchanged.
            with patch.object(upstream.retriever,'run_igraph_qafd',intercepted):
                ids,scores=super()._graph_search(*args,**kwargs)
            self.last_chunks=[self.passage_node_keys[i] for i in ids]
            self.last_scores=[float(s) for s in scores]
            return ids,scores
    retriever=Retriever(builder.config,embedding,reranker,graph,builder.chunk_embedding_store,
                        builder.entity_embedding_store,builder.fact_embedding_store,builder.openie_results_path)
    retriever.prepare()
    return retriever,outer


def run(args):
    config=json.loads(args.config.read_text())
    dataset=args.dataset_dir
    dataset_manifest=json.loads((dataset/'manifesto-dataset-48h.json').read_text())
    for name,expected in dataset_manifest['files'].items():
        if hashlib.sha256((dataset/name).read_bytes()).hexdigest()!=expected:raise ValueError('Insumo alterado: '+name)
    # Test is never opened by development. Final runs require explicit frozen configuration.
    if args.split=='test':
        if not args.frozen_config:raise ValueError('Teste requer --frozen-config produzido após piloto revisado')
        freeze=json.loads(args.frozen_config.read_text())
        if freeze['config_sha256']!=hashlib.sha256(args.config.read_bytes()).hexdigest() or freeze['dataset_files']!=dataset_manifest['files']:
            raise ValueError('Configuração ou dataset diverge do congelamento')
    if args.env_file:
        from dotenv import dotenv_values
        values=dotenv_values(args.env_file)
        for key in ['OPENAI_API_KEY','OPENAI_BASE_URL']:
            if values.get(key):os.environ[key]=values[key]
    key=os.environ.get('OPENAI_API_KEY')
    if not args.engineering_fixture and not key:
        raise ValueError('OPENAI_API_KEY ausente; carregar .env via --env-file ou Secrets do Colab')
    upstream=load(args.qafd_dir,PROJECT/'gestao/upstream-lock.json')
    units=read_rows(dataset/'corpus.jsonl');corpus={r['unit_id']:r for r in units}
    relations=read_rows(dataset/'relations.jsonl')
    # Evaluation loads references only for the selected partition; retrieval gets query_input().
    gold=read_rows(dataset/f'questions-{args.split}.jsonl')
    import tiktoken
    tokenizer=tiktoken.encoding_for_model(config['llm_model'])
    chunks=make_chunks(units,tokenizer,config,upstream.utils.compute_mdhash_id)
    chunk_units={r['chunk_id']:r['unit_id'] for r in chunks}
    module_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('*.py')}
    index_identity={'corpus':dataset_manifest['files']['corpus.jsonl'],'relations':dataset_manifest['files']['relations.jsonl'],
                    'upstream':upstream.commit,'modules':module_hashes,'config':config,'fixture':args.engineering_fixture,'tokenizer':tokenizer.name}
    cache=args.cache_dir/digest(index_identity)
    cache.mkdir(parents=True,exist_ok=True)
    llm=None if args.engineering_fixture else CachedLLM(config,cache/'llm',key)
    embedding=CachedEmbedding(config,cache/'embeddings',args.engineering_fixture)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    run_dir=args.output_dir/(('engineering-fixture-' if args.engineering_fixture else '')+args.split+'-'+stamp)
    run_dir.mkdir(parents=True,exist_ok=False)
    log_handler=logging.FileHandler(run_dir/'execution.log');logging.getLogger().addHandler(log_handler)
    import importlib.metadata
    versions={k:importlib.metadata.version(k) for k in ['numpy','python-igraph','torch','sentence-transformers','transformers','openai','tiktoken']}
    manifest={'status':'running','run_kind':'engineering_fixture_not_empirical' if args.engineering_fixture else 'empirical_development' if args.split=='dev' else 'empirical_test',
              'split':args.split,'config':config,'dataset_files':dataset_manifest['files'],'upstream_commit':upstream.commit,
              'integration_module_hashes':module_hashes,'environment':{'python':platform.python_version(),'packages':versions,'pythonhashseed':os.environ.get('PYTHONHASHSEED')},
              'cache_identity':digest(index_identity),'tokenizer':tokenizer.name,'started_at':datetime.now(timezone.utc).isoformat(),
              'baseline_scope':'Upstream passage-entity seed selection and IGraphQAFD on a shared graph augmented with curated legal edges; not full paper benchmark reproduction',
              'context_coverage_policy':'conservative: full unit text must fit; truncated unit not counted complete',
              'test_questions_opened':args.split=='test'}
    save_json(run_dir/'manifest.json',manifest)
    save_json(run_dir/'chunks.json',chunks)
    rows=[];t0=time.monotonic()
    try:
        cfg=upstream.config.PassageEntityConfig(dataset='legal-48h',save_dir=str(cache/'index'),llm_model=config['llm_model'],
            embedding_model_key='jina-v3',embedding_batch_size=config['embedding_batch_size'],qafd_alpha=config['qafd_alpha'],
            qafd_epsilon=config['qafd_epsilon'],qafd_max_iterations=config['qafd_max_iterations'],qafd_step_size=config['qafd_step_size'],
            qafd_weight_scheme=config['qafd_weight_scheme'],qafd_random_seed=config['seed'],retrieval_top_k=len(chunks))
        openie=FixtureOpenIE(upstream) if args.engineering_fixture else upstream.openie.OpenIE(llm)
        builder=upstream.kg_builder.KGBuilder(cfg,embedding,openie)
        print('Indexando corpus comum:',len(chunks),'fragmentos; perfil',manifest['run_kind'],flush=True)
        index_start=time.monotonic()
        if builder.graph.vcount()==0:builder.index([r['text'] for r in chunks])
        if llm and llm.failures:raise RuntimeError('Erros de extração registrados; não prosseguir com índice parcial')
        triples=origin_data(upstream,builder)
        graph,hierarchy,audit=augment(builder,relations,chunk_units)
        graph.write_pickle(str(run_dir/'graph-common.pickle'))
        save_json(run_dir/'legal-edge-audit.json',audit)
        manifest['graph']={'nodes':graph.vcount(),'edges':graph.ecount(),'base_edges':builder.graph.ecount(),'curated_materializations':len(audit),'hierarchy_pairs':len(hierarchy)}
        manifest['index_seconds']=time.monotonic()-index_start
        reranker=FixtureReranker() if args.engineering_fixture else upstream.reranker.FactReranker(llm)
        filtered_cache={}
        for q_index,g in enumerate(gold,1):
            q=query_input(g);text=query_text(q)
            elig={uid:eligible(u,q) for uid,u in corpus.items()}
            for method in config['methods']:
                print(f"[{q_index}/{len(gold)}] {q['question_id']} {method}",flush=True)
                start=time.monotonic();trace={};error=None;ranking=[];scores=[];rank_chunks=[]
                context={'text':'','tokens':0,'units':[],'complete_units':[]}
                try:
                    active_builder=builder;active_graph=graph;active_hierarchy=hierarchy
                    if method=='QF':
                        allowed=[r['chunk_id'] for r in chunks if elig[r['unit_id']]]
                        signature=tuple(sorted(allowed))
                        if signature not in filtered_cache:
                            view=filtered_builder(upstream,builder,allowed,triples)
                            fg,fh,_=augment(view,relations,chunk_units)
                            filtered_cache[signature]=(view,fg,fh)
                        active_builder,active_graph,active_hierarchy=filtered_cache[signature]
                    retriever,trace=make_retriever(upstream,config,embedding,reranker,active_builder,active_graph,active_hierarchy,chunk_units,elig,q,method)
                    if method=='V':
                        retriever._encode_queries([text])
                        ids,raw_scores=retriever._dense_passage_retrieval(text)
                        rank_chunks=[retriever.passage_node_keys[i] for i in ids]
                        raw_scores=list(map(float,raw_scores))
                    else:
                        retriever.retrieve([text],num_to_retrieve=len(chunks))
                        rank_chunks=retriever.last_chunks;raw_scores=retriever.last_scores
                    seen=set()
                    for chunk,score in zip(rank_chunks,raw_scores):
                        uid=chunk_units[chunk]
                        if uid not in seen:ranking.append(uid);scores.append(score);seen.add(uid)
                    if method=='QF' and any(not elig[u] for u in ranking):raise AssertionError('QF retornou unidade inelegível')
                    if llm and llm.failures:raise RuntimeError('Erro de API durante recuperação; verificar manifesto')
                    context=make_context(ranking,corpus,tokenizer,config['context_tokens'])
                except Exception as exception:
                    error={'type':type(exception).__name__,'message':str(exception) if not llm or not llm.failures else 'API failure; see sanitized manifest'}
                    ranking=[];scores=[]
                row={'question_id':q['question_id'],'family_id':q['family_id'],'method':method,'reference_date':q['reference_date'],
                     'ranking':ranking,'scores':scores,'ranked_chunk_ids':rank_chunks,'context':context,'diffusion':dict(trace),
                     'elapsed_seconds':time.monotonic()-start,'error':error,
                     'metrics':evaluate(ranking,g,corpus,elig,context['complete_units'])}
                if args.generate_answers and method in ['Q','LTH'] and not error:
                    if not llm:raise ValueError('Fixture não gera respostas')
                    import asyncio
                    prompt='Consulta:\n'+text+'\nEvidências:\n'+context['text']
                    row['answer']=asyncio.run(llm(prompt,system_prompt='Responda em português usando somente as evidências fornecidas. Cite os identificadores dos dispositivos. Respeite a data e o cenário; declare insuficiência se necessário.',max_tokens=512))
                rows.append(row)
                with (run_dir/'rankings.jsonl').open('a') as handle:handle.write(json.dumps(row,ensure_ascii=False,allow_nan=False)+'\n')
                if error:raise RuntimeError(f"Falha em {q['question_id']} / {method}: {error['message']}")
        summary=aggregate(rows);save_json(run_dir/'summary.json',summary)
        manifest.update(status='complete',wall_seconds=time.monotonic()-t0,finished_at=datetime.now(timezone.utc).isoformat(),embedding_backend=embedding.backend_metadata,
            llm_usage=llm.usage if llm else [],llm_failures=llm.failures if llm else [],response_models=sorted(llm.response_models) if llm else [],
            api_tokens_new={k:sum(u.get(k,0) for u in llm.usage if not u['cached']) for k in ['prompt_tokens','completion_tokens']} if llm else {})
        if llm and len(llm.response_models)>1:raise RuntimeError('Mais de um snapshot de LLM nas respostas; revisar antes do teste')
        save_json(run_dir/'manifest.json',manifest)
        report=['# Desenvolvimento — '+manifest['run_kind'],'','Teste final não aberto nesta execução.' if args.split=='dev' else 'Execução de teste com configuração congelada.','',
                '| Método | Recall@5 | Versão@5 | Completo@5 | Contaminação@5 | Não convergência |','|---|---:|---:|---:|---:|---:|']
        for method,s in summary.items():
            m=s['family_macro'];report.append(f"| {method} | {m['recall@5']:.4f} | {m['version@5']:.4f} | {m['complete@5']:.4f} | {m['contamination@5']:.4f} | {s['nonconverged']} |")
        report+=['','Macro-média entre famílias, após média dentro de cada família. Não convergência não foi excluída.','',
                 'Baseline: algoritmo do checkout fixado, grafo comum com relações curadas; não é reprodução integral do artigo.','',
                 'Cobertura do contexto usa critério conservador: dispositivo integralmente incluído. Geração é opcional e separada.']
        if args.engineering_fixture:report+=['','**Fixture de engenharia: vetores e extrações artificiais. Estes números não são evidência empírica da hipótese.**']
        (run_dir/'report.md').write_text('\n'.join(report)+'\n')
        print('Execução concluída:',run_dir,flush=True)
        print('\n'.join(report),flush=True)
        return run_dir
    except BaseException as exception:
        manifest.update(status='failed',error_type=type(exception).__name__,wall_seconds=time.monotonic()-t0,llm_failures=llm.failures if llm else [],llm_usage=llm.usage if llm else [])
        save_json(run_dir/'manifest.json',manifest)
        raise
    finally:
        logging.getLogger().removeHandler(log_handler);log_handler.close()


def main():
    p=argparse.ArgumentParser(description='Run V/Q/QF/LTH on the bounded legal corpus; default development only')
    p.add_argument('--qafd-dir',type=Path,required=True)
    p.add_argument('--dataset-dir',type=Path,default=PROJECT/'dataset')
    p.add_argument('--config',type=Path,default=PROJECT/'gestao/configuracao-piloto.json')
    p.add_argument('--output-dir',type=Path,default=PROJECT/'results')
    p.add_argument('--cache-dir',type=Path,default=PROJECT/'.cache/legal-qafd')
    p.add_argument('--env-file',type=Path)
    p.add_argument('--split',choices=['dev','test'],default='dev')
    p.add_argument('--frozen-config',type=Path)
    p.add_argument('--engineering-fixture',action='store_true')
    p.add_argument('--generate-answers',action='store_true')
    args=p.parse_args();logging.basicConfig(level=logging.WARNING)
    run(args)


if __name__=='__main__':main()
