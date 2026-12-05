#!/usr/bin/env python3
"""Compare F1 fields to status and committed proposal data in an isolated fixture."""
import json, os, subprocess, sys
from pathlib import Path
import yaml
checkout=Path(sys.argv[1]).resolve(); fixture=Path(sys.argv[2]).resolve()
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f2/tmp',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(checkout/'src'))
base=[sys.executable,str(checkout/'scripts/workflow.py'),'--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json']
def run(command):
    p=subprocess.run(base+[command],env=env,text=True,capture_output=True)
    try: data=json.loads(p.stdout)
    except ValueError: data={'raw':p.stdout,'stderr':p.stderr}
    return {'command':base+[command],'exit':p.returncode,'data':data}
s=run('status'); snap=run('snapshot'); differences=[]
if s['exit']==snap['exit']==0:
    status=s['data']; result=snap['data']; a={(t['proposal'],t['task'],t['repo']):t for t in status['tasks']}; b={(t['proposal'],t['id'],t['repo']):t for t in result['tasks']}
    for key in sorted(a.keys() | b.keys()):
        if key not in a or key not in b: differences.append({'key':key,'field':'membership'}); continue
        for field in ('state','commit'):
            if a[key][field]!=b[key][field]: differences.append({'key':key,'field':field,'status':a[key][field],'snapshot':b[key][field]})
    for group in status['sprints']:
        p=next(x for x in result['proposals'] if x['id']==group['proposal'])
        for sprint in group['sprints']:
            match=next(x for x in p['sprints'] if x['id']==sprint['id'])
            if sprint['ready_to_test']!=match['ready_to_test']: differences.append({'proposal':p['id'],'sprint':sprint['id'],'field':'ready_to_test'})
            for member in sprint['tasks']:
                key=(p['id'],member['task'],member['repo'])
                if b[key]['sprint']!=sprint['id']: differences.append({'key':key,'field':'sprint'})
        raw=subprocess.check_output(['git','-C',str(fixture/'docs'),'show',f"main:propose/{p['id']}/propose.yaml"],env=env)
        proposal=yaml.safe_load(raw)
        for task in proposal['tasks']:
            key=(p['id'],task['id'],task['repo'])
            for field,default in [('priority',0),('depends_on',[])]:
                if b[key][field]!=task.get(field,default): differences.append({'key':key,'field':field})
print(json.dumps({'fixture':str(fixture),'status':s,'snapshot':snap,'differences':differences},indent=2,ensure_ascii=False))
sys.exit(0 if s['exit']==snap['exit']==0 and not differences else 1)
