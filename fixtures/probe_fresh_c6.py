#!/usr/bin/env python3
"""C6: status subprocess races a delayed synthetic operation creation."""
import json, os, random, shutil, subprocess, sys
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else '/private/tmp/dsdd-visual-f0').resolve()
if base not in {Path('/private/tmp/dsdd-visual-f0').resolve(),Path('/private/tmp/dsdd-visual-f0-val').resolve()}: raise SystemExit('base must be an F0 scratch directory')
f=base/'fresh-c6'; snapshot=base/'snapshot-c6'; op=f/'state/operations/ffffffffffffffff.json'
env=dict(os.environ,DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1')
cmd=[sys.executable,str(base/'baseline/scripts/workflow.py'),'--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json','status']
record={'id':'ffffffffffffffff','command':'synthetic','args':[],'cwd':str(f/'docs'),'product':str(f/'docs'),'updated':'2020-01-01T00:00:00+00:00','state':'blocked','blocker':'synthetic C6','steps':{},'answers':{}}
if op.exists() or snapshot.exists(): raise SystemExit('Refusing to overwrite existing operation or snapshot')
shutil.copytree(f,snapshot,symlinks=True)
def restore():
    if f.parent!=base or snapshot.parent!=base: raise RuntimeError('unsafe path')
    shutil.rmtree(f); shutil.copytree(snapshot,f,symlinks=True)
def status():
    p=subprocess.run(cmd,env=env,capture_output=True,text=True)
    try: value=json.loads(p.stdout)
    except ValueError: value=None
    return {'code':p.returncode,'value':value,'stderr':p.stderr}
try:
    rng=random.Random(606)
    for i in range(50):
        restore(); before=status()
        delay=rng.uniform(0,0.5)
        code='import pathlib,sys,time; time.sleep(float(sys.argv[1])); pathlib.Path(sys.argv[2]).write_text(sys.argv[3])'
        writer=subprocess.Popen([sys.executable,'-c',code,str(delay),str(op),json.dumps(record)],env=env)
        observed=status(); writer.wait()
        if writer.returncode: raise RuntimeError(f'mutator exit {writer.returncode}')
        after=status()
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':'C6-fresh-process','attempt':i+1,'delay':delay,'classification':classification,'before':before,'after':after,'observed':observed},ensure_ascii=False),flush=True)
        op.unlink()
finally:
    restore(); shutil.rmtree(snapshot)
