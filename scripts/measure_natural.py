#!/usr/bin/env python3
"""Observe consecutive scheduled viewer cycles over loopback without refresh."""
import argparse, datetime, hashlib, json, os, pathlib, select, subprocess, time, urllib.request
p=argparse.ArgumentParser();p.add_argument('--fixture',type=pathlib.Path,required=True);p.add_argument('--dsdd',type=pathlib.Path,required=True);p.add_argument('--binary',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--cycles',type=int,default=30);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
def get(url):
 with urllib.request.urlopen(url+'api/snapshot',timeout=5) as r:return json.load(r)
def digest(root):return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
before=digest(a.fixture)
proc=subprocess.Popen([str(a.binary),'--root',str(a.fixture/'docs'),'--dsdd',str(a.dsdd),'--state-dir',str(a.fixture/'state'),'--port','0','--interval','10'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=os.environ.copy());rows=[]
try:
 if not select.select([proc.stdout],[],[],60)[0]:raise RuntimeError('No se publicó la URL')
 url=proc.stdout.readline().strip()
 if not url.startswith('http://127.0.0.1:'):raise RuntimeError('URL ausente')
 generation=get(url)['generation'];deadline=time.monotonic()+a.cycles*15+30
 with (a.out/'C.jsonl').open('w') as stream:
  while len(rows)<a.cycles and time.monotonic()<deadline:
   data=get(url)
   if data['generation']>generation and not data['status']['cycle_running']:
    last=data['status']['last_cycle'];rows.append({'generation':data['generation'],'last_cycle':last,'slow':data['status']['slow'],'observed_monotonic':time.monotonic()});generation=data['generation'];stream.write(json.dumps(rows[-1])+'\n');stream.flush()
   time.sleep(.25)
finally:
 proc.terminate()
 try:proc.wait(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.wait()
 starts=[datetime.datetime.fromisoformat(x['last_cycle']['started_at']) for x in rows];deltas=[(b-a).total_seconds() for a,b in zip(starts,starts[1:])];after=digest(a.fixture);summary={'cycles':len(rows),'expected':a.cycles,'min_interval_s':min(deltas) if deltas else None,'max_interval_s':max(deltas) if deltas else None,'failures':sum(not r['last_cycle']['ok'] for r in rows),'slow':sum(r['slow'] for r in rows),'intervals_under_10':sum(x<10 for x in deltas),'fixture_identical':before==after,'changed_files':sorted(k for k in set(before)|set(after) if before.get(k)!=after.get(k)),'process_exit':proc.returncode};(a.out/'C.summary.json').write_text(json.dumps(summary,indent=2)+'\n')
if len(rows)!=a.cycles:raise SystemExit(1)
