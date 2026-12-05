#!/usr/bin/env python3
"""Measure complete snapshot subprocesses on an isolated F3 fixture."""
import argparse,hashlib,json,math,os,platform,statistics,subprocess,sys,time
from pathlib import Path
import yaml
p=argparse.ArgumentParser();p.add_argument('checkout',type=Path);p.add_argument('fixture',type=Path);p.add_argument('--runs',type=int,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();checkout=a.checkout.resolve();fixture=a.fixture.resolve()
if not fixture.is_relative_to(Path('/private/tmp/dsdd-visual-f3')):p.error('fixture must be inside F3 scratch')
env=dict(os.environ,PYTHONPATH=str(checkout/'src'),PYTHONDONTWRITEBYTECODE='1',DSDD_STATE_DIR=str(fixture/'state'),DSDD_HOOK_STATE=str(fixture/'hooks'),TMPDIR='/private/tmp/dsdd-visual-f3/tmp');command=[sys.executable,'-m','dsdd.cli','--root',str(fixture/'docs'),'--state-dir',str(fixture/'state'),'--json','snapshot'];a.output.parent.mkdir(parents=True,exist_ok=True);results=[]
for i in range(a.runs):
 start=time.monotonic_ns();proc=subprocess.run(command,env=env,capture_output=True,text=True);seconds=(time.monotonic_ns()-start)/1e9
 try:value=json.loads(proc.stdout)
 except ValueError:value={}
 entry={'index':i+1,'seconds':seconds,'exit':proc.returncode,'consistency':value.get('consistency'),'bytes':len(proc.stdout.encode()),'harness':value.get('harness'),'tasks':len(value.get('tasks') or []),'proposals':len(value.get('proposals') or [])};results.append(entry)
 with a.output.open('a') as f:f.write(json.dumps(entry)+'\n')
sorted_times=sorted(x['seconds'] for x in results);summary={'runs':a.runs,'median_s':statistics.median(sorted_times),'p95_s':sorted_times[math.ceil(.95*a.runs)-1],'max_s':max(sorted_times),'over_10s_or_failed':sum(x['seconds']>10 or x['exit']!=0 for x in results),'failed':sum(x['exit']!=0 for x in results),'command':command,'checkout':str(checkout),'commit':subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip(),'status':subprocess.check_output(['git','-C',str(checkout),'status','--porcelain'],text=True),'python':sys.version,'pyyaml':yaml.__version__,'platform':platform.platform(),'cache':'warm after first; no runs discarded','includes_uv_startup':False,'fixture':str(fixture),'generator_sha256':hashlib.sha256(Path(__file__).with_name('build_fixture.py').read_bytes()).hexdigest(),'harness':results[0]['harness'],'tasks':results[0]['tasks'],'proposals':results[0]['proposals']};a.output.with_suffix('.summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
