#!/usr/bin/env python3
"""Exercise the external deadline against a disposable mutated clone."""
import json, os, pathlib, select, subprocess, time, urllib.request
root=pathlib.Path('/private/tmp/dsdd-visual-f6');fake=root/'timeout-harness-2';out=pathlib.Path('docs/fases/F6/evidencia/robustez');out.mkdir(parents=True,exist_ok=True)
def get(url,path):
 with urllib.request.urlopen(url+path,timeout=5) as r:return json.load(r)
def alive(pid):
 try:os.kill(pid,0);return True
 except ProcessLookupError:return False
subprocess.run(['git','clone','--local','--no-hardlinks',str(root/'dsdd-pin'),str(fake)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
proc=subprocess.Popen([str(root/'bin/dsdd-visual'),'--root',str(root/'e19-A/docs'),'--dsdd',str(fake),'--state-dir',str(root/'e19-A/state'),'--port','0','--interval','10'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy());result={'expected':'visor-timeout en 30 s; vista anterior conservada y servicio accesible'}
try:
 if not select.select([proc.stdout],[],[],60)[0]:raise RuntimeError('No URL')
 url=proc.stdout.readline().strip()
 if not url.startswith('http://127.0.0.1:'):raise RuntimeError('No URL válida')
 initial=get(url,'api/snapshot');result['initial_tasks']=len(initial['view']['tasks']);generation=initial['generation'];pidfile=root/'timeout-pids.json'
 script="import json,os,signal,subprocess,time\nchild=subprocess.Popen(['sleep','120'])\nopen("+repr(str(pidfile))+",'w').write(json.dumps([os.getpid(),child.pid]))\nsignal.signal(signal.SIGTERM,signal.SIG_IGN)\ntime.sleep(120)\n"
 (fake/'scripts/workflow.py').write_text(script)
 response=get(url,'api/refresh');result['refresh']=response
 if not response.get('accepted'):raise RuntimeError('Refresco no aceptado')
 start=time.monotonic();deadline=start+40
 while time.monotonic()<deadline:
  current=get(url,'api/snapshot')
  if current['generation']>generation:break
  time.sleep(.1)
 else:raise RuntimeError('No terminó en el plazo del observador')
 result.update({'elapsed_s':time.monotonic()-start,'last_cycle':current['status']['last_cycle'],'overall':current['status']['overall'],'tasks_after':len(current['view']['tasks']),'service_accessible':True,'pids':json.loads(pidfile.read_text()) if pidfile.exists() else []})
 result['alive_after']=[pid for pid in result['pids'] if alive(pid)]
finally:
 proc.terminate()
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.wait()
 result['viewer_exit']=proc.returncode;result['stderr']=proc.stderr.read();(out/'timeout.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
