#!/usr/bin/env python3
"""Compare F2 snapshot with status over an isolated generated product."""
import json,os,subprocess,sys
from pathlib import Path
checkout,fixture=map(lambda x:Path(x).resolve(),sys.argv[1:3]);env=dict(os.environ,PYTHONPATH=str(checkout/'src'),PYTHONDONTWRITEBYTECODE='1',DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f2/tmp');results={};differences=[]
for command in ('status','snapshot'):
 cmd=[sys.executable,'-m','dsdd.cli','--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json',command];p=subprocess.run(cmd,env=env,capture_output=True,text=True);results[command]={'command':cmd,'exit':p.returncode,'stderr':p.stderr,'data':json.loads(p.stdout)}
if all(results[c]['exit']==0 for c in results):
 a,b=(results[c]['data'] for c in ('status','snapshot'));st={(t['proposal'],t['task'],t['repo']):t for t in a['tasks']};sn={(t['proposal'],t['id'],t['repo']):t for t in b['tasks']}
 if st.keys()!=sn.keys():differences.append({'field':'task-keys','status':list(st.keys()),'snapshot':list(sn.keys())})
 for key in st.keys()&sn.keys():
  x,y=st[key],sn[key]
  for field in ('state','commit'):
   if x[field]!=y[field]:differences.append({'key':key,'field':field,'status':x[field],'snapshot':y[field]})
  blockers=sorted(v['message'] for v in x['blockers']);actual=sorted(v['message'] for v in (y['blockers'] or []))
  if y['blockers'] is None or blockers!=actual:differences.append({'key':key,'field':'blockers','status':blockers,'snapshot':y['blockers']})
  if x.get('action')!=y.get('action'):differences.append({'key':key,'field':'action','status':x.get('action'),'snapshot':y.get('action')})
 af={v['id']:(v['summary'],v.get('blocks',False),v.get('phase'),v.get('affected',[])) for v in a['findings']};bf={v['id']:(v['summary'],v['blocking'],v['phase'],[[w['task'],w['repo']] for w in v['affected']]) for v in b['findings']}
 if af!=bf:differences.append({'field':'findings','status':af,'snapshot':bf})
 ao={v['id']:(v['command'],v['state'],v.get('pending')) for v in a['operations']};bo={v['id']:(v['subcommand'],v['state'],v.get('pending')) for v in b['operations']}
 if ao!=bo:differences.append({'field':'operations','status':ao,'snapshot':bo})
else:differences.append({'field':'exit'})
print(json.dumps({'fixture':str(fixture),'results':results,'differences':differences},indent=2,ensure_ascii=False));sys.exit(bool(differences))
