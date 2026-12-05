#!/usr/bin/env python3
"""Exercise retries by moving only a disposable fixture integration ref."""
import json,os,pathlib,subprocess,sys,threading,time
root=pathlib.Path('/private/tmp/dsdd-visual-f6');repo=root/'e19-C/server';out=pathlib.Path('docs/fases/F6/evidencia/medicion');ref='refs/heads/main'
def git(*args):return subprocess.check_output(['git','-C',str(repo),*args],text=True).strip()
original=git('rev-parse',ref);previous=git('rev-parse',ref+'^1');stop=threading.Event();events=[]
def mutate():
 i=0
 while not stop.is_set():
  target=previous if i%2==0 else original
  p=subprocess.run(['git','-C',str(repo),'update-ref',ref,target],capture_output=True,text=True);events.append({'at':time.time(),'target':target,'exit':p.returncode,'error':p.stderr});i+=1;stop.wait(.4)
thread=threading.Thread(target=mutate);thread.start();result={'original':original,'alternate':previous,'intentionally_mutated':str(repo)}
try:
 cmd=[sys.executable,'-I','scripts/measure_cycle.py','--session','mutation','--fixture',str(root/'e19-C'),'--dsdd',str(root/'dsdd-pin'),'--binary',str(root/'bin/dsdd-visual'),'--cycles','15','--scale-only','--allow-fixture-changes','--out',str(out)];result['command']=cmd;result['exit']=subprocess.run(cmd).returncode
finally:
 stop.set();thread.join();subprocess.run(['git','-C',str(repo),'update-ref',ref,original],check=True);result['restored']=git('rev-parse',ref)==original;result['events']=events;(out/'mutation-events.json').write_text(json.dumps(result,indent=2)+'\n')
if result.get('exit')!=0 or not result['restored']:raise SystemExit(1)
