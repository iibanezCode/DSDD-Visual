#!/usr/bin/env python3
"""Build a disposable DSDD fixture without importing the DSDD test suite."""
import argparse, contextlib, io, json, os, re, sys, time
from pathlib import Path

p=argparse.ArgumentParser(); p.add_argument('--dsdd',required=True); p.add_argument('--out',required=True); p.add_argument('--preset',choices=['small','e19','delivery','barrier','custom'],required=True); p.add_argument('--exercise-client',action='store_true',help='Implement and verify T02 in client (small preset)'); p.add_argument('--proposals',type=int,default=1); p.add_argument('--tasks-per-proposal',type=int,default=4); p.add_argument('--dependency-stride',type=int,default=0); p.add_argument('--depends',action='append',default=[],metavar='PROPOSAL:TASK:DEPENDENCY'); p.add_argument('--explicit-sprints',type=int,default=0); p.add_argument('--planned-per-proposal',type=int,default=0); p.add_argument('--task-state',action='append',default=[],metavar='PROPOSAL:TASK:STATE'); p.add_argument('--finding',action='append',default=[],metavar='PROPOSAL:TASK[:PHASE]'); p.add_argument('--close-findings',action='store_true'); p.add_argument('--extra-refs',type=int,default=0); p.add_argument('--operation',action='append',choices=['role','question','blocked','interrupted'],default=[]); p.add_argument('--draft-proposals',type=int,default=0)
p.add_argument('--scratch-root',default='/private/tmp/dsdd-visual-f6',help='Disposable root inside the F6 scratch directory')
a=p.parse_args(); allowed=Path('/private/tmp/dsdd-visual-f6').resolve(); scratch=Path(a.scratch_root).resolve()
if scratch!=allowed and allowed not in scratch.parents: p.error('scratch root must be inside the F6 scratch directory')
roots=[scratch]; out=Path(a.out).resolve(); checkout=Path(a.dsdd).resolve()
if not any(root in out.parents for root in roots) or out.exists(): p.error('output must be a new directory below an F0 scratch directory')
if not (checkout/'src/dsdd/cli.py').is_file(): p.error('invalid DSDD checkout')
if a.exercise_client and a.preset!='small': p.error('--exercise-client requires small preset')
if a.preset=='custom' and (not 1<=a.proposals<=6 or not 1<=a.tasks_per_proposal<=99 or a.dependency_stride<0 or a.dependency_stride%2 or not 0<=a.explicit_sprints<=a.tasks_per_proposal or not 0<=a.planned_per_proposal<=(a.tasks_per_proposal+1)//2): p.error('invalid custom dimensions; dependency stride must be even')
transitions={}
if a.task_state or a.finding or a.close_findings or a.extra_refs or a.operation or a.draft_proposals or a.depends:
    if a.preset!='custom' or not 0<=a.extra_refs<=1000 or not 0<=a.draft_proposals<=20: p.error('advanced parameters require custom preset')
    for raw in a.task_state:
        parts=raw.split(':')
        if len(parts)!=3 or parts[0] not in ['alpha','beta','gamma','delta','epsilon','zeta'][:a.proposals] or not re.fullmatch(r'T\d\d',parts[1]) or not 1<=int(parts[1][1:])<=a.tasks_per_proposal or parts[2] not in ('planning','draft','planned','implementing','implemented','integrated','cancelled') or (parts[0],parts[1]) in transitions: p.error('invalid or duplicate task-state')
        transitions[(parts[0],parts[1])]=parts[2]
    if any(int(t[1:])%2 and int(t[1:])<=2*a.planned_per_proposal-1 for _,t in transitions): p.error('task-state overlaps planned-per-proposal')
dependencies={}
for raw in a.depends:
    parts=raw.split(':')
    if len(parts)!=3 or parts[0] not in ['alpha','beta','gamma','delta','epsilon','zeta'][:a.proposals] or any(not re.fullmatch(r'T\d\d',t) or not 1<=int(t[1:])<=a.tasks_per_proposal for t in parts[1:]) or int(parts[1][1:])%2!=int(parts[2][1:])%2 or parts[1]==parts[2]: p.error('invalid same-repository dependency')
    dependencies.setdefault((parts[0],parts[1]),[]).append(parts[2])
out.mkdir(parents=True); (out/'tmp').mkdir()
for key in list(os.environ):
    if key.startswith('DSDD_') or key in ('GIT_DIR','GIT_WORK_TREE','GIT_INDEX_FILE','GIT_COMMON_DIR','GIT_CONFIG_COUNT') or key.startswith(('GIT_CONFIG_KEY_','GIT_CONFIG_VALUE_')):
        os.environ.pop(key,None)
os.environ.update(DSDD_STATE_DIR=str(out/'state'),DSDD_HOOK_STATE=str(out/'hooks'),TMPDIR=str(out/'tmp'),GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_SYSTEM='/dev/null',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@example.test',GIT_COMMITTER_EMAIL='fixture@example.test',GIT_AUTHOR_DATE='2020-01-01T00:00:00+00:00',GIT_COMMITTER_DATE='2020-01-01T00:00:00+00:00',PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
sys.path.insert(0,str(checkout/'src'))
from dsdd import git
from dsdd.cli import main
from dsdd.storage import Store, yaml_bytes, yaml_data
docs=out/'docs'; state=out/'state'; log=out/'build.log'
def note(s):
    with log.open('a') as f: f.write(s+'\n')
def input_file(name,data):
    path=out/name; path.write_bytes(data.encode() if isinstance(data,str) else yaml_bytes(data))
    if isinstance(data,dict) and isinstance(data.get('phases'),list):
        path.with_suffix('.md').write_text('# Fixture plan\n\nFixture audit and regression.\n'+''.join('\n## Phase '+x['id']+'\n'+x['goal']+'.\n' for x in data['phases']))
    return path
def agent(role,inputs):
    files=[]
    if role=='implement' and inputs.get('action')!='assess_plan':
        cases=''.join(f'<testcase classname="Service" name="test_{name}_001"/>' for name in ('ALPHA','BETA','GAMMA','DELTA','EPSILON','ZETA'))
        files=[{'path':'service.py','content':'def status():\n    return "ready"\n'}, {'path':'run_tests.py','content':'from pathlib import Path\nfrom service import status\nassert status() == "ready"\nPath("report.xml").write_text('+repr('<testsuite>'+cases+'</testsuite>')+')\n'}]
    result={'status':'complete','summary':'Fixture result','files':files,'questions':[],'findings':[]}
    if role=='plan-verifier' or (role=='implement' and inputs.get('action')=='assess_plan'):
        result['review']={'examined':['plan phases','proposal review','pinned code'],'evidence':['Inspected persisted-data candidates'],'conclusion':'No undeclared persisted-data changes.','data_changes':[]}
    return result
def cli(*args,expected=0):
    cmd=list(map(str,args)); original=cmd[:]
    for _ in range(12):
        stdout,stderr=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr): code=main(['--root',str(docs),'--state-dir',str(state),'--json',*cmd])
        raw=stdout.getvalue(); note(json.dumps({'command':cmd,'exit':code,'stdout':raw,'stderr':stderr.getvalue()}))
        result=json.loads(raw)
        if result.get('state')!='waiting-role':
            if code!=expected: raise RuntimeError(f'{original}: exit {code}, expected {expected}: {raw}')
            return result
        req=json.loads(Path(result['request']['path']).read_text()); response=agent(req['role'],req['inputs']); result_file=out/'skill-result.json'; result_file.write_text(json.dumps({'request':req['request'],**response})); cmd=['resume',result['operation'],'--result',str(result_file)]
    raise RuntimeError(f'Role did not settle: {original}')
def raw_cli(*args):
    stdout,stderr=io.StringIO(),io.StringIO(); cmd=list(map(str,args))
    with contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr): code=main(['--root',str(docs),'--state-dir',str(state),'--json',*cmd])
    note(json.dumps({'command':cmd,'exit':code,'stdout':stdout.getvalue(),'stderr':stderr.getvalue()})); return code,json.loads(stdout.getvalue())
def build():
    start=time.monotonic()
    for name in ('docs','server','client'):
        path=out/name; path.mkdir(); git.run(path,'init','--initial-branch=main'); git.run(path,'config','user.name','Fixture'); git.run(path,'config','user.email','fixture@example.test')
    suite={'default':{'command':[sys.executable,'run_tests.py'],'junit':['report.xml']}}
    manifest={'schema':1,'product':'fixture','docs':'docs','actor':'Release owner','repos':[{'name':'docs','path':'.','integration':'main','stack':'python'},{'name':'server','path':'../server','integration':'main','stack':'python','platform':'API','suites':suite},{'name':'client','path':'../client','integration':'main','stack':'python','platform':'Device','suites':suite}]}
    if a.preset=='delivery': manifest['repos'][2].pop('suites')
    cli('setup','--manifest',input_file('product.yaml',manifest),'--confirm')
    names=['ALPHA','BETA'] if a.preset=='e19' else (['ALPHA','BETA','GAMMA','DELTA','EPSILON','ZETA'][:a.proposals] if a.preset=='custom' else ['ALPHA']); count=20 if a.preset=='e19' else (1 if a.preset=='delivery' else a.tasks_per_proposal if a.preset=='custom' else 4)
    spec='# CORE — Core\n\n## CORE\n\n### CORE-R01 · Return a status\n- **Delta:** new\n- **Statement:** A service responds with "ready".\n\n#### CORE-001 · A caller receives ready\n- **Delta:** new\n- **Type:** Success\n- **Priority:** High\n- **Given** a deployed service\n- **When** a caller reads its status\n- **Then** the response includes ready\n- **Verification:** API: Automated · Device: Manual\n'
    for name in names:
        ref=name.lower(); tasks=[]
        for i in range(1,count+1):
            task={'id':f'T{i:02}','title':f'{name} task {i}','repo':'server' if i%2 else 'client','cases':[f'{name}-001']}
            if a.preset=='e19' and i>=11 and i%2: task['depends_on']=['T09']
            if a.preset=='custom' and a.dependency_stride and i>a.dependency_stride: task['depends_on']=[f'T{i-a.dependency_stride:02}']
            if (ref,task['id']) in dependencies: task['depends_on']=sorted(set(task.get('depends_on',[])+dependencies[(ref,task['id'])]))
            tasks.append(task)
        agreement={'title':ref+' proposal','objective':'Fixture coverage','new_spec_modules':{name:name.title()},'tasks':tasks,'points':[{'case':f'{name}-001','id':'api','mode':'automated','platform':'API','steps':'request','expected':'ready','participants':['server'],'tests':[{'repo':'server','suite':'default','classname':'Service','name':f'test_{name}_001'}]},{'case':f'{name}-001','id':'device','mode':'manual','platform':'Device','steps':'open','expected':'ready','participants':['client']}]}
        if a.preset=='delivery': agreement['points']=agreement['points'][:1]
        if a.exercise_client or a.preset=='custom':
            agreement['points'][1].update(mode='automated',tests=[{'repo':'client','suite':'default','classname':'Service','name':f'test_{name}_001'}])
        if a.preset=='e19' and name=='ALPHA':
            agreement['sprints']=[{'id':f'sprint-{j+1}','tasks':[{'task':x['id'],'repo':x['repo']} for x in tasks[j*10:(j+1)*10]]} for j in range(2)]
        if a.preset=='custom' and a.explicit_sprints:
            agreement['sprints']=[{'id':f'sprint-{j+1}','tasks':[{'task':x['id'],'repo':x['repo']} for x in tasks[j*len(tasks)//a.explicit_sprints:(j+1)*len(tasks)//a.explicit_sprints]]} for j in range(a.explicit_sprints)]
        delta=spec.replace('CORE',name)
        if a.exercise_client or a.preset=='custom': delta=delta.replace('Device: Manual','Device: Automated')
        if a.preset=='delivery': delta=delta.replace('API: Automated · Device: Manual','API: Automated')
        cli('propose',ref,'--file',input_file(ref+'-agreement.yaml',agreement),'--delta',input_file('delta_'+name+'.md',delta))
        cli('propose',ref,'--freeze')
        if a.preset=='e19' and name=='BETA':
            agreement['tasks'][-1]['state']='cancelled'
            cli('propose','review',ref,'--file',input_file(ref+'-review.yaml',agreement),'--reason','Fixture cancellation')
        if a.preset=='custom' and any(r==ref and v=='cancelled' for (r,_),v in transitions.items()):
            for task in agreement['tasks']:
                if transitions.get((ref,task['id']))=='cancelled': task['state']='cancelled'
            cli('propose','review',ref,'--file',input_file(ref+'-review.yaml',agreement),'--reason','Fixture cancellation')
    if a.preset in ('e19','delivery','barrier'):
        sequence=[('alpha','T01','integrated'),('alpha','T03','implemented'),('alpha','T05','planned'),('alpha','T07','implementing'),('alpha','T09','implementing'),('beta','T01','implementing')] if a.preset=='e19' else [('alpha','T01','planned' if a.preset=='barrier' else 'integrated')]
        for ref,tid,action in sequence:
            mod=ref.upper(); phases=[{'id':'skeleton','goal':'Establish behavior','paths':['service.py','run_tests.py']}]
            if action=='implementing': phases.append({'id':'finish','goal':'Finish behavior','paths':['service.py','run_tests.py']})
            plan={'phases':phases,'verification_parts':[{'case':f'{mod}-001','mode':'automated','tests':[{'repo':'server','suite':'default','classname':'Service','name':f'test_{mod}_001'}]}], 'evidence':[{'requirement':f'{mod}-R01','path':'service.py','line':1,'symbol':'status'}]}
            cli('plan',ref,tid,'server','--file',input_file(f'{ref}-{tid}.yaml',plan),'--close')
            if action!='planned': cli('implement',ref,tid,'server',*(['--phase','skeleton'] if action=='implementing' else []))
            if action=='integrated':
                approval=cli('integrate',ref,tid,'server',expected=3)['approval']; cli('integrate',ref,tid,'server','--approve',approval)
            if (ref,tid)==('alpha','T07'): cli('finding',ref,tid,'server','--summary','Blocking phase','--evidence','fixture','--blocking','--phase','finish')
    if a.preset=='custom':
        for n in range(1,a.draft_proposals+1):
            module=f'DRAFT{n}'; ref=f'draft-{n}'; agreement={'title':ref,'objective':'Fixture draft','new_spec_modules':{module:module},'tasks':[{'id':'T01','title':'Draft task','repo':'server','cases':[f'{module}-001']}], 'points':[{'case':f'{module}-001','id':'api','mode':'automated','platform':'API','steps':'request','expected':'ready','participants':['server'],'tests':[{'repo':'server','suite':'default','classname':'Service','name':'test_ALPHA_001'}]}]}
            cli('propose',ref,'--file',input_file(ref+'-agreement.yaml',agreement),'--delta',input_file('delta_'+module+'.md',spec.replace('CORE',module).replace('API: Automated · Device: Manual','API: Automated')))
        for name in names:
            ref=name.lower()
            for n in range(a.planned_per_proposal):
                tid=f'T{2*n+1:02}'; plan={'phases':[{'id':'skeleton','goal':'Establish behavior','paths':['service.py','run_tests.py']}], 'verification_parts':[{'case':f'{name}-001','mode':'automated','tests':[{'repo':'server','suite':'default','classname':'Service','name':f'test_{name}_001'}]}], 'evidence':[{'requirement':f'{name}-R01','path':'service.py','line':1,'symbol':'status'}]}
                cli('plan',ref,tid,'server','--file',input_file(f'{ref}-{tid}.yaml',plan),'--close')
        for (ref,tid),action in transitions.items():
            if action=='cancelled': continue
            repo_name='server' if int(tid[1:])%2 else 'client'; repo=out/repo_name; mod=ref.upper()
            if action=='planning':
                sha=git.run(repo,'rev-parse','main').stdout.decode().strip(); git.run(repo,'update-ref',f'refs/heads/dsdd/{ref}/{tid}',sha,''); continue
            phases=[{'id':'skeleton','goal':'Establish behavior','paths':['service.py','run_tests.py']}]
            if action=='implementing': phases.append({'id':'finish','goal':'Finish behavior','paths':['service.py','run_tests.py']})
            plan={'phases':phases,'verification_parts':[{'case':f'{mod}-001','mode':'automated','tests':[{'repo':repo_name,'suite':'default','classname':'Service','name':f'test_{mod}_001'}]}], 'evidence':[{'requirement':f'{mod}-R01','path':'service.py','line':1,'symbol':'status'}]}
            cli('plan',ref,tid,repo_name,'--file',input_file(f'{ref}-{tid}.yaml',plan),*([] if action=='draft' else ['--close']))
            if action in ('implementing','implemented','integrated'): cli('implement',ref,tid,repo_name,*(['--phase','skeleton'] if action=='implementing' else []))
            if action=='integrated':
                approval=cli('integrate',ref,tid,repo_name,expected=3)['approval']; cli('integrate',ref,tid,repo_name,'--approve',approval)
        decisions={}
        for raw in a.finding:
            parts=raw.split(':')
            valid_planned=len(parts)>=2 and parts[0] in [name.lower() for name in names] and re.fullmatch(r'T\d\d',parts[1]) and int(parts[1][1:])%2 and int(parts[1][1:])<=2*a.planned_per_proposal-1
            if len(parts) not in (2,3) or ((parts[0],parts[1]) not in transitions and not valid_planned): raise ValueError('finding needs a configured task')
            repo_name='server' if int(parts[1][1:])%2 else 'client'; found=cli('finding',parts[0],parts[1],repo_name,'--summary','Fixture finding','--evidence','fixture','--blocking',*(['--phase',parts[2]] if len(parts)==3 else [])); decisions.setdefault(parts[0],[]).append({'finding':found['finding']['id'],'decision':'resolved','reason':'Fixture decision'})
        if a.close_findings:
            for ref,entries in decisions.items():
                path=out/(ref+'-review.yaml'); path=path if path.exists() else out/(ref+'-agreement.yaml'); agreement=yaml_data(path.read_bytes(),str(path)); agreement['decisions']=entries
                cli('propose','review',ref,'--file',input_file(ref+'-finding-review.yaml',agreement),'--reason','Resolve fixture findings')
        for n in range(a.extra_refs):
            repo=out/'server'; sha=git.run(repo,'rev-parse','main').stdout.decode().strip(); git.run(repo,'update-ref',f'refs/fixture/extra/{n:04}',sha,'')
        used={tid for ref,tid in transitions if ref=='alpha'} | {f'T{2*n+1:02}' for n in range(a.planned_per_proposal)}
        available=[f'T{i:02}' for i in range(1,count+1,2) if f'T{i:02}' not in used]
        if len(available)<sum(k in ('role','question') for k in a.operation): raise ValueError('not enough unused server tasks for requested operations')
        for kind in a.operation:
            if kind in ('role','question'):
                tid=available.pop(0); plan={'phases':[{'id':'skeleton','goal':'Establish behavior','paths':['service.py','run_tests.py']}], 'verification_parts':[{'case':'ALPHA-001','mode':'automated','tests':[{'repo':'server','suite':'default','classname':'Service','name':'test_ALPHA_001'}]}], 'evidence':[{'requirement':'ALPHA-R01','path':'service.py','line':1,'symbol':'status'}]}
                code,data=raw_cli('plan','alpha',tid,'server','--file',input_file(f'operation-{tid}.yaml',plan),'--close')
                if data.get('state')!='waiting-role': raise RuntimeError(f'expected role request: {data}')
                if kind=='question':
                    req=json.loads(Path(data['request']['path']).read_text()); answer={'request':req['request'],'status':'questions','summary':'Fixture question','files':[],'questions':[{'id':'fixture-question','question':'Proceed?','evidence':'fixture','recommendation':'yes'}],'findings':[]}; answer_file=out/'question-result.json'; answer_file.write_text(json.dumps(answer)); code,data=raw_cli('resume',data['operation'],'--result',answer_file)
                    if not data.get('pending'): raise RuntimeError(f'expected pending question: {data}')
            elif kind=='blocked':
                code,data=raw_cli('plan','alpha','T00','server')
                if data.get('state')!='blocked': raise RuntimeError(f'expected blocked operation: {data}')
            else:
                store=Store(state); op=store.start('synthetic-interrupted',[],out,docs); record=store.operation(op); record.update(state='interrupted',blocker='Synthetic fixture interruption',synthetic=True); store.save_operation(record)
    if a.exercise_client:
        plan={'phases':[{'id':'skeleton','goal':'Establish client behavior','paths':['service.py','run_tests.py']}], 'verification_parts':[{'case':'ALPHA-001','mode':'automated','tests':[{'repo':'client','suite':'default','classname':'Service','name':'test_ALPHA_001'}]}], 'evidence':[{'requirement':'ALPHA-R01','path':'service.py','line':1,'symbol':'status'}]}
        cli('plan','alpha','T02','client','--file',input_file('client-T02.yaml',plan),'--close')
        cli('implement','alpha','T02','client')
        approval=cli('integrate','alpha','T02','client',expected=3)['approval']; cli('integrate','alpha','T02','client','--approve',approval)
    result={'preset':a.preset,'base_sha':git.run(checkout,'rev-parse','HEAD').stdout.decode().strip(),'elapsed_seconds':time.monotonic()-start,'expected':{'proposals':len(names),'tasks':len(names)*count},'integration_shas':{name:git.run(out/name,'rev-parse','HEAD').stdout.decode().strip() for name in ('docs','server','client')}}
    if a.preset=='custom':
        result['parameters']={'proposals':a.proposals,'tasks_per_proposal':count,'dependency_stride':a.dependency_stride,'explicit_sprints':a.explicit_sprints,'planned_per_proposal':a.planned_per_proposal}
        planned=len(names)*a.planned_per_proposal; result['expected']['states']={k:v for k,v in {'pending':len(names)*count-planned-len(transitions),'planned':planned}.items() if v}
        for state_name in transitions.values(): result['expected']['states'][state_name]=result['expected']['states'].get(state_name,0)+1
        waiting=sum(k in ('role','question') for k in a.operation)
        if waiting:
            result['expected']['states']['pending']-=waiting; result['expected']['states']['planning']=result['expected']['states'].get('planning',0)+waiting
            if not result['expected']['states']['pending']: del result['expected']['states']['pending']
        result['parameters'].update(dependencies=a.depends,task_states=a.task_state,findings=a.finding,close_findings=a.close_findings,extra_refs=a.extra_refs,operations=a.operation,draft_proposals=a.draft_proposals)
        result['synthetic']={'planning_tasks':[f'{ref}:{tid}' for (ref,tid),value in transitions.items() if value=='planning'],'extra_refs':a.extra_refs,'interrupted_operations':a.operation.count('interrupted')}
    if a.preset=='e19': result['expected'].update(states={'pending':33,'implementing':3,'integrated':1,'implemented':1,'planned':1,'cancelled':1},blocked_pending_min=4,blocking_phase_finding_min=1,alpha_mixed_sprints_min=2,beta_implicit_sprints_min=1)
    (out/'fixture.json').write_text(json.dumps(result,indent=2)); note('build complete'); print(json.dumps(result,indent=2))
try: build()
except Exception as exc:
    note('ERROR: '+repr(exc)); raise
