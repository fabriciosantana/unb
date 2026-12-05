import hashlib
import importlib
import json
import subprocess
import sys
import types
from pathlib import Path
from types import SimpleNamespace


def load(root, lock_path):
    root = Path(root).resolve()
    lock = json.loads(Path(lock_path).read_text())
    commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    if commit != lock['commit']:
        raise ValueError(f'Commit QAFD incompatível: {commit}; esperado {lock["commit"]}')
    for name, digest in lock['files'].items():
        if hashlib.sha256((root/name).read_bytes()).hexdigest() != digest:
            raise ValueError('Módulo upstream alterado: '+name)
    alias = '_legal_qafd_upstream'
    if alias not in sys.modules:
        package = types.ModuleType(alias)
        package.__path__ = [str(root/'src/passage_entity')]
        package.__package__ = alias
        sys.modules[alias] = package
    elif sys.modules[alias].__path__ != [str(root/'src/passage_entity')]:
        raise RuntimeError('Outro checkout já carregado neste processo')
    modules = {n: importlib.import_module(alias+'.'+n) for n in
               ['config','utils','embedding_store','openie','reranker','kg_builder','retriever','graph_adapter','prompts']}
    return SimpleNamespace(**modules, commit=commit, root=root)
