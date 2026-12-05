"""Capture startup failures using only isolated F4 fixtures."""
import json,os,subprocess
from pathlib import Path
r=Path('/private/tmp/dsdd-visual-f4');dsdd='/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot';exe=str(r/'bin/dsdd-visual');env=dict(os.environ,DSDD_ROOT=dsdd,DSDD_HOOK_STATE=str(r/'hooks'),XDG_CONFIG_HOME=str(r/'config'),UV_CACHE_DIR=str(r/'uv-cache'),UV_OFFLINE='1',TMPDIR=str(r),PYTHONDONTWRITEBYTECODE='1');out=Path('/Users/igoribanez/Documents/Personal/DSDD-Visual/docs/fases/F4/evidencia/informes')
for name,cwd,state,extra in [('e14',r/'missing',r/'missing-state',[]),('e15',r/'invalid',r/'missing-state',['--root',str(r/'invalid')]),('e13',r,r/'multiple-state',[])]:
 cmd=[exe,'--port','0','--state-dir',str(state),*extra];p=subprocess.run(cmd,cwd=cwd,env=dict(env,DSDD_STATE_DIR=str(state)),capture_output=True,text=True,timeout=45);(out/f'{name}.md').write_text(p.stderr);(out/f'{name}.json').write_text(json.dumps({'command':cmd,'cwd':str(cwd),'exit':p.returncode,'stdout':p.stdout},indent=2));print(name,p.returncode)
