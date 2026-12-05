#!/usr/bin/env python3
"""Check a disposable local board in an Orca-owned tab; never enumerate tabs."""
import argparse, copy, json, os, pathlib, shutil, subprocess, sys, threading, time
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests')]
from dsdd_visual.server import Server
from support.view_cases import cases
ORCA='/Applications/Orca.app/Contents/Resources/bin/orca'
OUT=ROOT/'docs/fases/F5/evidencia/navegador'
def call(*args):
 p=subprocess.run([ORCA,*args,'--json'],text=True,capture_output=True,timeout=45)
 if p.returncode: raise RuntimeError(f'{args[0]}: {p.stderr or p.stdout}')
 result=json.loads(p.stdout)
 if result.get('ok') is False: raise RuntimeError(str(result))
 return result
class Cycle:
 def __init__(self):
  self.payload=copy.deepcopy(cases()['f2-derived'])
  self.responses=[{'accepted':False,'reason':'running'},{'accepted':False,'reason':'too-soon'},{'accepted':True}];self.stall=False
  tasks=self.payload['view']['tasks']
  if tasks: tasks[0]['title']='<img src=x onerror=window.__pwned=1> & texto literal'
 def current(self):
  if self.stall:time.sleep(9)
  return json.dumps(self.payload).encode()
 def refresh(self):
  result=self.responses.pop(0) if self.responses else {'accepted':True}
  if result['accepted']:self.payload['generation']+=1
  return result
def run(n):
 page=None; cycle=Cycle();server=Server(0,cycle);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start(); data={}
 try:
  url=f'http://127.0.0.1:{server.server_address[1]}/'
  created=call('tab','create','--url',url,'--worktree','folder:9f97826c-1723-454a-bcb6-34af1727c571')
  data['created']=created
  result=created.get('result',{})
  page=result.get('browserPageId') or result.get('pageId')
  if not page: raise RuntimeError('No se recibió el identificador de pestaña: '+str(created))
  time.sleep(2)
  for width in (600,900,1400):
   data[f'viewport-{width}']=call('viewport','--page',page,'--width',str(width),'--height','800')
   data[f'dom-{width}']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>{const b=document.querySelector('#board'),t=b.querySelector('table'),h=b.querySelector('thead th:nth-child(2)'),l=b.querySelector('tbody th');return {title:document.title,cards:document.querySelectorAll('.card').length,hostile:document.body.textContent.includes('<img src=x onerror=window.__pwned=1>'),pwned:typeof window.__pwned,scripts:document.scripts.length,viewport:innerWidth,documentWidth:document.documentElement.scrollWidth,boardWidth:b.clientWidth,scrollWidth:b.scrollWidth,boardHeight:b.clientHeight,scrollHeight:b.scrollHeight,headerSticky:h&&getComputedStyle(h).position,laneSticky:l&&getComputedStyle(l).position}})()")
   dom=json.loads(data[f'dom-{width}']['result']['result'])
   assert dom['cards'] and dom['hostile'] and dom['pwned']=='undefined' and dom['scripts']==3
   assert dom['viewport']==dom['documentWidth'] and dom['scrollWidth']>dom['boardWidth']
   assert dom['headerSticky']==dom['laneSticky']=='sticky'
   data[f'screenshot-{width}']=call('screenshot','--page',page)
   shutil.copyfile(data[f'screenshot-{width}']['result']['path'],OUT/f'screenshot-{n+1}-{width}.png')
  data['scroll']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>{const b=document.querySelector('#board'),h=b.querySelector('thead th:nth-child(2)'),l=b.querySelector('tbody th');b.scrollTo(200,150);const r=b.getBoundingClientRect(),hr=h.getBoundingClientRect(),lr=l.getBoundingClientRect();return {left:b.scrollLeft,top:b.scrollTop,headerOffset:hr.top-r.top,laneOffset:lr.left-r.left}})()")
  scroll=json.loads(data['scroll']['result']['result']);assert scroll['left']>0 and scroll['top']>0
  cycle.payload['generation']+=1
  cycle.payload['status']['overall']='partial'
  cycle.payload['view']['components']['operations']['status']='error'
  cycle.payload['view']['tasks'][0]['blockers_known']=False
  time.sleep(4)
  data['partial']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>({status:document.querySelector('#status-pill').textContent,cards:document.querySelectorAll('.card').length,text:document.body.textContent}))()")
  partial=json.loads(data['partial']['result']['result']);assert partial['status']=='Parcial' and partial['cards']>0 and 'Bloqueos desconocidos' in partial['text']
  cycle.payload['generation']+=1;cycle.payload['status']['overall']='failed';cycle.payload['status']['last_cycle']={'ok':False,'error_code':'visor-timeout','duration_ms':30000,'exit_code':None}
  time.sleep(4)
  data['failed']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>({status:document.querySelector('#status-pill').textContent,cards:document.querySelectorAll('.card').length,text:document.body.textContent}))()")
  failed=json.loads(data['failed']['result']['result']);assert failed['status']=='Fallido' and failed['cards']==partial['cards'] and 'plazo externo' in failed['text'] and 'datos conservados' in failed['text']
  data['live-before']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>{const b=document.querySelector('#board'),d=b.querySelector('.card details'),s=d.querySelector('summary');d.open=true;s.focus();b.scrollTo(100,100);return {key:d.dataset.key,left:b.scrollLeft,top:b.scrollTop,focus:document.activeElement.dataset.key}})()")
  live_before=json.loads(data['live-before']['result']['result'])
  cycle.payload['generation']+=1;cycle.payload['status']['overall']='ok';cycle.payload['status']['last_cycle']={'ok':True};cycle.payload['view']['tasks'][0]['state']='planned'
  time.sleep(4)
  data['live-after']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>{const b=document.querySelector('#board'),d=b.querySelector('.card details[open]');return {key:d&&d.dataset.key,left:b.scrollLeft,top:b.scrollTop,focus:document.activeElement.dataset.key}})()")
  live_after=json.loads(data['live-after']['result']['result']);assert live_before==live_after
  attack='<script>alert(1)</script> <img src=x onerror=window.__pwned=1> javascript: </details><h1>\u202e'
  view=cycle.payload['view'];view['product']['name']=attack;view['proposals'][0]['title']=attack;view['tasks'][0]['title']=attack
  if view['findings']:view['findings'][0]['summary']=attack
  if view['operations']:view['operations'][0]['reason']=attack;view['operations'][0]['short']=attack
  if view['opening']:view['opening'][0]['title']=attack
  cycle.payload['report']={'kind':'error','markdown':attack};cycle.payload['status']['notices']=[{'code':'hostile','message':attack}];cycle.payload['generation']+=1
  time.sleep(4)
  data['hostile']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>({scripts:document.scripts.length,images:document.querySelectorAll('img,iframe,a[href^=javascript]').length,pwned:typeof window.__pwned,literal:document.body.textContent.includes('<script>alert(1)</script>'),bidi:document.body.textContent.includes('\\u202e'),width:document.documentElement.scrollWidth,viewport:innerWidth}))()")
  hostile=json.loads(data['hostile']['result']['result']);assert hostile['scripts']==3 and hostile['images']==0 and hostile['pwned']=='undefined' and hostile['literal'] and not hostile['bidi'] and hostile['width']==hostile['viewport']
  view=cycle.payload['view'];source=copy.deepcopy(view['tasks']);states=['pending','draft','planned','implementing','implemented','integrated','cancelled','mystery']
  view['product']['name']='Escenario sintético';view['product']['repos']=['server','client','extra'];view['tasks']=[]
  for i in range(60):
   task=copy.deepcopy(source[i%len(source)]);task['id']=f'T{i:02d}';task['repo']=view['product']['repos'][i%3];task['proposal']=view['proposals'][i%len(view['proposals'])]['id'];task['key']=f"{task['proposal']}/{task['id']}/{task['repo']}";task['state']=states[i%len(states)];view['tasks'].append(task)
  cycle.payload['status']['notices']=[];cycle.payload['report']=None;cycle.payload['generation']+=1;time.sleep(4)
  for width in (600,900,1400):
   call('viewport','--page',page,'--width',str(width),'--height','800')
   data[f'wide-tall-{width}']=call('eval','--page',page,'--expect-url',url,'--expression',"(()=>{const b=document.querySelector('#board');b.scrollTo(400,400);const h=b.querySelector('thead th:nth-child(2)'),l=b.querySelector('tbody th'),r=b.getBoundingClientRect();return {cards:document.querySelectorAll('.card').length,columns:b.querySelectorAll('thead th').length-1,sw:b.scrollWidth,cw:b.clientWidth,sh:b.scrollHeight,ch:b.clientHeight,left:b.scrollLeft,top:b.scrollTop,outer:document.documentElement.scrollWidth,inner:innerWidth,header:h.getBoundingClientRect().top-r.top,lane:l.getBoundingClientRect().left-r.left,borderTop:b.clientTop,borderLeft:b.clientLeft}})()")
   geom=json.loads(data[f'wide-tall-{width}']['result']['result']);assert geom['cards']==60 and geom['columns']==8 and geom['sw']>geom['cw'] and geom['sh']>geom['ch'] and geom['left']>0 and geom['top']>0 and geom['outer']==geom['inner'] and geom['ch']>=200
   assert abs(geom['header']-geom['borderTop'])<=1 and abs(geom['lane']-geom['borderLeft'])<=1
  for reason,expected in [('running','Ya hay un ciclo en curso'),('too-soon','Espera un momento')]:
   call('eval','--page',page,'--expect-url',url,'--expression',"document.querySelector('#refresh').click()")
   time.sleep(.5);data[f'refresh-{reason}']=call('eval','--page',page,'--expect-url',url,'--expression',"document.querySelector('#live-status').textContent")
   raw=data[f'refresh-{reason}']['result']['result'];assert (json.loads(raw) if raw.startswith('"') else raw)==expected
  oldgen=cycle.payload['generation'];call('eval','--page',page,'--expect-url',url,'--expression',"document.querySelector('#refresh').click()")
  time.sleep(2);assert cycle.payload['generation']==oldgen+1
  data['refresh-accepted']=call('eval','--page',page,'--expect-url',url,'--expression',"({disabled:document.querySelector('#refresh').disabled, cards:document.querySelectorAll('.card').length})")
  accepted=json.loads(data['refresh-accepted']['result']['result']);assert not accepted['disabled'] and accepted['cards']==60
  cycle.stall=True;time.sleep(23)
  data['stall']=call('eval','--page',page,'--expect-url',url,'--expression',"({visible:!document.querySelector('#connection').hidden,text:document.querySelector('#connection').textContent,cards:document.querySelectorAll('.card').length})")
  stalled=json.loads(data['stall']['result']['result']);assert stalled['visible'] and 'Sin conexión' in stalled['text'] and stalled['cards']==60
  cycle.stall=False;time.sleep(5)
  data['recovered']=call('eval','--page',page,'--expect-url',url,'--expression',"({hidden:document.querySelector('#connection').hidden,cards:document.querySelectorAll('.card').length})")
  recovered=json.loads(data['recovered']['result']['result']);assert recovered['hidden'] and recovered['cards']==60
  data['snapshot']=call('snapshot','--page',page)
  data['console']=call('console','--page',page)
  assert not [entry for entry in data['console']['result']['entries'] if entry.get('level')=='error']
  return data
 finally:
  if page:
   try:data['closed']=call('tab','close','--page',page)
   except Exception as e:data['close_error']=str(e)
  server.shutdown();server.server_close();thread.join(timeout=3)
def main():
 global OUT
 p=argparse.ArgumentParser();p.add_argument('--repeat',type=int,default=1);p.add_argument('--out',type=pathlib.Path,default=OUT);args=p.parse_args();OUT=args.out;OUT.mkdir(parents=True,exist_ok=True)
 results=[]
 try:
  for i in range(args.repeat):results.append(run(i))
 except AssertionError as e:
  (OUT/'error.txt').write_text(repr(e)+'\n');print('FALLO:',repr(e));return 1
 except Exception as e:
  (OUT/'error.txt').write_text(str(e)+'\n');print('NO VERIFICADO:',e);return 3
 (OUT/'mediciones.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
 print('Mediciones obtenidas; contrastar criterios y consola en mediciones.json.');return 0
if __name__=='__main__':raise SystemExit(main())
