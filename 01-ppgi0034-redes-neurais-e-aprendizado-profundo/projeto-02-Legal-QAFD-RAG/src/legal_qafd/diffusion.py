import math
import numpy as np
from .temporal import in_interval


def run(upstream, parameters, node_eligible, hierarchy_edges, reference_date,
        temporal_lambda=1.0, hierarchy_beta=1.0, anchor_top_k=3):
    """Override only query-aware routing weights; structural accumulation stays upstream."""
    parameters=dict(parameters)
    passage_idxs=parameters.pop('passage_node_idxs')
    post=parameters.pop('qa_post_lambda',0.0)
    batch=parameters.pop('batch_push',False)
    if post:
        raise ValueError('Post-reranking must be disabled in the controlled comparison')
    if not 0 <= temporal_lambda <= 1 or not math.isfinite(hierarchy_beta) or hierarchy_beta<1:
        raise ValueError('Fatores inválidos')
    base=upstream.graph_adapter.IGraphQAFD
    names={v:k for k,v in parameters['node_name_to_idx'].items()}
    anchors=set(sorted(passage_idxs,key=lambda i:(-parameters['source_weights'][i],names[i]))[:anchor_top_k])

    class LegalDiffusion(base):
        def __init__(self, **kwargs):
            self.legal_cache={};self.attempts=0;self.successful=0
            super().__init__(**kwargs)

        def _get_edge_weight(self, i, j):
            if (i,j) not in self.legal_cache:
                factor=1.0 if node_eligible.get(names[j],True) else temporal_lambda
                relations=hierarchy_edges.get(frozenset([names[i],names[j]]),[])
                if (i in anchors or j in anchors) and any(in_interval(reference_date,r['valid_from'],r['valid_to_exclusive']) for r in relations):
                    factor*=hierarchy_beta
                self.legal_cache[i,j]=super()._get_edge_weight(i,j)*factor
            return self.legal_cache[i,j]

        def _push(self, i):
            self.attempts+=1
            pushed=super()._push(i)
            self.successful+=int(pushed)
            return pushed

    model=LegalDiffusion(**parameters)
    values=model.run(batch_push=batch)
    scores=np.array([values[i] for i in passage_idxs])
    total=scores.sum()
    scores=scores/total if total>0 else np.ones(len(scores))/max(1,len(scores))
    order=np.argsort(scores)[::-1]
    trace={'converged':bool(not np.any(model.mass>model.sink_capacity+model.epsilon)),
           'push_attempts':model.attempts,'successful_pushes':model.successful,
           'remaining_excess':float(np.maximum(0,model.mass-model.sink_capacity).sum()),
           'anchors':[names[i] for i in sorted(anchors)],
           'temporal_lambda':temporal_lambda,'hierarchy_beta':hierarchy_beta,
           'modulated_edges':sum(not np.isclose(w,base._get_edge_weight(model,i,j)) for (i,j),w in model.legal_cache.items())}
    return order,scores[order],trace
