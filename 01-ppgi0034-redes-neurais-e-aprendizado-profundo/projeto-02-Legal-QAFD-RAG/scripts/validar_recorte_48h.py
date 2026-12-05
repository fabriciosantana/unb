#!/usr/bin/env python3
"""Integrity, temporal boundaries, provenance and evaluation-isolation checks."""
import argparse
import json
from collections import Counter
from pathlib import Path

from coletar_piloto_senado import sha


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def validate(root):
    manifest=json.loads((root/'manifesto-dataset-48h.json').read_text())
    for name,digest in manifest['files'].items():
        assert sha((root/name).read_bytes())==digest, f'Hash divergente: {name}'
    source_rows={}
    for name in ['manifesto-fontes.json','manifesto-piloto-senado.json','manifesto-recorte-48h.json']:
        for r in json.loads((root/name).read_text())['sources']:
            source_rows[r['source_id']]=r
    for sid,digest in manifest['source_hashes'].items():
        r=source_rows[sid]
        assert digest==r['sha256']==sha((root/r['snapshot']).read_bytes()),sid
    units=read_rows(root/'corpus.jsonl');byid={r['unit_id']:r for r in units}
    assert len(byid)==len(units)==29
    for r in units:
        assert r['text_sha256']==sha(r['text'].encode())
        assert r['source_id'] in source_rows
        assert r['source_hash']==source_rows[r['source_id']]['sha256']
        assert r['valid_from'] and (not r['valid_to_exclusive'] or r['valid_from']<r['valid_to_exclusive'])
        assert r['version_id']!='lc-198'
        assert 'ENGLISHESPAÑOL' not in r['text']
    questions=[];family_splits={}
    counts={}
    for split in ['dev','test']:
        rows=read_rows(root/f'questions-{split}.jsonl');counts[split]=len(rows)
        assert len({r['question_id'] for r in rows})==len(rows)
        for q in rows:
            assert q['split']==split
            prior=family_splits.setdefault(q['family_id'],split)
            assert prior==split, 'Família vazou entre partições'
            window=manifest['reviewed_window']
            assert window['from_inclusive']<=q['reference_date']<window['to_exclusive']
            assert q['reference_answer'] and q['sufficient_support_sets']
            for support in q['sufficient_support_sets']:
                assert support and len(support)==len(set(support))
                if q['category']=='multi_hop':assert len(support)>=2
                for uid in support:
                    r=byid[uid]
                    assert r['valid_from']<=q['reference_date']
                    assert not r['valid_to_exclusive'] or q['reference_date']<r['valid_to_exclusive'],(q['question_id'],uid)
            for target,ids in q['version_targets'].items():
                for uid in ids:
                    assert byid[uid]['norm_id']+':'+byid[uid]['provision_id']==target
        questions+=rows
    assert counts=={'dev':8,'test':16} and len(family_splits)==7
    # Critical input boundary: versions immediately before/at the amendment.
    for norm,provision,date,expected in [
        ('br-decreto-10947-2022','art-1','2022-07-18','original'),
        ('br-decreto-10947-2022','art-1','2022-07-19','decreto-11137'),
        ('br-lei-14133-2021','art-191','2023-03-30','original'),
        ('br-lei-14133-2021','art-191','2023-03-31','mp-1167'),
        ('br-lei-14133-2021','art-193-inc-II','2023-03-30','original'),
        ('br-lei-14133-2021','art-193-inc-II','2023-03-31','mp-1167')]:
        eligible=[r for r in units if r['norm_id']==norm and r['provision_id']==provision and r['valid_from']<=date and (not r['valid_to_exclusive'] or date<r['valid_to_exclusive'])]
        assert len(eligible)==1 and eligible[0]['version_id']==expected,(provision,date)
    mp=byid['br-lei-14133-2021__art-191__mp-1167']['text']
    assert '§ 1º' in mp and '§ 2º' in mp and 'Parágrafo único.' not in mp and '(NR)' not in mp
    scoped=byid['br-decreto-10947-2022__art-1__decreto-11137']
    assert 'dispensável' in scoped['text'] and scoped['applicability_conditions'][0]['evidence_role']=='governing_scope_rule'
    relations=read_rows(root/'relations.jsonl')
    for r in relations:
        assert r['source_unit_id'] in byid and r['target_unit_id'] in byid
        assert not r['valid_to_exclusive'] or r['valid_from']<r['valid_to_exclusive']
        for sid in r['evidence_source_ids']:assert sid in source_rows
        assert not (r['relation_type']=='same_norm' and r['hierarchy_factor_eligible'])
    assert len(relations)==manifest['counts']['relations']==28
    assert manifest['experiment_execution_status']=='not_run'
    print('OK: 29 unidades; 28 relações; 8 dev/16 teste; hashes e fontes; famílias isoladas; suportes e fronteiras temporais consistentes.')
    print('Limite: verificação técnica/documental assistida, sem revisão jurídica independente ou execução de recuperação.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dataset-dir',type=Path,default=Path(__file__).resolve().parents[1]/'dataset')
    args=parser.parse_args()
    validate(args.dataset_dir.resolve())
