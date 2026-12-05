#!/usr/bin/env python3
"""Probe a manifest present only in the working tree of an isolated product."""
import json, os, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); src=base/'small3'; out=base/'s4-manifest-only'
if out.exists(): raise SystemExit('Refusing to overwrite fixture')
out.mkdir(); env=dict(os.environ,DSDD_STATE_DIR=str(out/'state'),DSDD_HOOK_STATE=str(out/'hooks'),TMPDIR=str(base/'tmp'),PYTHONDONTWRITEBYTECODE='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_SYSTEM='/dev/null',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@example.test',GIT_COMMITTER_EMAIL='fixture@example.test')
for name in ('docs','server','client'):
    subprocess.run(['git','clone','--no-local',str(src/name),str(out/name)],env=env,check=True,capture_output=True)
docs=out/'docs'
subprocess.run(['git','-C',str(docs),'rm','--cached','product.yaml'],env=env,check=True,capture_output=True)
subprocess.run(['git','-C',str(docs),'commit','-m','Fixture: remove committed manifest'],env=env,check=True,capture_output=True)
results=[]
for explicit in (False,True):
    cmd=[sys.executable,str(base/'baseline/scripts/workflow.py')]+(['--root',str(docs)] if explicit else [])+['--json','status']
    p=subprocess.run(cmd,cwd=docs,env=env,text=True,capture_output=True)
    results.append({'case':'h-uncommitted'+('-explicit' if explicit else ''),'cwd':str(docs),'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'manifest_in_worktree':(docs/'product.yaml').exists()})
print(json.dumps(results,indent=2,ensure_ascii=False))
