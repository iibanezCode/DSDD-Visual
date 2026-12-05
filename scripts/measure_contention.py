#!/usr/bin/env python3
"""Bounded, low-priority CPU contention; always reap owned workers."""
import json,os,pathlib,subprocess,sys,time
root=pathlib.Path('/private/tmp/dsdd-visual-f6');out=pathlib.Path('docs/fases/F6/evidencia/medicion');workers=[];result={'requested_workers':max(1,(os.cpu_count() or 2)//2),'priority':'nice 19'}
try:
 for _ in range(result['requested_workers']):workers.append(subprocess.Popen(['nice','-n','19','yes'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL))
 cmd=[sys.executable,'-I','scripts/measure_cycle.py','--session','contention','--fixture',str(root/'e19-A'),'--dsdd',str(root/'dsdd-pin'),'--binary',str(root/'bin/dsdd-visual'),'--cycles','15','--out',str(out)]
 result['command']=cmd;result['exit']=subprocess.run(cmd).returncode
finally:
 for p in workers:
  if p.poll() is None:p.terminate()
 for p in workers:
  try:p.wait(timeout=3)
  except subprocess.TimeoutExpired:p.kill();p.wait()
 result['all_reaped']=all(p.poll() is not None for p in workers);result['worker_exits']=[p.returncode for p in workers];(out/'contention-workers.json').write_text(json.dumps(result,indent=2)+'\n')
if result.get('exit')!=0:raise SystemExit(result.get('exit',1))
