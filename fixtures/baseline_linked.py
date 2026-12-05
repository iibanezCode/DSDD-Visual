#!/usr/bin/env python3
"""Run G1 twice in a detached worktree linked only to the disposable clone."""
import json, os, signal, subprocess, time
from pathlib import Path
base=Path('/private/tmp/dsdd-visual-f0'); wt=base/'baseline-linked'; ev=Path('/Users/igoribanez/Documents/Personal/DSDD-Visual/docs/fases/F0/evidencia/baseline'); py='/Users/igoribanez/Documents/Personal/DSDD/.venv/bin/python'
info={'checkout':str(wt),'head':subprocess.check_output(['git','-C',str(wt),'rev-parse','HEAD'],text=True).strip(),'before':subprocess.check_output(['git','-C',str(wt),'status','--porcelain'],text=True),'runs':[]}
env=dict(os.environ,PYTHONPATH=str(wt/'src'),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(base/'tmp'))
info['import']=subprocess.check_output([py,'-c','import dsdd;print(dsdd.__file__)'],env=env,text=True).strip()
for n in (1,2):
    e=dict(env,DSDD_STATE_DIR=str(base/f'linked-state-{n}'),DSDD_HOOK_STATE=str(base/f'linked-hooks-{n}')); start=time.monotonic()
    with (ev/f'linked-run{n}.txt').open('w') as stream:
        process=subprocess.Popen([py,'-m','unittest','discover','-s','tests','-v'],cwd=wt,env=e,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        try: rc=process.wait(timeout=5400)
        except subprocess.TimeoutExpired: os.killpg(process.pid,signal.SIGKILL); process.wait(); rc=124
    (ev/f'linked-run{n}.exit').write_text(str(rc)+'\n'); info['runs'].append({'run':n,'exit':rc,'wall_seconds':time.monotonic()-start})
info['after']=subprocess.check_output(['git','-C',str(wt),'status','--porcelain'],text=True); (ev/'linked-entorno.json').write_text(json.dumps(info,indent=2))
