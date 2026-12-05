import json,os,subprocess,sys
from pathlib import Path
import yaml
root=Path('/private/tmp/dsdd-visual-f2/fixture'); docs=root/'docs'; env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(Path(sys.argv[1]).resolve()/'src'),DSDD_STATE_DIR=str(root/'state'),DSDD_HOOK_STATE=str(root/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f2/tmp');py='/Users/igoribanez/Documents/Personal/DSDD/.venv/bin/python'; output=[]
def git(*args):return subprocess.check_output(['git','-C',str(docs),*args],env=env,text=True).strip()
for case in ('base-null','contracts-scalar','release-scalar'):
    before=git('rev-parse','HEAD'); target=docs/('release/fault/release.yaml' if case=='release-scalar' else 'propose/alpha/propose.yaml'); old=target.read_bytes() if target.exists() else None
    try:
        data={'state':'delivered','proposals':5} if case=='release-scalar' else yaml.safe_load(target.read_bytes())
        if case=='base-null':data['base']=None
        if case=='contracts-scalar':data['contracts']=5
        target.parent.mkdir(parents=True,exist_ok=True);target.write_text(yaml.safe_dump(data,sort_keys=False));git('add',str(target.relative_to(docs)));git('-c','user.name=Fixture','-c','user.email=fixture@example.test','commit','-m',case)
        cmd=[py,'-m','dsdd.cli','--root',str(docs),'--state-dir',str(root/'state'),'snapshot'];p=subprocess.run(cmd,env=env,capture_output=True,text=True);value=json.loads(p.stdout);output.append({'case':case,'command':cmd,'exit':p.returncode,'result':value,'stderr':p.stderr})
    finally:
        git('reset','--hard',before)
        if old is None and target.exists():target.unlink()
print(json.dumps(output,indent=2))
