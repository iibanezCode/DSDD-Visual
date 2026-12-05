#!/usr/bin/env python3
"""Start the isolated installed tool without command-line arguments."""
import json,os,pathlib,select,subprocess,time,urllib.request
root=pathlib.Path('/private/tmp/dsdd-visual-f6');out=pathlib.Path('docs/fases/F6/evidencia/instalacion');out.mkdir(parents=True,exist_ok=True)
env=dict(os.environ,DSDD_ROOT=str(root/'dsdd-pin'),DSDD_STATE_DIR=str(root/'e19-A/state'),DSDD_VISUAL_PORT='0');start=time.monotonic();p=subprocess.Popen([str(root/'bin/dsdd-visual')],cwd=root/'e19-A/docs',env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);result={}
try:
 if not select.select([p.stdout],[],[],60)[0]:raise RuntimeError('No publicó URL')
 url=p.stdout.readline().strip()
 if not url.startswith('http://127.0.0.1:'):raise RuntimeError('No hay URL loopback')
 with urllib.request.urlopen(url+'api/snapshot',timeout=5) as response:data=json.load(response)
 result={'startup_s':time.monotonic()-start,'arguments':[],'tasks':len(data['view']['tasks']),'offline':env.get('UV_OFFLINE'),'status':data['status']['overall']}
finally:
 p.terminate()
 try:p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();p.wait()
 result['exit']=p.returncode;result['stderr']=p.stderr.read();(out/'sin-argumentos.json').write_text(json.dumps(result,indent=2)+'\n')
