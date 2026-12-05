#!/usr/bin/env python3
"""Sweep git.run barriers for synthetic task-ref and finding-ref mutations."""
import contextlib, io, json, os, subprocess, sys
from pathlib import Path
case=sys.argv[1]; assert case in ('c2','c3','c5')
base=Path('/private/tmp/dsdd-visual-f0'); f=base/('s6-'+case); sys.path.insert(0,str(base/'baseline/src'))
os.environ.update(DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@example.test',GIT_COMMITTER_EMAIL='fixture@example.test',GIT_AUTHOR_DATE='2020-01-01T00:00:00+00:00',GIT_COMMITTER_DATE='2020-01-01T00:00:00+00:00')
from dsdd import git
from dsdd.cli import main
repo=f/'server'; ref='refs/heads/dsdd/alpha/T01'; original=git.run
def command(*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
planned=command('rev-parse',ref); integration=command('rev-parse','refs/heads/main'); archive=None
if case=='c5':
    out,err=io.StringIO(),io.StringIO()
    with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): code=main(['--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json','finding','alpha','T01','server','--summary','Synthetic barrier finding','--evidence','fixture','--blocking'])
    if code: raise RuntimeError(out.getvalue()+err.getvalue())
    data=json.loads(out.getvalue()); archive=data['archive']; finding=command('rev-parse',ref)
    command('update-ref',ref,planned,finding); command('update-ref','-d',archive)
if case=='c2': command('update-ref','-d',ref,planned)
def mutate():
    if case=='c2': command('update-ref',ref,planned,'')
    elif case=='c3': command('update-ref',ref,integration,planned)
    else: command('update-ref',ref,finding,planned); command('update-ref',archive,finding,'')
def restore():
    if case=='c2': command('update-ref','-d',ref,planned)
    elif case=='c3': command('update-ref',ref,planned,integration)
    else: command('update-ref',ref,planned,finding); command('update-ref','-d',archive)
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
    mutate(); after=status(); restore()
    for i in range(max(50,total)):
        target=i%total+1; count=0; changed=False
        def barrier(*args,**kwargs):
            global count,changed
            count+=1
            if count==target: mutate(); changed=True
            return original(*args,**kwargs)
        git.run=barrier; observed=status(); git.run=original
        classification='error' if observed['code'] else ('identico-antes' if observed==before else 'identico-despues' if observed==after else 'mixto')
        print(json.dumps({'case':case,'synthetic':True,'attempt':i+1,'barrier':target,'total_calls':total,'classification':classification,'before_equals_after':before==after,'observed':observed},ensure_ascii=False),flush=True)
        if changed: restore()
finally: git.run=original
