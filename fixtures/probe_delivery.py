#!/usr/bin/env python3
"""Capture delivery confirmation stops in the disposable delivery fixture."""
import json, os, subprocess, sys
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); f=base/(sys.argv[1] if len(sys.argv)>1 else 'delivery'); env=dict(os.environ,DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1'); rows=[]
def run(label,*args):
    cmd=[sys.executable,str(base/'baseline/scripts/workflow.py'),'--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json',*args]
    p=subprocess.run(cmd,cwd=f/'docs',env=env,capture_output=True,text=True); row={'label':label,'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}; rows.append(row)
    try: data=json.loads(p.stdout)
    except ValueError: return {}
    op=data.get('operation')
    if op:
        path=f/'state/operations'/f'{op}.json'
        if path.exists(): row['operation_record']=json.loads(path.read_text())
    return data
preview=run('preview','deliver','release','--propose','alpha','--preview')
run('selection-block','deliver','release','--propose','alpha')
run('status-selection','status')
if preview.get('confirmation_token'):
    run('closure-block','deliver','release','--propose','alpha','--confirm',preview['confirmation_token'])
    run('status-closure','status')
print(json.dumps(rows,indent=2,ensure_ascii=False))
