#!/usr/bin/env python3
"""Run status and verify the E19 structural contract; exits nonzero on any miss."""
import collections, json, os, subprocess, sys
from pathlib import Path
checkout=Path(sys.argv[1]).resolve(); fixture=Path(sys.argv[2]).resolve(); spec=json.loads((fixture/'fixture.json').read_text())
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR=str(fixture/'tmp'),PYTHONDONTWRITEBYTECODE='1')
cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json','status']
p=subprocess.run(cmd,env=env,capture_output=True,text=True)
if p.returncode: print(p.stdout+p.stderr,file=sys.stderr); sys.exit(p.returncode)
d=json.loads(p.stdout); tasks=d['tasks']; states=collections.Counter(t['state'] for t in tasks); sprints={x['proposal']:x['sprints'] for x in d['sprints']}; findings=d['findings']
summary={'states':dict(states),'proposals':len({t['proposal'] for t in tasks}),'tasks':len(tasks),'findings':findings,'sprints':sprints,'operations':d['operations'],'blocked_pending':sum(any('must be implemented' in b.get('message','') or 'must be integrated' in b.get('message','') for b in t.get('blockers',[])) for t in tasks if t['state']=='pending')}
checks={'expected_counts':summary['proposals']==spec['expected']['proposals'] and summary['tasks']==spec['expected']['tasks']}
if 'states' in spec['expected']: checks['expected_states']=dict(states)==spec['expected']['states']
if spec['preset']=='custom':
    params=spec['parameters']; requested=params['explicit_sprints']
    if requested: checks['explicit_sprints']=all(len(group)==requested and all(not x['implicit'] for x in group) for group in sprints.values())
    checks['finding_count']=len(findings)==0 if params.get('close_findings') else len(findings)>=len(params.get('findings',[]))
    drafts=list((fixture/'state'/'drafts').glob('*/draft-*.json')) if (fixture/'state'/'drafts').exists() else []
    checks['draft_proposals']=len(drafts)==params.get('draft_proposals',0)
    ops=d['operations']
    requested_ops=collections.Counter(params.get('operations',[]))
    for kind,n in requested_ops.items():
        checks['operation_'+kind]=sum((o['state']=='waiting-role' if kind=='role' else bool(o.get('pending')) if kind=='question' else o['state']=='interrupted' if kind=='interrupted' else o['state']=='blocked' and not o.get('pending')) for o in ops)>=n
    refs=subprocess.run(['git','-C',str(fixture/'server'),'for-each-ref','--format=%(refname)','refs/fixture/extra/'],capture_output=True,text=True,check=True).stdout.splitlines()
    checks['extra_refs']=len(refs)==params.get('extra_refs',0)
if spec['preset']=='e19':
    checks.update(implementing=states['implementing'] in (3,4),integrated=states['integrated']>=1,implemented=states['implemented']>=1,planned=states['planned']>=1,cancelled=states['cancelled']>=1,blocked_pending=summary['blocked_pending']>=4,phase_finding=any(x.get('blocks') and x.get('phase') and any(t['task']==x.get('task') and t['repo']==x.get('repo') and t['state']=='implementing' for t in tasks) for x in findings),alpha_sprints=len(sprints.get('alpha',[]))>=2 and all(not x['implicit'] and len({t['repo'] for t in x['tasks']})>=2 for x in sprints['alpha']),beta_implicit=any(x['implicit'] for x in sprints.get('beta',[])))
print(json.dumps({'checks':checks,'summary':summary},indent=2,ensure_ascii=False)); sys.exit(0 if all(checks.values()) else 1)
