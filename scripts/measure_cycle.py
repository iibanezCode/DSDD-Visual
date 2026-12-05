#!/usr/bin/env python3
"""Measure complete viewer cycles through its public loopback API."""
import argparse, collections, hashlib, json, math, os, pathlib, select, statistics, subprocess, sys, time, urllib.request

def digest(root):
 return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
def get(url,path):
 with urllib.request.urlopen(url+path,timeout=5) as r:return json.load(r)
def summary(rows):
 values=sorted(x['wall_s'] if x['ok'] else max(10.000001,x['wall_s']) for x in rows)
 return {'n':len(rows),'median_s':statistics.median(values),'p95_s':values[math.ceil(.95*len(values))-1],'max_s':max(values),'over_10_s':sum(v>10 for v in values),'failures':sum(not x['ok'] for x in rows)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--fixture',type=pathlib.Path,required=True);p.add_argument('--dsdd',type=pathlib.Path,required=True);p.add_argument('--binary',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--cycles',type=int,default=30);p.add_argument('--session',required=True);p.add_argument('--expected-tasks',type=int,default=40);p.add_argument('--scale-only',action='store_true');p.add_argument('--timeout',type=int,default=60);p.add_argument('--allow-fixture-changes',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
 env=os.environ.copy();before=digest(a.fixture);started=time.monotonic();proc=None;rows=[];rejects=[]
 meta={'session':a.session,'load_before':os.getloadavg(),'start_time':time.time(),'fixture':str(a.fixture),'dsdd':str(a.dsdd),'cycles_requested':a.cycles}
 try:
  proc=subprocess.Popen([str(a.binary),'--root',str(a.fixture/'docs'),'--dsdd',str(a.dsdd),'--state-dir',str(a.fixture/'state'),'--port','0','--interval','10'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  if not select.select([proc.stdout],[],[],60)[0]:raise RuntimeError('No se publicó la URL')
  url=proc.stdout.readline().strip();meta['startup_s']=time.monotonic()-started
  if not url.startswith('http://127.0.0.1:'):raise RuntimeError('URL ausente: '+url)
  initial=get(url,'api/snapshot');view=initial['view'];counts=dict(collections.Counter(t['state'] for t in view['tasks']));meta['initial_counts']=counts;meta['harness']=view['harness'];meta['proposals']=len(view['proposals']);meta['tasks']=len(view['tasks'])
  if len(view['tasks'])!=a.expected_tasks or len(view['proposals'])!=2:raise RuntimeError('Número inesperado de tareas o propuestas')
  if not a.scale_only and (counts.get('implementing') not in (3,4) or any(counts.get(s,0)<1 for s in ('integrated','implemented','planned','cancelled'))):raise RuntimeError('La mezcla no coincide con E19')
  with (a.out/(a.session+'.jsonl')).open('w') as stream:
   for i in range(a.cycles):
    while True:
     baseline=get(url,'api/snapshot');g0=baseline['generation']
     if baseline['status']['cycle_running']:
      rejects.append({'cycle':i+1,'reason':'observed-running','at':time.time()});time.sleep(.25);continue
     t0=time.monotonic();response=get(url,'api/refresh')
     if response.get('accepted'):break
     rejects.append({'cycle':i+1,'reason':response.get('reason'),'at':time.time()});time.sleep(.25)
    deadline=t0+a.timeout;payload=None
    while time.monotonic()<deadline:
     payload=get(url,'api/snapshot')
     if payload['generation']>g0 and not payload['status']['cycle_running']:break
     time.sleep(.02)
    else:payload=None
    t1=time.monotonic();status=payload['status'] if payload else {};last=status.get('last_cycle') or {};view=payload.get('view') or {} if payload else {}
    row={'n':i+1,'t0_monotonic':t0,'t1_monotonic':t1,'wall_s':round(t1-t0,6),'generation':payload['generation'] if payload else None,'last_cycle':last,'overall':status.get('overall'),'consistency':view.get('consistency'),'slow':status.get('slow'),'notices':status.get('notices'),'ok':bool(payload and last.get('ok'))}
    rows.append(row);stream.write(json.dumps(row,ensure_ascii=False)+'\n');stream.flush();time.sleep(1.2)
  meta['summary']=summary(rows);meta['refresh_rejections']=rejects
  meta['unstable_or_retried']=sum(not row['consistency'] or not row['consistency'].get('stable') or row['consistency'].get('attempts')!=1 for row in rows)
 finally:
  if proc:
   proc.terminate()
   try:proc.wait(timeout=10)
   except subprocess.TimeoutExpired:proc.kill();proc.wait()
   meta['process_exit']=proc.returncode;meta['stderr']=proc.stderr.read()
  after=digest(a.fixture);meta['fixture_identical']=before==after;meta['changed_files']=sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k));meta['fixture_files']=len(before);meta['load_after']=os.getloadavg();meta['end_time']=time.time();(a.out/(a.session+'.summary.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n')
 if len(rows)!=a.cycles or (not meta['fixture_identical'] and not a.allow_fixture_changes):return 1
 print(json.dumps(meta['summary']));return 0
if __name__=='__main__':raise SystemExit(main())
