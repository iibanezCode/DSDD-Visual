#!/usr/bin/env python3
"""Exercise the installed viewer against an owned synthetic DSDD product."""
import hashlib,json,os,selectors,signal,subprocess,sys,time,urllib.request
from pathlib import Path
fixture=Path('/private/tmp/dsdd-visual-f4/e2e');executable=Path('/private/tmp/dsdd-visual-f4/bin/dsdd-visual');dsdd=Path('/Users/igoribanez/orca/workspaces/DSDD/visual-snapshot');pin='d598d18aa522a1152371d7b8d2ac8b72c1ed3383';head=subprocess.check_output(['git','-C',str(dsdd),'rev-parse','HEAD'],text=True).strip();assert head==pin,(head,pin)
env=dict(os.environ,DSDD_ROOT=str(dsdd),DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),DSDD_VISUAL_PORT='0',XDG_CONFIG_HOME='/private/tmp/dsdd-visual-f4/config',UV_CACHE_DIR='/private/tmp/dsdd-visual-f4/uv-cache',UV_OFFLINE='1',TMPDIR='/private/tmp/dsdd-visual-f4',PYTHONDONTWRITEBYTECODE='1');runs=[]
def fingerprint():
 result={}
 for root in (fixture/'docs',fixture/'server',fixture/'client',fixture/'state'):
  for p in root.rglob('*'):
   if p.is_file() and not p.is_symlink():result[str(p.relative_to(fixture))]=hashlib.sha256(p.read_bytes()).hexdigest()
 return result
before=fingerprint();proc=subprocess.Popen([str(executable)],cwd=fixture/'docs',env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True);ref='refs/heads/dsdd/alpha/T01';created=False
try:
 sel=selectors.DefaultSelector();sel.register(proc.stdout,selectors.EVENT_READ)
 if not sel.select(45):raise RuntimeError('viewer did not start')
 url=proc.stdout.readline().strip()
 if not url.startswith('http://127.0.0.1:'):raise RuntimeError(f'viewer failed: {url} {proc.stderr.read()}')
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 def request(path):
  with opener.open(url+path,timeout=10) as response:return json.load(response)
 def wait_generation(old):
  end=time.monotonic()+15
  while time.monotonic()<end:
   value=request('api/snapshot')
   if value['generation']>old and not value['status']['cycle_running']:return value
   time.sleep(.1)
  raise RuntimeError('cycle did not finish')
 value=request('api/snapshot');expected=json.loads((fixture/'fixture.json').read_text())['expected'];assert len(value['view']['tasks'])==expected['tasks'];assert len(value['view']['proposals'])==expected['proposals'];assert all(t['state']=='pending' for t in value['view']['tasks']);assert value['view']['consistency']['checked'] is True;assert value['view']['harness']['commit']==pin
 for _ in range(4):
  time.sleep(1.05);start=time.monotonic();old=value['generation'];accepted=request('api/refresh');assert accepted['accepted'],accepted;value=wait_generation(old);runs.append(round(time.monotonic()-start,3))
 after=fingerprint();assert before==after,'snapshot cycles changed fixture files'
 repo=fixture/'server';sha=subprocess.check_output(['git','-C',str(repo),'rev-parse','main'],text=True).strip();assert subprocess.run(['git','-C',str(repo),'show-ref','--verify','--quiet',ref]).returncode!=0;subprocess.check_call(['git','-C',str(repo),'update-ref',ref,sha]);created=True
 time.sleep(1.05);old=value['generation'];assert request('api/refresh')['accepted'];value=wait_generation(old);task=next(t for t in value['view']['tasks'] if t['key']=='alpha/T01/server');assert task['state']=='planning',task
 print(json.dumps({'url':url,'initial_tasks':expected['tasks'],'initial_proposals':expected['proposals'],'cycles_s':runs,'fixture_files_before':len(before),'fixture_files_after':len(after),'no_write_before_mutation':before==after,'after_mutation':task['state'],'commit':head,'consistency':value['view']['consistency']},indent=2))
finally:
 if created:subprocess.run(['git','-C',str(fixture/'server'),'update-ref','-d',ref],check=True)
 if proc.poll() is None:proc.send_signal(signal.SIGTERM)
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait();raise
 if proc.returncode!=0:print('viewer exit:',proc.returncode,'stderr:',proc.stderr.read(),file=sys.stderr)
