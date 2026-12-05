#!/usr/bin/env python3
"""Sweep C4 barriers while cycling create/replace/truncate/delete operation records."""
import contextlib, io, json, os, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/'s6-c4-variants'; sys.path.insert(0,str(base/'baseline/src'))
os.environ.update(DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1')
from dsdd import git
from dsdd.cli import main
original=git.run; op=f/'state/operations/ffffffffffffffff.json'; tmp=op.with_suffix('.tmp')
record={'id':'ffffffffffffffff','command':'synthetic','args':[],'cwd':str(f/'docs'),'product':str(f/'docs'),'updated':'2020-01-01T00:00:00+00:00','state':'blocked','blocker':'before','steps':{},'answers':{}}
if op.exists() or tmp.exists(): raise SystemExit('Refusing to overwrite an existing record')
def initial(case):
    if op.exists(): op.unlink()
    if case!='create': op.write_text(json.dumps(record))
def mutate(case):
    if case=='create': op.write_text(json.dumps(record))
    elif case=='replace': tmp.write_text(json.dumps(dict(record,blocker='after'))); os.replace(tmp,op)
    elif case=='truncate': op.write_text('{"id":')
    else: op.unlink()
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
cases=('create','replace','truncate','delete'); references={}
try:
    for case in cases:
        initial(case); count=0; git.run=counting; before=status(); total=count; git.run=original
        mutate(case); after=status(); references[case]=(before,after,total)
    total=max(x[2] for x in references.values())
    for i in range(max(50,total)):
        case=cases[i%len(cases)]; before,after,case_total=references[case]; target=i%case_total+1; initial(case); count=0
        def barrier(*args,**kwargs):
            global count
            count+=1
            if count==target: mutate(case)
            return original(*args,**kwargs)
        git.run=barrier; observed=status(); git.run=original
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':'C4-'+case,'attempt':i+1,'barrier':target,'total_calls':case_total,'classification':classification,'observed':observed},ensure_ascii=False),flush=True)
finally:
    git.run=original
    if op.exists(): op.unlink()
    if tmp.exists(): tmp.unlink()
