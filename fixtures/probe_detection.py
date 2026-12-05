#!/usr/bin/env python3
"""Probe product detection in an isolated small fixture."""
import json, os, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); fixture=base/'small3'; checkout=base/'baseline'; results=[]
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(base/'hooks-s4'),TMPDIR=str(base/'tmp'),PYTHONDONTWRITEBYTECODE='1')
def run(case,cwd,state,root=False):
    e=dict(env,DSDD_STATE_DIR=str(state)); cmd=[sys.executable,str(checkout/'scripts/workflow.py')]
    if root: cmd+=['--root',str(fixture/'docs')]
    cmd+=['--json','status']; p=subprocess.run(cmd,cwd=cwd,env=e,text=True,capture_output=True)
    results.append({'case':case,'cwd':str(cwd),'state':str(state),'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
fresh=base/'s4-empty-state'; fresh.mkdir(exist_ok=True)
empty=base/'s4-empty'; empty.mkdir(exist_ok=True)
for case,cwd,state in [('a',fixture/'docs',fixture/'state'),('b',fixture/'server',fixture/'state'),('c',fixture,fixture/'state'),('d',fixture,fresh),('e',fixture/'docs',fresh),('g',empty,fresh)]:
    run(case,cwd,state); run(case+'-explicit',cwd,state,True)
for dirname in ('.claude/skills','.agents/skills'):
    d=fixture/'docs'/dirname; d.mkdir(parents=True,exist_ok=True); link=d/'dsdd-status'; link.symlink_to(checkout/'skills/dsdd-status',target_is_directory=True)
    results.append({'case':'symlink','path':str(link),'resolved':str(link.resolve()),'two_parents':str(link.resolve().parents[1])})
print(json.dumps(results,indent=2,ensure_ascii=False))
