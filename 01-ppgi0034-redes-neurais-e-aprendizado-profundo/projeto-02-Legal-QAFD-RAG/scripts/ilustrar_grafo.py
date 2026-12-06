#!/usr/bin/env python3
"""Illustrate the stored experimental graph without model calls or rerunning retrieval."""
import argparse
import hashlib
import json
import random
import textwrap
from pathlib import Path

import igraph as ig
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.collections import LineCollection
from matplotlib.patches import FancyBboxPatch

PROJECT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, default=PROJECT/'results/test-20261205T190656451578Z')
    parser.add_argument('--output-dir', type=Path, default=PROJECT/'texto-LaTex/figuras')
    args = parser.parse_args()
    graph_path = args.run_dir/'graph-common.pickle'
    graph = ig.Graph.Read_Pickle(str(graph_path))
    chunks = json.loads((args.run_dir/'chunks.json').read_text())
    audit = json.loads((args.run_dir/'legal-edge-audit.json').read_text())
    names = {v['name']: v.index for v in graph.vs}
    passage_units = [
        'br-lei-14133-2021__art-20__original',
        'br-decreto-10818-2021__art-1__original',
    ]
    focal = []
    for unit in passage_units:
        found = [c['chunk_id'] for c in chunks if c['unit_id'] == unit]
        if len(found) != 1:
            raise ValueError('Illustration expects a single passage for each selected unit')
        focal.append(names[found[0]])
    entity_labels = [
        'bens de consumo', 'regulamento', 'de qualidade comum',
        'limites para o enquadramento', 'decreto',
        'enquadramento dos bens de consumo', 'art  20',
    ]
    by_content = {v['content']: v.index for v in graph.vs if v['name'].startswith('entity-')}
    entities = [by_content[label] for label in entity_labels]
    selected = focal + entities
    selected_set = set(selected)
    selected_edges = [e for e in graph.es if e.source in selected_set and e.target in selected_set]
    legal_pairs = {frozenset([names[r['source_chunk']], names[r['target_chunk']]]): r for r in audit}
    legal_pair = frozenset(focal)
    assert legal_pair in legal_pairs and legal_pairs[legal_pair]['hierarchy']
    assert not graph.is_directed()

    colors = {'entity': '#3174a8', 'passage': '#e19a32', 'legal': '#8d4596', 'edge': '#9ba7b1'}
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'pdf.fonttype': 42})
    fig = plt.figure(figsize=(13.4, 6.4), facecolor='white')
    grid = fig.add_gridspec(1, 2, width_ratios=[1, 2.35], left=.025, right=.985, top=.75, bottom=.20, wspace=.12)
    ax_all = fig.add_subplot(grid[0, 0]); ax_detail = fig.add_subplot(grid[0, 1])
    fig.suptitle('Grafo do experimento Legal-QAFD-RAG', x=.03, ha='left', y=.965, fontsize=18, fontweight='bold', color='#203345')
    fig.text(.03, .899, 'Estrutura armazenada após a inclusão das relações normativas anotadas', fontsize=11, color='#546474')
    ig.set_random_number_generator(random.Random(42))
    rng = random.Random(42)
    positions = graph.layout_fruchterman_reingold(niter=800, seed=[[rng.uniform(-1, 1), rng.uniform(-1, 1)] for _ in graph.vs]).coords
    ax_all.add_collection(LineCollection([[positions[e.source], positions[e.target]] for e in graph.es], colors=colors['edge'], linewidths=.35, alpha=.28))
    for kind, prefix, size, marker in [('entity', 'entity-', 13, 'o'), ('passage', 'chunk-', 33, 's')]:
        group = [v.index for v in graph.vs if v['name'].startswith(prefix)]
        ax_all.scatter([positions[i][0] for i in group], [positions[i][1] for i in group], s=size, c=colors[kind], marker=marker, edgecolors='white', linewidths=.3, zorder=3)
    ax_all.scatter([positions[i][0] for i in focal], [positions[i][1] for i in focal], s=95, facecolors='none', edgecolors=colors['legal'], linewidths=1.6, zorder=4)
    ax_all.autoscale(); ax_all.margins(.08); ax_all.set_aspect('equal'); ax_all.axis('off')
    fig.text(.03, .79, f'A  Visão geral\n{graph.vcount()} nós · {graph.ecount()} arestas', fontsize=11, color='#203345')

    pos = {focal[0]: (-1.55, 0), focal[1]: (1.55, 0)}
    coordinates = [(0, 1.65), (-3.25, 1.35), (-3.35, 0), (-3.25, -1.35), (3.25, 1.35), (3.35, 0), (3.25, -1.35)]
    pos.update(zip(entities, coordinates))
    # Every edge shown is present in the stored graph, including entity-entity edges.
    for edge in selected_edges:
        is_legal = frozenset([edge.source, edge.target]) in legal_pairs
        ax_detail.plot([pos[edge.source][0], pos[edge.target][0]], [pos[edge.source][1], pos[edge.target][1]], color=colors['legal'] if is_legal else colors['edge'], linewidth=2.1 if is_legal else 1.2, linestyle='--' if is_legal else '-', alpha=.95 if is_legal else .65, zorder=1)
    passage_labels = ['Lei nº 14.133/2021\nArt. 20 · fragmento 0', 'Decreto nº 10.818/2021\nArt. 1º · fragmento 0']
    for i, label in zip(focal, passage_labels):
        x, y = pos[i]
        ax_detail.add_patch(FancyBboxPatch((x-.8, y-.32), 1.6, .64, boxstyle='round,pad=.035,rounding_size=.04', facecolor='#fff2dc', edgecolor=colors['passage'], linewidth=1.6, zorder=3))
        ax_detail.text(x, y, label, ha='center', va='center', fontsize=9, color='#513a1b', zorder=4)
    for i in entities:
        x, y = pos[i]
        label = graph.vs[i]['content']
        if label == 'art  20': label = 'art. 20'
        ax_detail.scatter([x], [y], s=120, color=colors['entity'], edgecolors='white', linewidth=.7, zorder=4)
        ax_detail.annotate(textwrap.fill(label, 22), (x, y), xytext=(0, 12 if y >= 0 else -15), textcoords='offset points', ha='center', va='bottom' if y >= 0 else 'top', fontsize=8.7, color='#203345', bbox=dict(facecolor='white', edgecolor='none', alpha=.94, pad=1.5), zorder=5)
    ax_detail.text(0, -.52, 'Relação anotada:\nregulamentação', ha='center', va='top', color=colors['legal'], fontsize=9, bbox=dict(facecolor='white', edgecolor='none', pad=2), zorder=5)
    ax_detail.set_xlim(-4.3, 4.3); ax_detail.set_ylim(-2.2, 2.65); ax_detail.axis('off')
    fig.text(.35, .79, f'B  Recorte ilustrativo real\n{len(selected)} nós · {len(selected_edges)} arestas exibidas', fontsize=11, color='#203345')
    legend = [Line2D([], [], marker='s', linestyle='none', color=colors['passage'], markersize=8, label='Passagem (fragmento de dispositivo-versão)'), Line2D([], [], marker='o', linestyle='none', color=colors['entity'], markersize=7, label='Entidade extraída'), Line2D([], [], color=colors['edge'], linewidth=1.5, label='Conexão do grafo-base'), Line2D([], [], color=colors['legal'], linestyle='--', linewidth=2, label='Relação normativa anotada')]
    fig.legend(handles=legend, loc='lower center', bbox_to_anchor=(.5, .075), ncol=2, frameon=False, fontsize=9)
    fig.text(.03, .025, 'Disposição espacial apenas ilustrativa. Arestas sem direção; pesos e fluxo de difusão não representados. O recorte não é um ranking de consulta.', color='#546474', fontsize=8.5)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    base = args.output_dir/'grafo-experimento'
    for suffix in ['pdf', 'png']:
        fig.savefig(base.with_suffix('.'+suffix), dpi=220, facecolor='white')
    plt.close(fig)
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    provenance = {
        'purpose': 'Illustration of stored topology, not retrieval results or diffusion flows',
        'source_run': args.run_dir.name,
        'input_sha256': {name: sha(args.run_dir/name) for name in ['graph-common.pickle', 'chunks.json', 'legal-edge-audit.json']},
        'graph': {'nodes': graph.vcount(), 'edges': graph.ecount(), 'directed': graph.is_directed()},
        'detail': {'nodes': len(selected), 'edges': len(selected_edges), 'unit_ids': passage_units, 'selected_node_names': [graph.vs[i]['name'] for i in selected], 'relation_id': legal_pairs[legal_pair]['relation_id']},
        'layout_seed': 42,
        'label_formatting': {'art  20': 'art. 20'},
        'script_sha256': sha(Path(__file__)),
    }
    base.with_suffix('.json').write_text(json.dumps(provenance, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'outputs': [str(base.with_suffix('.'+s)) for s in ['pdf', 'png', 'json']], 'detail_nodes': len(selected), 'detail_edges': len(selected_edges)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
