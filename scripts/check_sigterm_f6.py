#!/usr/bin/env python3
"""Stop a disposable viewer during a running cycle and record its exit."""
import json, os, pathlib, select, signal, subprocess, time, urllib.request
root=pathlib.Path('/private/tmp/dsdd-visual-f6');out=pathlib.Path('docs/fases/F6/evidencia/robustez');out.mkdir(parents=True,exist_ok=True)
def get(url,path):
 with urllib.request.urlopen(url+path,timeout=5) as r:return json.load(r)
proc=subprocess.Popen([str(root/'bin/dsdd-visual'),'--root',str(root/'e19-A/docs'),'--dsdd',str(root/'dsdd-pin'),'--state-dir',str(root/'e19-A/state'),'--port','0','--interval','60'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy());result={'expected':'SIGTERM durante un ciclo termina el visor en menos de 10 s'}
try:
 if not select.select([proc.stdout],[],[],60)[0]:raise RuntimeError('No URL')
 url=proc.stdout.readline().strip()
 if not url.startswith('http://127.0.0.1:'):raise RuntimeError('No URL válida')
 result['refresh']=get(url,'api/refresh');deadline=time.monotonic()+5
 while time.monotonic()<deadline:
  status=get(url,'api/snapshot')['status']
  if status['cycle_running']:break
  time.sleep(.02)
 else:raise RuntimeError('No se observó ciclo en curso')
 t=time.monotonic();proc.send_signal(signal.SIGTERM);proc.wait(timeout=10);result.update({'observed_running':True,'elapsed_s':time.monotonic()-t,'exit':proc.returncode,'stderr':proc.stderr.read()});result['under_10_s']=result['elapsed_s']<10
finally:
 if proc.poll() is None:proc.kill();proc.wait()
 (out/'sigterm.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
