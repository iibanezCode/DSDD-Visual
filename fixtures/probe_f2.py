#!/usr/bin/env python3
"""Inject and restore malformed records in an owned F2 scratch fixture."""
import json,os,subprocess,sys
from pathlib import Path
import yaml
checkout,fixture=map(lambda x:Path(x).resolve(),sys.argv[1:3])
if not fixture.is_relative_to(Path('/private/tmp/dsdd-visual-f2')):sys.exit('outside F2 scratch')
env=dict(os.environ,PYTHONPATH=str(checkout/'src'),PYTHONDONTWRITEBYTECODE='1',DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f2/tmp');py=sys.executable; docs=fixture/'docs';results=[]
def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],env=env,stderr=subprocess.STDOUT,text=True).strip()
def capture(name):
 pair={}
 for cmd in ('status','snapshot'):
  command=[py,'-m','dsdd.cli','--root',str(docs),'--state-dir',str(fixture/'state'),'--json',cmd];p=subprocess.run(command,env=env,capture_output=True,text=True);pair[cmd]={'command':command,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
 results.append({'case':name,**pair})
task=next((fixture/'state/tasks').glob('*/alpha/T01/server'));plan=Path('docs/plans/alpha/T01/plan.yaml');head=git(task,'rev-parse','HEAD')
try:
 (task/plan).write_text('broken: [unterminated\n');git(task,'add',str(plan));git(task,'-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-m','fixture malformed plan');capture('plan-malformed')
finally:git(task,'reset','--hard',head)
operation=fixture/'state/operations/ffffffffffffffff.json'
if operation.exists():raise RuntimeError('operation already exists')
try:operation.write_text('{');capture('operation-truncated')
finally:operation.unlink(missing_ok=True)
draftfolder=next((fixture/'state/drafts').iterdir());draft=draftfolder/'fixture-bad.json'
if draft.exists():raise RuntimeError('draft already exists')
try:draft.write_text('{');capture('draft-truncated')
finally:draft.unlink(missing_ok=True)
task=next((fixture/'state/tasks').glob('*/alpha/T03/server'));finding=Path('docs/plans/alpha/T03/findings.yaml');head=git(task,'rev-parse','HEAD');ref='refs/dsdd/findings/alpha/T03/server/f2-synthetic';repo=fixture/'server'
if subprocess.run(['git','-C',str(repo),'show-ref','--verify','--quiet',ref],env=env).returncode==0:raise RuntimeError('ref already exists')
try:
 data=yaml.safe_load((task/finding).read_bytes());data['findings'][0]['summary']='Different synthetic finding';(task/finding).write_text(yaml.safe_dump(data,sort_keys=False));git(task,'add',str(finding));git(task,'-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-m','fixture conflicting finding');new=git(task,'rev-parse','HEAD');git(repo,'update-ref',ref,new);git(task,'reset','--hard',head);capture('ambiguous-finding')
finally:
 git(task,'reset','--hard',head);git(repo,'update-ref','-d',ref)
print(json.dumps(results,indent=2,ensure_ascii=False))
