#!/usr/bin/env python3
"""Exercise discovery and invalid-manifest failures in isolated scratch."""
import json,os,subprocess,sys
from pathlib import Path
checkout=Path(sys.argv[1]).resolve(); root=Path('/private/tmp/dsdd-visual-f1/global-errors'); root.mkdir(parents=True,exist_ok=True)
invalid=root/'invalid'; invalid.mkdir(exist_ok=True); (invalid/'product.yaml').write_text('schema: 0\n')
empty=root/'empty'; empty.mkdir(exist_ok=True)
env=dict(os.environ,DSDD_STATE_DIR=str(root/'state'),DSDD_HOOK_STATE=str(root/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f1/tmp',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(checkout/'src'))
results=[]
for name,cwd,args in [('invalid-manifest',invalid,['--root',str(invalid)]),('missing-product',empty,[])]:
    cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--state-dir',str(root/'state'),*args,'snapshot']; p=subprocess.run(cmd,cwd=cwd,env=env,capture_output=True,text=True)
    results.append({'case':name,'cwd':str(cwd),'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
multiple=root/'multiple-state'; multiple.mkdir(exist_ok=True)
(multiple/'products.json').write_text(json.dumps(['/private/tmp/dsdd-visual-f0/small2/docs','/private/tmp/dsdd-visual-f0/small3/docs']))
cwd=Path('/private/tmp/dsdd-visual-f0'); cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--state-dir',str(multiple),'snapshot']; p=subprocess.run(cmd,cwd=cwd,env=dict(env,DSDD_STATE_DIR=str(multiple)),capture_output=True,text=True)
results.append({'case':'multiple-products','cwd':str(cwd),'command':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
print(json.dumps(results,indent=2,ensure_ascii=False))
