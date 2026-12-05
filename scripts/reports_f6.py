#!/usr/bin/env python3
"""Generate startup diagnostics from three synthetic discovery failures."""
import json,os,pathlib,subprocess
root=pathlib.Path('/private/tmp/dsdd-visual-f6');base=root/'a4';base.mkdir(exist_ok=True);out=pathlib.Path('docs/fases/F6/evidencia/a4');out.mkdir(parents=True,exist_ok=True)
for d in ('multiple-state','empty','empty-state','invalid'):(base/d).mkdir(exist_ok=True)
(base/'multiple-state/products.json').write_text(json.dumps([str(root/'e19-A/docs'),str(root/'e19-B/docs')]))
(base/'invalid/product.yaml').write_text('schema: 999\nproduct: fixture\n')
env=dict(os.environ,DSDD_ROOT=str(root/'dsdd-pin'));cases={'E13':(root,['--state-dir',str(base/'multiple-state')]),'E14':(base/'empty',['--state-dir',str(base/'empty-state')]),'E15':(base/'invalid',['--root',str(base/'invalid'),'--state-dir',str(base/'empty-state')])}
for name,(cwd,args) in cases.items():
 p=subprocess.run([str(root/'bin/dsdd-visual'),'--port','0',*args],cwd=cwd,env=env,text=True,capture_output=True,timeout=60)
 (out/(name+'.md')).write_text(p.stderr);(out/(name+'.json')).write_text(json.dumps({'exit':p.returncode,'stdout':p.stdout,'cwd':str(cwd),'args':args},indent=2)+'\n')
