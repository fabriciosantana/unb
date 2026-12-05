import ast
import copy
import json
import numpy as np
from .backends import StoreView


def origin_data(upstream,builder):
    docs=json.loads(open(builder.openie_results_path).read())['docs']
    normalized={d['idx']:[upstream.utils.text_processing(t) for t in d['extracted_triples']] for d in docs}
    return normalized


def filtered_builder(upstream,builder,allowed,triples):
    """Rebuild the upstream graph from eligible cached extractions, no LLM calls."""
    import igraph as ig
    obj=object.__new__(upstream.kg_builder.KGBuilder)
    obj.config=builder.config;obj.graph=ig.Graph(directed=False)
    obj.node_to_node_stats={};obj.ent_node_to_chunk_ids={}
    obj.chunk_embedding_store=StoreView(builder.chunk_embedding_store,allowed)
    ordered=[triples.get(k,[]) for k in allowed]
    entities,chunk_entities=upstream.utils.extract_entity_nodes(ordered)
    entity_ids=[upstream.utils.compute_mdhash_id(e,'entity-') for e in entities]
    facts=upstream.utils.flatten_facts(ordered)
    fact_ids=[upstream.utils.compute_mdhash_id(str(f),'fact-') for f in facts]
    obj.entity_embedding_store=StoreView(builder.entity_embedding_store,entity_ids)
    obj.fact_embedding_store=StoreView(builder.fact_embedding_store,fact_ids)
    obj.openie_results_path=builder.openie_results_path
    obj._add_fact_edges(allowed,ordered)
    obj._add_passage_edges(allowed,chunk_entities)
    obj._add_synonymy_edges()
    obj._augment_graph()
    return obj


def augment(builder,relations,chunk_units):
    """Shared legal edges are materialized for Q, QF and LTH, never only LTH."""
    graph=builder.graph.copy()
    names=set(graph.vs['name']);by_unit={}
    for chunk,unit in chunk_units.items():
        if chunk in names:by_unit.setdefault(unit,[]).append(chunk)
    hierarchy={};audit=[]
    for relation in relations:
        for a in by_unit.get(relation['source_unit_id'],[]):
            for b in by_unit.get(relation['target_unit_id'],[]):
                if a==b:continue
                if graph.get_eid(a,b,error=False)<0:
                    graph.add_edge(a,b,weight=1.0)
                if relation['hierarchy_factor_eligible']:
                    hierarchy.setdefault(frozenset([a,b]),[]).append(relation)
                audit.append({'relation_id':relation['relation_id'],'source_chunk':a,'target_chunk':b,'hierarchy':relation['hierarchy_factor_eligible']})
    return graph,hierarchy,audit
