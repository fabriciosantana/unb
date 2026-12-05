#!/usr/bin/env python3
from pathlib import Path
import argparse
import hashlib
import json
import sys
PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'src'))
# This entrypoint also binds the public test command to the audited integration.
guard=argparse.ArgumentParser(add_help=False)
guard.add_argument('--frozen-config',type=Path)
known,_=guard.parse_known_args()
if known.frozen_config:
    freeze=known.frozen_config
    expected=json.loads(freeze.read_text())
    for name,digest in expected['integration_module_hashes'].items():
        if hashlib.sha256((PROJECT/'src/legal_qafd'/name).read_bytes()).hexdigest()!=digest:
            raise SystemExit('Código diverge do piloto congelado: '+name)
from legal_qafd.runner import main
if __name__=='__main__':main()
