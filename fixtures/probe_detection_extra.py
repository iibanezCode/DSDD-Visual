#!/usr/bin/env python3
"""Additional isolated discovery cases: multiple registrations and dirty manifest."""
import json, os, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/'small3'; state=base/'s4-multiple-state'; state.mkdir(exist_ok=True)
(state/'products.json').write_text(json.dumps([str(base/'small2/docs'),str(f/'docs')]))
env=dict(os.environ,DSDD_STATE_DIR=str(state),DSDD_HOOK_STATE=str(base/'hooks-s4'),TMPDIR=str(base/'tmp'),PYTHONDONTWRITEBYTECODE='1')
script=base/'baseline/scripts/workflow.py'; results=[]
def run(case,cwd,explicit=False,extra=None):
    cmd=[sys.executable,str(script)]+(['--root',str(f/'docs')] if explicit else [])+['--json','status']
    p=subprocess.run(cmd,cwd=cwd,env=dict(env,**(extra or {})),text=True,capture_output=True)
    results.append({'case':case,'cwd':str(cwd),'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'env_overrides':extra or {}})
run('f',base); run('f-explicit',base,True)
manifest=f/'docs/product.yaml'; original=manifest.read_bytes()
try:
    manifest.write_bytes(original.replace(b'product: fixture',b'product: modified-tree'))
    run('h',f/'docs'); run('h-explicit',f/'docs',True)
finally: manifest.write_bytes(original)
run('DSDD_ROOT',f/'docs',True,{'DSDD_ROOT':str(base/'baseline')})
print(json.dumps(results,indent=2,ensure_ascii=False))
