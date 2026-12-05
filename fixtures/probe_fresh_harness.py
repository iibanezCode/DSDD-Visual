#!/usr/bin/env python3
"""Sweep status barriers with a fresh restored fixture and real plan/finding."""
import argparse, contextlib, io, json, os, re, shutil, subprocess, sys
from pathlib import Path
p=argparse.ArgumentParser(); p.add_argument('case',choices=['c1','c2','c3','c4','c5']); p.add_argument('--limit',type=int); p.add_argument('--start',type=int,default=1); p.add_argument('--end',type=int); p.add_argument('--base',default='/private/tmp/dsdd-visual-f0'); p.add_argument('--fixture-suffix',default=''); a=p.parse_args()
if a.start<1 or (a.end is not None and a.end<a.start) or (a.limit is not None and a.limit<1): p.error('invalid barrier range')
base=Path(a.base).resolve()
if base not in {Path('/private/tmp/dsdd-visual-f0').resolve(),Path('/private/tmp/dsdd-visual-f0-val').resolve()}: p.error('base must be an F0 scratch directory')
if not re.fullmatch(r'[a-z0-9-]*',a.fixture_suffix): p.error('invalid fixture suffix')
f=base/('fresh-'+a.case+a.fixture_suffix); snapshot=base/('snapshot-'+a.case+a.fixture_suffix)
if not f.is_dir() or snapshot.exists(): p.error('fixture must exist and snapshot must not exist')
os.environ.update(DSDD_STATE_DIR=str(f/'state'),DSDD_HOOK_STATE=str(f/'hooks'),TMPDIR=str(f/'tmp'),PYTHONDONTWRITEBYTECODE='1',GIT_CONFIG_GLOBAL='/dev/null',GIT_CONFIG_SYSTEM='/dev/null',GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',GIT_AUTHOR_EMAIL='fixture@example.test',GIT_COMMITTER_EMAIL='fixture@example.test',GIT_AUTHOR_DATE='2020-01-01T00:00:00+00:00',GIT_COMMITTER_DATE='2020-01-01T00:00:00+00:00')
sys.path.insert(0,str(base/'baseline/src')); sys.dont_write_bytecode=True
from dsdd import git
from dsdd.cli import main
from dsdd.storage import yaml_bytes
plan={'phases':[{'id':'skeleton','goal':'Establish behavior','paths':['service.py','run_tests.py']}], 'verification_parts':[{'case':'ALPHA-001','mode':'automated','tests':[{'repo':'server','suite':'default','classname':'Service','name':'test_ALPHA_001'}]}], 'evidence':[{'requirement':'ALPHA-R01','path':'service.py','line':1,'symbol':'status'}]}
(f/'barrier-plan.yaml').write_bytes(yaml_bytes(plan)); (f/'barrier-plan.md').write_text('# Fixture plan\n\n## Phase skeleton\nEstablish behavior.\n')
if a.case=='c1':
    repo=f/'server'; current=subprocess.check_output(['git','-C',str(repo),'branch','--show-current'],text=True).strip()
    if current!='barrier-checkout':
        new=subprocess.check_output(['git','-C',str(repo),'rev-parse','main'],text=True).strip(); old=subprocess.check_output(['git','-C',str(repo),'rev-parse',new+'^'],text=True).strip()
        subprocess.run(['git','-C',str(repo),'switch','-c','barrier-checkout'],check=True,capture_output=True); subprocess.run(['git','-C',str(repo),'update-ref','refs/heads/main',old,new],check=True,capture_output=True)
shutil.copytree(f,snapshot,symlinks=True); original=git.run
def restore():
    if f.parent!=base or snapshot.parent!=base: raise RuntimeError('unsafe path')
    shutil.rmtree(f); shutil.copytree(snapshot,f,symlinks=True)
def call(args):
    out,err=io.StringIO(),io.StringIO()
    with contextlib.redirect_stdout(out),contextlib.redirect_stderr(err): code=main(['--root',str(f/'docs'),'--state-dir',str(f/'state'),'--json',*map(str,args)])
    try: data=json.loads(out.getvalue())
    except Exception: return code,{'raw':out.getvalue(),'stderr':err.getvalue()}
    return code,data
operation=f/'state/operations/ffffffffffffffff.json'; record={'id':'ffffffffffffffff','command':'synthetic','args':[],'cwd':str(f/'docs'),'product':str(f/'docs'),'updated':'2020-01-01T00:00:00+00:00','state':'blocked','blocker':'before','steps':{},'answers':{}}
variant=None
def mutate():
    if a.case=='c3':
        repo=f/'server'; old=subprocess.check_output(['git','-C',str(repo),'rev-parse','refs/heads/dsdd/alpha/T01'],text=True).strip(); new=subprocess.check_output(['git','-C',str(repo),'rev-parse','main'],text=True).strip(); subprocess.run(['git','-C',str(repo),'update-ref','refs/heads/dsdd/alpha/T01',new,old],check=True); return {'synthetic':True,'old':old,'new':new}
    if a.case=='c4':
        if variant=='create': operation.write_text(json.dumps(record))
        elif variant=='replace':
            tmp=operation.with_suffix('.tmp'); tmp.write_text(json.dumps(dict(record,blocker='after'))); os.replace(tmp,operation)
        elif variant=='truncate': operation.write_text('{"id":')
        else: operation.unlink()
        return {'synthetic':True,'variant':variant}
    if a.case=='c1':
        code,data=call(['integrate','alpha','T01','server'])
        if code!=3 or not data.get('approval'): raise RuntimeError(json.dumps(data))
        cmd=['integrate','alpha','T01','server','--approve',data['approval']]
    else: cmd=['plan','alpha','T01','server','--file',str(f/'barrier-plan.yaml'),'--close'] if a.case=='c2' else ['finding','alpha','T01','server','--summary','Fresh barrier finding','--evidence','fixture','--blocking']
    for _ in range(12):
        code,data=call(cmd)
        if data.get('state')!='waiting-role':
            if code: raise RuntimeError(json.dumps(data))
            return data
        req=json.loads(Path(data['request']['path']).read_text()); review={'examined':['plan phases','proposal review','pinned code'],'evidence':['Inspected persisted-data candidates'],'conclusion':'No undeclared persisted-data changes.','data_changes':[]}; answer={'request':req['request'],'status':'complete','summary':'Fixture result','files':[],'questions':[],'findings':[],'review':review}; output=f/'barrier-result.json'; output.write_text(json.dumps(answer)); cmd=['resume',data['operation'],'--result',str(output)]
    raise RuntimeError('role did not settle')
def status():
    try:
        code,data=call(['status']); return {'code':code,'value':data}
    except Exception as exc: return {'code':-1,'error':repr(exc)}
def norm(data):
    s=json.dumps(data,ensure_ascii=False,sort_keys=True).replace(str(f),'<root>')
    s=re.sub(r'\b\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)?\b','<ts>',s)
    for pattern,label in [(r'\b[0-9a-f]{40}\b','sha'),(r'(?<=-F)[0-9a-f]{32}\b','finding'),(r'\b(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{16})\b','id')]:
        seen={}
        def sub(m):
            seen.setdefault(m.group(),len(seen)+1); return f'<{label}:{seen[m.group()]}>'
        s=re.sub(pattern,sub,s,flags=re.I)
    return s
count=0
def counting(*args,**kwargs):
    global count
    count+=1; return original(*args,**kwargs)
try:
    git.run=counting; baseline=status(); total=count; git.run=original
    last=min(max(50,total),a.end if a.end is not None else max(50,total)); last=min(last,a.start+a.limit-1) if a.limit else last
    for i in range(a.start-1,last):
        restore(); variant=('create','replace','truncate','delete')[i%4] if a.case=='c4' else None
        if a.case=='c4' and variant!='create': operation.write_text(json.dumps(record))
        before=status(); count=0; target=i%total+1; mutation=None
        def barrier(*args,**kwargs):
            global count,mutation
            count+=1
            if count==target:
                git.run=original
                try: mutation=mutate()
                finally: git.run=barrier
            return original(*args,**kwargs)
        git.run=barrier; observed=status(); git.run=original; after=status()
        if mutation is None: classification='missing-barrier'
        elif observed['code']: classification='error'
        elif norm(observed)==norm(before): classification='identico-antes'
        elif norm(observed)==norm(after): classification='identico-despues'
        else: classification='mixto'
        print(json.dumps({'case':a.case+'-fresh-harness','variant':variant,'attempt':i+1,'barrier':target,'total_calls':total,'classification':classification,'before':before,'after':after,'observed':observed,'mutation':mutation},ensure_ascii=False),flush=True)
finally:
    git.run=original; restore(); shutil.rmtree(snapshot)
