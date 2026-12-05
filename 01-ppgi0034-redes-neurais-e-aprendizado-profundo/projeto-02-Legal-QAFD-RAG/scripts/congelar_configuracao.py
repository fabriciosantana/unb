#!/usr/bin/env python3
"""Bind a completed empirical development run to the next test invocation."""
import argparse
import hashlib
import json
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]


def freeze(run_dir,output):
    manifest=json.loads((run_dir/'manifest.json').read_text())
    if manifest['status']!='complete' or manifest['run_kind']!='empirical_development':
        raise ValueError('Requer desenvolvimento empírico completo; fixtures não são aceitas')
    rows=[json.loads(l) for l in (run_dir/'rankings.jsonl').read_text().splitlines()]
    if len(rows)!=32 or any(r['error'] for r in rows):raise ValueError('Piloto incompleto/com falhas')
    q=[r for r in rows if r['method']=='Q']
    if len(q)!=8 or not all(r['diffusion'].get('neutral_matches_upstream') for r in q):
        raise ValueError('Equivalência neutra não demonstrada')
    for name,digest in manifest['integration_module_hashes'].items():
        if hashlib.sha256((PROJECT/'src/legal_qafd'/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Código mudou após piloto: '+name)
    config_path=PROJECT/'gestao/configuracao-piloto.json'
    if json.loads(config_path.read_text())!=manifest['config']:raise ValueError('Configuração mudou após piloto')
    dataset=json.loads((PROJECT/'dataset/manifesto-dataset-48h.json').read_text())
    if dataset['files']!=manifest['dataset_files']:raise ValueError('Dataset mudou após piloto')
    payload={'status':'frozen_for_test_with_documented_iteration_limit','config_sha256':hashlib.sha256(config_path.read_bytes()).hexdigest(),
             'dataset_files':manifest['dataset_files'],'integration_module_hashes':manifest['integration_module_hashes'],
             'expected_response_models':manifest['response_models'],'upstream_commit':manifest['upstream_commit'],
             'development_evidence':str(run_dir.relative_to(PROJECT)),'neutral_checks_passed':8,
             'nonconverged_by_method':{m:sum(r['diffusion'].get('converged') is False for r in rows if r['method']==m) for m in ['Q','QF','LTH']},
             'interpretation':'Compare rankings under the same 5000-iteration budget; do not claim a converged optimum or test results.'}
    output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    print('Configuração vinculada ao piloto:',output)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,required=True)
    p.add_argument('--output',type=Path,default=PROJECT/'gestao/configuracao-congelada.json')
    a=p.parse_args();freeze(a.run_dir.resolve(),a.output)
