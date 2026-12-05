#!/usr/bin/env python3
"""Verify twenty snapshots leave an isolated fixture and checkout unchanged."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
checkout,fixture=map(lambda x:Path(x).resolve(),sys.argv[1:3])
if not fixture.is_relative_to(Path('/private/tmp/dsdd-visual-f3')):sys.exit('outside F2 scratch')
def fingerprint():
 result={}
 for root in (fixture/'docs',fixture/'server',fixture/'client',fixture/'state'):
  for p in sorted(root.rglob('*')):
   if p.is_file() and not p.is_symlink():result[str(p.relative_to(fixture))]=hashlib.sha256(p.read_bytes()).hexdigest()
 return result
def git_status():return subprocess.check_output(['git','-C',str(checkout),'status','--porcelain=v1','--untracked-files=all'],text=True)
env=dict(os.environ,PYTHONPATH=str(checkout/'src'),PYTHONDONTWRITEBYTECODE='1',DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f3/tmp');cmd=[sys.executable,'-m','dsdd.cli','--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json','snapshot'];before=fingerprint();git_before=git_status();codes=[]
for _ in range(20):
 p=subprocess.run(cmd,env=env,capture_output=True,text=True);codes.append(p.returncode)
 if p.returncode:print(json.dumps({'error':p.stdout,'stderr':p.stderr,'exit':p.returncode}));sys.exit(1)
after=fingerprint();changed=sorted(k for k in before.keys()|after.keys() if before.get(k)!=after.get(k));counts=lambda x:{name:sum(('/'+name+'/') in '/'+p for p in x) for name in ('locks','operations','drafts')};result={'command':cmd,'exits':codes,'before_count':len(before),'after_count':len(after),'changed':changed,'counts_before':counts(before),'counts_after':counts(after),'checkout_before':git_before,'checkout_after':git_status(),'pycache':list(map(str,checkout.rglob('__pycache__')))};print(json.dumps(result,indent=2));sys.exit(bool(changed or git_before!=result['checkout_after'] or result['pycache']))
