#!/usr/bin/env python3
"""Compare existing commands between two DSDD checkouts on one fixture."""
import json,os,subprocess,sys
from pathlib import Path
old,new,fixture=map(lambda x:Path(x).resolve(),sys.argv[1:4])
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE='/private/tmp/dsdd-visual-f1/hooks-compare',TMPDIR='/private/tmp/dsdd-visual-f1/tmp',PYTHONDONTWRITEBYTECODE='1')
results={}
for command in ('status','validate'):
    pair=[]
    for checkout in (old,new):
        cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json',command]
        p=subprocess.run(cmd,capture_output=True,text=True,env=dict(env,PYTHONPATH=str(checkout/'src'))); pair.append({'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
    results[command]={'old':pair[0],'new':pair[1],'identical':all(pair[0][key]==pair[1][key] for key in ('exit','stdout','stderr'))}
print(json.dumps(results,indent=2));sys.exit(not all(x['identical'] for x in results.values()))
