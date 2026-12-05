import copy
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np

PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'src'))
from legal_qafd.temporal import eligible,query_input,query_text
from legal_qafd.metrics import evaluate,aggregate
from legal_qafd.backends import CachedEmbedding,StoreView
from legal_qafd.runner import make_context


class TemporalAndMetricTests(unittest.TestCase):
    def setUp(self):
        self.unit={'norm_id':'law','provision_id':'a','valid_from':'2022-01-01','valid_to_exclusive':None,
            'reviewed_window':{'from_inclusive':'2022-01-01','to_exclusive':'2023-06-28'},
            'applicability_conditions':[{'evidence_role':'operational_requirement','military_commands_exempt_from':'2022-07-19'}]}
        self.query={'reference_date':'2022-07-20','scenario':{'institution':'Comando da Marinha'}}

    def test_scope_exception_does_not_hide_its_governing_rule(self):
        self.assertFalse(eligible(self.unit,self.query))
        self.unit['applicability_conditions'][0]['evidence_role']='governing_scope_rule'
        self.assertTrue(eligible(self.unit,self.query))
        with self.assertRaises(ValueError):eligible(self.unit,{**self.query,'reference_date':'2023-06-28'})

    def test_first_wrong_version_and_duplicate_chunks(self):
        corpus={'old':{'norm_id':'law','provision_id':'a'},'new':{'norm_id':'law','provision_id':'a'}}
        gold={'sufficient_support_sets':[['new']],'version_targets':{'law:a':['new']}}
        m=evaluate(['old','old','new'],gold,corpus,{'old':False,'new':True})
        self.assertEqual(m['recall@5'],1)
        self.assertEqual(m['version@5'],0)
        self.assertEqual(m['contamination@5'],0.5)
        self.assertIsNone(evaluate([],gold,corpus,{'old':False,'new':True})['contamination@5'])

    def test_unequal_family_sizes_do_not_change_primary_weights(self):
        rows=[{'method':'Q','family_id':'A','metrics':{'recall@5':1}} for _ in range(6)]
        rows+=[{'method':'Q','family_id':'B','metrics':{'recall@5':0}}]
        self.assertEqual(aggregate(rows)['Q']['family_macro']['recall@5'],0.5)

    def test_gold_never_crosses_query_boundary(self):
        row={'question_id':'id','family_id':'family','question':'pergunta','reference_date':'2022-01-01','scenario':{},
             'reference_answer':'SECRET_GOLD','gold_support_ids':['SECRET_ID'],'version_targets':{'SECRET_ID':['x']}}
        self.assertNotIn('SECRET',query_text(query_input(row)))
        self.assertNotIn('reference_answer',query_input(row))

    def test_context_counts_real_tokens_and_truncation(self):
        import tiktoken
        tok=tiktoken.get_encoding('o200k_base')
        corpus={'a':{'text':'texto curto'},'b':{'text':' palavra'*500}}
        context=make_context(['a','b'],corpus,tok,30)
        self.assertLessEqual(context['tokens'],30)
        self.assertEqual(context['complete_units'],['a'])
        self.assertFalse(context['units'][-1]['complete'])

    def test_embedding_cache_identity_is_independent_of_runtime_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg={'embedding_model':'fixture','embedding_revision':'one','embedding_batch_size':2}
            backend=CachedEmbedding(cfg,Path(tmp),fixture=True)
            one=backend.batch_encode(['documento'])
            backend.backend_metadata['runtime_info']='extra'
            two=backend.batch_encode(['documento'])
            self.assertTrue(np.array_equal(one,two));self.assertEqual(len(list(Path(tmp).glob('*.npy'))),1)


class DiffusionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from legal_qafd.upstream import load
        path=Path(os.environ.get('QAFD_RAG_DIR',str(Path.home()/'QAFD-RAG')))
        if not path.is_dir():raise unittest.SkipTest('Defina QAFD_RAG_DIR para verificar a difusão upstream')
        cls.upstream=load(path,PROJECT/'gestao/upstream-lock.json')

    def parameters(self):
        import igraph as ig
        graph=ig.Graph.Star(4,mode='undirected');graph.vs['name']=['e','a','b','c'];graph.es['weight']=[1.0]*3
        return dict(graph=graph,node_name_to_idx={n:i for i,n in enumerate(graph.vs['name'])},passage_node_idxs=[1,2,3],
            source_weights=np.array([1.,0.,0.,0.]),node_embeddings={n:np.array([1.,0.]) for n in graph.vs['name']},
            query_embedding=np.array([1.,0.]),alpha=1.5,epsilon=0.01,max_iterations=10,
            step_size=0.2,weight_scheme='multiply',random_seed=42)

    def test_neutral_is_exact_upstream(self):
        from legal_qafd.diffusion import run
        params=self.parameters();a=self.upstream.graph_adapter.run_igraph_qafd(**params)
        b=run(self.upstream,params,{'a':False},{},'2022-01-01',1.0,1.0)
        self.assertTrue(np.array_equal(a[0],b[0]));np.testing.assert_allclose(a[1],b[1],rtol=0,atol=1e-12)

    def test_temporal_factor_changes_actual_routing_proportions(self):
        from legal_qafd.diffusion import run
        base=self.upstream.graph_adapter.IGraphQAFD
        original=base._push;captured=[]
        def spy(model,i):
            if i==0:
                weights={model.idx_to_node_name[j]:model._get_edge_weight(i,j) for j in model.graph.neighbors(i)}
                total=sum(weights.values());captured.append({k:v/total for k,v in weights.items()})
            return original(model,i)
        p=self.parameters();p['max_iterations']=1
        with patch.object(base,'_push',spy):run(self.upstream,p,{'a':False},{},'2022-01-01',0.1,1.0)
        self.assertTrue(captured)
        self.assertAlmostEqual(captured[0]['a']/captured[0]['b'],0.1)

    def test_hierarchy_factor_changes_actual_routing(self):
        from legal_qafd.diffusion import run
        base=self.upstream.graph_adapter.IGraphQAFD;original=base._push;captured=[]
        def spy(model,i):
            if i==0:captured.append(model._get_edge_weight(i,1)/model._get_edge_weight(i,2))
            return original(model,i)
        p=self.parameters();p['max_iterations']=1
        with patch.object(base,'_push',spy):
            run(self.upstream,p,{}, {frozenset(['e','a']):[{'valid_from':'2022-01-01','valid_to_exclusive':None}]},'2022-01-01',1.0,1.5)
        self.assertAlmostEqual(captured[0],1.5)


if __name__=='__main__':unittest.main()
