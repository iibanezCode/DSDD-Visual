#!/usr/bin/env python3
"""Check a fixture's file contents before and after 20 snapshot processes."""
import hashlib,json,os,subprocess,sys
from pathlib import Path
checkout=Path(sys.argv[1]).resolve(); fixture=Path(sys.argv[2]).resolve()
def fingerprint():
    out={}
    for root in (fixture/'docs',fixture/'server',fixture/'client',fixture/'state'):
        for path in sorted(root.rglob('*')):
            if path.is_file() and not path.is_symlink(): out[str(path.relative_to(fixture))]=hashlib.sha256(path.read_bytes()).hexdigest()
    return out
env=dict(os.environ,DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f1/tmp',PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(checkout/'src'))
cmd=[sys.executable,str(checkout/'scripts/workflow.py'),'--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json','snapshot']
before=fingerprint(); codes=[]
for _ in range(20):
    p=subprocess.run(cmd,env=env,capture_output=True,text=True); codes.append(p.returncode)
    if p.returncode: print(json.dumps({'error':p.stdout,'stderr':p.stderr,'exit':p.returncode})); sys.exit(1)
after=fingerprint(); changed=sorted(k for k in before.keys() | after.keys() if before.get(k)!=after.get(k))
print(json.dumps({'command':cmd,'exits':codes,'before_count':len(before),'after_count':len(after),'changed':changed,'operations_before':sum('/operations/' in '/'+k for k in before),'operations_after':sum('/operations/' in '/'+k for k in after),'locks_before':sum('/locks/' in '/'+k for k in before),'locks_after':sum('/locks/' in '/'+k for k in after)},indent=2)); sys.exit(bool(changed))
