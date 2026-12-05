#!/usr/bin/env python3
"""C6: status subprocess races a delayed synthetic operation creation."""
import json, os, random, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/'s6-c6'; op=f/'state/operations/ffffffffffffffff.json'
env=dict(os.environ,DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1')
cmd=[sys.executable,str(base/'baseline/scripts/workflow.py'),'--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json','status']
record={'id':'ffffffffffffffff','command':'synthetic','args':[],'cwd':str(f/'docs'),'product':str(f/'docs'),'updated':'2020-01-01T00:00:00+00:00','state':'blocked','blocker':'synthetic C6','steps':{},'answers':{}}
if op.exists(): raise SystemExit('Refusing to overwrite existing operation')
def status():
    p=subprocess.run(cmd,env=env,capture_output=True,text=True)
    try: value=json.loads(p.stdout)
    except ValueError: value=None
    return {'code':p.returncode,'value':value,'stderr':p.stderr}
try:
    before=status(); op.write_text(json.dumps(record)); after=status(); op.unlink(); rng=random.Random(606)
    for i in range(50):
        delay=rng.uniform(0,0.5)
        code='import pathlib,sys,time; time.sleep(float(sys.argv[1])); pathlib.Path(sys.argv[2]).write_text(sys.argv[3])'
        writer=subprocess.Popen([sys.executable,'-c',code,str(delay),str(op),json.dumps(record)],env=env)
        observed=status(); writer.wait()
        if writer.returncode: raise RuntimeError(f'mutator exit {writer.returncode}')
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':'C6-synthetic-operation','attempt':i+1,'delay':delay,'classification':classification,'observed':observed},ensure_ascii=False),flush=True)
        op.unlink()
finally:
    if op.exists(): op.unlink()
