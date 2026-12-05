#!/usr/bin/env python3
"""Compare F2 and F3 snapshot data on an isolated fixture."""
import json,os,subprocess,sys
from pathlib import Path
old,new,fixture=map(lambda x:Path(x).resolve(),sys.argv[1:4]);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f3/tmp');pair=[]
for checkout in (old,new):
 command=[sys.executable,'-m','dsdd.cli','--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json','snapshot'];p=subprocess.run(command,env=dict(env,PYTHONPATH=str(checkout/'src')),capture_output=True,text=True);pair.append({'command':command,'checkout':str(checkout),'exit':p.returncode,'stderr':p.stderr,'data':json.loads(p.stdout)})
def normalized(data):
 data=json.loads(json.dumps(data))
 for name in ('generated_at','duration_ms','harness','consistency'):data.pop(name,None)
 for op in data.get('operations') or []:op.pop('age_s',None)
 return data
equal=all(p['exit']==0 for p in pair) and normalized(pair[0]['data'])==normalized(pair[1]['data']);print(json.dumps({'identical_except_dynamic_fields':equal,'runs':pair},indent=2));sys.exit(not equal)
