#!/usr/bin/env python3
"""Inject malformed committed fixture records, restoring each owned fixture ref."""
import json,os,subprocess,sys
from pathlib import Path
checkout=Path(sys.argv[1]).resolve(); fixture=Path(sys.argv[2]).resolve()
if not fixture.is_relative_to(Path('/private/tmp/dsdd-visual-f1')): sys.exit('fixture outside F1 scratch')
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f1/tmp',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(checkout/'src'))
cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json']
def git(repo,*args): return subprocess.check_output(['git','-C',str(repo),*args],text=True,env=env,stderr=subprocess.STDOUT).strip()
def snap():
    p=subprocess.run(cmd+['snapshot'],capture_output=True,text=True,env=env)
    return {'command':cmd+['snapshot'],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
docs=fixture/'docs'; states=list((fixture/'state'/'tasks').glob('*/alpha/T01/server')); assert len(states)==1
cases=[('proposal',docs,Path('propose/beta/propose.yaml'),'broken: [unterminated\n'),('release',docs,Path('release/fault/release.yaml'),'broken: [unterminated\n'),('task',states[0],Path('docs/plans/alpha/T01/plan.yaml'),'broken: [unterminated\n'),('task-empty-mapping',states[0],Path('docs/plans/alpha/T01/plan.yaml'),'{}\n'),('task-missing-state',states[0],Path('docs/plans/alpha/T01/plan.yaml'),'unrelated: value\n'),('task-unknown-state',states[0],Path('docs/plans/alpha/T01/plan.yaml'),'state: mystery\n')]
results=[]
for name,repo,rel,content in cases:
    before=git(repo,'rev-parse','HEAD'); target=repo/rel; target.parent.mkdir(parents=True,exist_ok=True)
    try:
        target.write_text(content); git(repo,'add',str(rel)); git(repo,'-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-m','fixture malformed '+name)
        results.append({'case':name,'repo':str(repo),'file':str(rel),'snapshot':snap()})
    finally: git(repo,'reset','--hard',before)
operation=fixture/'state/operations/ffffffffffffffff.json'
if operation.exists(): raise RuntimeError('refusing to overwrite an operation')
try:
    operation.write_text('{"id":')
    p=subprocess.run(cmd+['status'],capture_output=True,text=True,env=env)
    results.append({'case':'truncated-operation','status':{'command':cmd+['status'],'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr},'snapshot':snap()})
finally: operation.unlink(missing_ok=True)
print(json.dumps(results,indent=2,ensure_ascii=False))
