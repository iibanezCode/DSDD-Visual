#!/usr/bin/env python3
"""Synthetic C4: add one blocked operation at each git.run barrier."""
import contextlib, io, json, os, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/'small3'; src=base/'baseline/src'; sys.path.insert(0,str(src))
os.environ.update(DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1')
from dsdd import git
from dsdd.cli import main
original=git.run; op=f/'state/operations/ffffffffffffffff.json'
if op.exists(): raise SystemExit('Refusing to overwrite existing operation')
record={'id':'ffffffffffffffff','command':'synthetic','args':[],'cwd':str(f/'docs'),'product':str(f/'docs'),'updated':'2020-01-01T00:00:00+00:00','state':'blocked','blocker':'synthetic C4','steps':{},'answers':{}}
def status():
    out,err=io.StringIO(),io.StringIO()
    try:
        with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): code=main(['--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json','status'])
        return {'code':code,'value':json.loads(out.getvalue()),'stderr':err.getvalue()}
    except Exception as exc: return {'code':-1,'error':repr(exc)}
count=0
def counting(*args,**kwargs):
    global count
    count+=1
    return original(*args,**kwargs)
try:
    git.run=counting; before=status(); total=count; git.run=original
    op.write_text(json.dumps(record)); after=status(); op.unlink()
    for i in range(max(50,total)):
        target=i%total+1; count=0
        def barrier(*args,**kwargs):
            global count
            count+=1
            if count==target: op.write_text(json.dumps(record))
            return original(*args,**kwargs)
        git.run=barrier; observed=status(); git.run=original
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':'C4-create-synthetic','attempt':i+1,'barrier':target,'total_calls':total,'classification':classification,'observed':observed},ensure_ascii=False),flush=True)
        if op.exists(): op.unlink()
finally:
    git.run=original
    if op.exists(): op.unlink()
