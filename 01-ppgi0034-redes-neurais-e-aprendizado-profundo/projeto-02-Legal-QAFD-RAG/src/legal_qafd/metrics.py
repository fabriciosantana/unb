import math
from collections import defaultdict


def distinct(ids):
    return list(dict.fromkeys(ids))


def evaluate(ranking, gold, corpus, eligibility, context_complete=()):
    ranking = distinct(ranking)
    sufficient = gold['sufficient_support_sets']
    if not sufficient or any(not s for s in sufficient):
        raise ValueError('Gabarito sem conjunto suficiente')
    result = {}
    for k in [1,5,10]:
        top = ranking[:k]; retrieved=set(top)
        result[f'recall@{k}'] = max(len(retrieved & set(s))/len(s) for s in sufficient)
        result[f'complete@{k}'] = float(any(set(s)<=retrieved for s in sufficient))
        versions = []
        for target, acceptable in gold['version_targets'].items():
            found=next((u for u in top if corpus[u]['norm_id']+':'+corpus[u]['provision_id']==target),None)
            versions.append(float(found in acceptable))
        result[f'version@{k}'] = sum(versions)/len(versions)
        result[f'contamination@{k}'] = sum(not eligibility[u] for u in top)/len(top) if top else None
    result['context_complete'] = float(any(set(s)<=set(context_complete) for s in sufficient))
    result['empty_ranking'] = not ranking
    return result


def aggregate(rows):
    """First average within family, then across families; never pool paraphrases."""
    by_method=defaultdict(list)
    for row in rows:
        by_method[row['method']].append(row)
    out={}
    for method, records in by_method.items():
        metrics=sorted({k for r in records for k in r['metrics']})
        families={}
        for family in sorted({r['family_id'] for r in records}):
            selected=[r for r in records if r['family_id']==family]
            families[family]={}
            for key in metrics:
                values=[r['metrics'][key] for r in selected if r['metrics'][key] is not None]
                families[family][key]=sum(values)/len(values) if values else None
        macro={}
        for key in metrics:
            values=[f[key] for f in families.values() if f[key] is not None]
            macro[key]=sum(values)/len(values) if values else None
        out[method]={'family_macro':macro,'families':families,
                     'failures':sum(r.get('error') is not None for r in records),
                     'nonconverged':sum(r.get('diffusion',{}).get('converged') is False for r in records)}
    return out
