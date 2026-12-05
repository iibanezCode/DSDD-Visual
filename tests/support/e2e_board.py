#!/usr/bin/env python3
"""One read-only installed-viewer E2E on the disposable E19 fixture."""
import collections, hashlib, json, os, pathlib, select, subprocess, sys, time, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[2]; SCRATCH=pathlib.Path('/private/tmp/dsdd-visual-f5');FIXTURE=SCRATCH/'e19-run';OUT=ROOT/'docs/fases/F5/evidencia/e2e'
sys.path.insert(0,str(ROOT/'scripts'))
from browser_check import call

def fingerprint():
 return {str(p.relative_to(FIXTURE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in FIXTURE.rglob('*') if p.is_file()}
def main():
 OUT.mkdir(parents=True,exist_ok=True);page=None;process=None
 env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',XDG_CONFIG_HOME=str(SCRATCH/'config'),UV_CACHE_DIR=str(SCRATCH/'uv-cache'),UV_OFFLINE='1',TMPDIR=str(SCRATCH),DSDD_HOOK_STATE=str(FIXTURE/'hooks'))
 try:
  pin=subprocess.check_output(['git','-C',str(SCRATCH/'dsdd-pin'),'rev-parse','HEAD'],text=True).strip();assert pin=='d598d18aa522a1152371d7b8d2ac8b72c1ed3383'
  before=fingerprint()
  process=subprocess.Popen([str(SCRATCH/'bin/dsdd-visual'),'--root',str(FIXTURE/'docs'),'--dsdd',str(SCRATCH/'dsdd-pin'),'--state-dir',str(FIXTURE/'state'),'--port','0','--interval','60'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  if not select.select([process.stdout],[],[],40)[0]:raise RuntimeError('El servidor no publicó URL en 40 s')
  url=process.stdout.readline().strip()
  if not url.startswith('http://127.0.0.1:'):raise RuntimeError('Sin URL de servidor: '+url+' '+process.stderr.read())
  with urllib.request.urlopen(url+'api/snapshot',timeout=10) as response:payload=json.load(response)
  created=call('tab','create','--url',url,'--worktree','folder:9f97826c-1723-454a-bcb6-34af1727c571');page=created['result']['browserPageId'];time.sleep(2)
  probe=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>({cards:document.querySelectorAll('.card').length,headers:[...document.querySelectorAll('#board thead th')].map(e=>e.textContent),text:document.querySelector('#board').textContent}))()")
  dom=json.loads(probe['result']['result']);tasks=payload['view']['tasks'];assert dom['cards']==len(tasks)
  console=call('console','--page',page);assert not [e for e in console['result']['entries'] if e.get('level')=='error']
  counts=dict(collections.Counter(t['state'] for t in tasks));after=fingerprint()
  assert counts.get('implementing',0)>=3 and all(counts.get(state,0)>=1 for state in ('integrated','implemented','cancelled'))
  assert 'Hallazgo de fase' in dom['text'] and 'Espera a' in dom['text']
  result={'pin':pin,'tasks':len(tasks),'states':counts,'dom_cards':dom['cards'],'headers':dom['headers'],'phase_finding_visible':'Hallazgo de fase' in dom['text'],'dependency_visible':'Espera a' in dom['text'],'console':console,'fixture_files_before':len(before),'fixture_files_after':len(after),'fixture_identical':before==after}
  (OUT/'dom-vs-api.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
  assert before==after
  print(json.dumps(result,ensure_ascii=False,indent=2));return 0
 except Exception as e:print('NO VERIFICADO:',repr(e),file=sys.stderr);return 1
 finally:
  if page:
   try:call('tab','close','--page',page)
   except Exception as e:print('No se pudo cerrar pestaña propia:',e,file=sys.stderr)
  if process:
   process.terminate()
   try:process.wait(timeout=10)
   except subprocess.TimeoutExpired:process.kill();process.wait()
if __name__=='__main__':raise SystemExit(main())
