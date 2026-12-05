#!/usr/bin/env python3
"""Synthetic C1: advance integration ref with a different branch checked out."""
import contextlib, io, json, os, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/'s6-c1'; sys.path.insert(0,str(base/'baseline/src'))
os.environ.update(DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@example.test',GIT_COMMITTER_EMAIL='fixture@example.test',GIT_AUTHOR_DATE='2020-01-01T00:00:00+00:00',GIT_COMMITTER_DATE='2020-01-01T00:00:00+00:00')
from dsdd import git
from dsdd.cli import main
repo=f/'server'
def command(*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
old=command('rev-parse','refs/heads/main'); tree=command('rev-parse',old+'^{tree}'); new=command('commit-tree',tree,'-p',old,'-m','synthetic integration advance')
command('switch','-c','barrier-checkout'); original=git.run
def setref(value,expected): command('update-ref','refs/heads/main',value,expected)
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
    setref(new,old); after=status(); setref(old,new)
    for i in range(max(50,total)):
        target=i%total+1; count=0; changed=False
        def barrier(*args,**kwargs):
            global count,changed
            count+=1
            if count==target: setref(new,old); changed=True
            return original(*args,**kwargs)
        git.run=barrier; observed=status(); git.run=original
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':'C1-synthetic-ref','attempt':i+1,'barrier':target,'total_calls':total,'classification':classification,'before_equals_after':before==after,'old':old,'new':new,'observed':observed},ensure_ascii=False),flush=True)
        if changed: setref(old,new)
finally: git.run=original
