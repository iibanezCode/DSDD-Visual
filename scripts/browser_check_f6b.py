#!/usr/bin/env python3
"""F6 S11 scenarios: full hostile text, E23 age-independent rendering, basic a11y.

The expectations below are fixed before measuring and are never adjusted to the
output. This script only drives its own Orca tab against the real Server on an
ephemeral loopback port; it does not modify the product.
"""
import argparse, copy, json, pathlib, re, shutil, sys, threading, time
from datetime import datetime, timezone

ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tests'),str(ROOT/'scripts')]
from dsdd_visual.server import Server
from support.view_cases import cases
from browser_check import call, ORCA

SCENARIOS=('hostil-completo','e23-dom','a11y')
WORKTREE='path:'+str(ROOT)

# --- Expectations, written before any measurement -------------------------
EXPECT_HOSTILE={
 'pwned':'undefined',
 'scripts':3,
 'dangerous_elements':0,
 'script_literal':True,
 'document_width_equals_viewport':True,
 'header_position':'sticky',
 'lane_position':'sticky',
 'offsets_within_border':True,
 'console_errors':0,
 'cards_positive':True,
}
EXPECT_E23={
 'operations':2,
 'card_warnings':2,
 'zone_classes_identical':True,
 'warning_classes_identical':True,
 'summary_styles_identical':True,
 'body_styles_identical':True,
 'warning_styles_identical':True,
 'dom_order_is_received_order':True,
 'all_visible':True,
 'opacity_one':True,
 'filter_none':True,
 'no_stale_marker':True,
}
EXPECT_A11Y={
 'lang':'es',
 'h1_count':1,
 'h1_text':'DSDD Visual',
 'header_banner':1,
 'main':1,
 'board_role':'region',
 'board_tabindex':'0',
 'labelled_sections':2,
 'aria_live':'polite',
 'aria_atomic':'true',
 'connection_hidden':True,
 'positive_tabindex':0,
 'tab_first':True,
 'tab_second':True,
 'pill_contrast_min':4.5,
 'body_contrast_min':4.5,
 'focus_outline_min_px':2,
 'focus_outline_style':'solid',
 'focus_contrast_min':3.0,
 'console_errors':0,
}

HOSTILE_PARTS=[
 '<script>alert(1)</script>',
 '"><img src=x onerror=window.__pwned=1>',
 'javascript:',
 '</details><h1>',
 '\u202e',
 '\uff10\uff10\uff10\uff10',
 'A'*200000,
]
HOSTILE=' '.join(HOSTILE_PARTS)


class Cycle:
    def __init__(self,payload):
        self.payload=payload
        self.stall=False
    def current(self):
        if self.stall:time.sleep(9)
        return json.dumps(self.payload).encode()
    def refresh(self):
        self.payload['generation']+=1
        return {'accepted':True}


def check(checks,name,expected,actual,ok=None):
    passed=(expected==actual) if ok is None else ok
    checks.append({'name':name,'expected':expected,'actual':actual,'pass':bool(passed)})
    return bool(passed)


def eval_value(page,url,expression,commands,label):
    result=call('eval','--page',page,'--expect-url',url,'--expression',expression)
    raw=result['result']['result']
    value=json.loads(raw) if isinstance(raw,str) else raw
    commands.append({'label':label,'argv':['eval','--page',page,'--expect-url',url,'--expression',expression],'result':result})
    return value


def wait_until(fn,timeout=30,step=0.4):
    end=time.time()+timeout
    last=None
    while time.time()<end:
        last=fn()
        if last:return True,last
        time.sleep(step)
    return False,last


def open_page(payload,body):
    cycle=Cycle(payload)
    server=Server(0,cycle)
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    page=None
    commands=[]
    try:
        url=f'http://127.0.0.1:{server.server_address[1]}/'
        created=call('tab','create','--url',url,'--worktree',WORKTREE)
        commands.append({'label':'tab-create','argv':['tab','create','--url',url,'--worktree',WORKTREE],'result':created})
        page=created['result']['browserPageId']
        ok,state=wait_until(lambda:call('eval','--page',page,'--expect-url',url,'--expression',
            "document.readyState==='complete' && !!document.querySelector('#status-pill')")['result']['result'],timeout=30)
        if not ok:raise RuntimeError('la página no terminó de cargar')
        return body(page,url,cycle,commands)
    finally:
        try:
            cycle.payload={'generation':cycle.payload.get('generation',1),'status':{'overall':'ok'},'view':None}
            time.sleep(3.2)
        except Exception:
            pass
        if page:
            try:call('tab','close','--page',page)
            except Exception as exc:commands.append({'label':'tab-close-error','error':str(exc)})
            time.sleep(.3)
        server.shutdown();server.server_close();thread.join(timeout=3)


def screenshot(page,out,run_index,suffix,commands):
    result=call('screenshot','--page',page)
    commands.append({'label':f'screenshot-{suffix}','argv':['screenshot','--page',page],'result':result})
    target=out/f'screenshot-{run_index}-{suffix}.png'
    shutil.copyfile(result['result']['path'],target)


def console_errors(page,commands):
    result=call('console','--page',page,'--limit','100')
    commands.append({'label':'console','argv':['console','--page',page,'--limit','100'],'result':result})
    entries=result['result'].get('entries') or []
    return [entry for entry in entries if entry.get('level')=='error']


# --- Scenario 1: HOSTILE COMPLETE (A23/E27) -------------------------------
def hostile_payload():
    payload=copy.deepcopy(cases()['f2-derived'])
    view=payload['view']
    view['product']['name']=HOSTILE
    repos=list(view['product'].get('repos') or [])
    repo_map={repo:HOSTILE+f' repo {i}' for i,repo in enumerate(repos)}
    view['product']['repos']=[repo_map[repo] for repo in repos] or [HOSTILE]
    proposal_map={}
    for i,proposal in enumerate(view['proposals'] or []):
        proposal_map[proposal['id']]=HOSTILE+f' proposal {i}'
        proposal['id']=proposal_map[proposal['id']]
        proposal['title']=HOSTILE
        for sprint in proposal.get('sprints') or []:
            sprint['id']=HOSTILE;sprint['note']=HOSTILE
    tasks=view['tasks'] or []
    first=None
    for i,task in enumerate(tasks):
        task['proposal']=proposal_map.get(task['proposal'],HOSTILE)
        task['repo']=repo_map.get(task['repo'],HOSTILE)
        task['id']=HOSTILE+f' task {i}'
        task['title']=HOSTILE
        task['commit']=HOSTILE
        task['sprint']=HOSTILE
        task['depends_on']=[HOSTILE]
        task['phase_findings']=[] if first else [HOSTILE]
        task['action']={'id':HOSTILE,'command':HOSTILE,'reason':HOSTILE}
        task['action_known']=True
        task['error']={'message':HOSTILE}
        for blocker in task.get('blockers') or []:
            blocker['ref']=HOSTILE;blocker['message']=HOSTILE;blocker['short']=HOSTILE
        phases=task.get('phases')
        if isinstance(phases,dict):
            phases['total']=1
            phases['completed']=[HOSTILE];phases['pending']=[HOSTILE]
            phases['current']=HOSTILE;phases['ready']=[HOSTILE]
            phases['ready_known']=True;phases['blocked_by_unknown']=False
            phases['blocked_by']={HOSTILE:[HOSTILE]}
        if first is None:first=task
    for finding in view['findings'] or []:
        finding['id']=HOSTILE
        finding['summary']=HOSTILE
        finding['phase']=HOSTILE
        finding['proposal']=proposal_map.get(finding['proposal'],HOSTILE)
        finding['affected']=[{'task':first['id'] if first else HOSTILE,'repo':first['repo'] if first else HOSTILE,'accredited':True,'phase_accredited':True}]
        if first is not None:first['phase_findings']=[finding['id']]
    operations=list(view['operations'] or [])
    if operations:operations.append(copy.deepcopy(operations[0]))
    view['operations']=operations
    for task in tasks:task['operations']=[]
    for i,operation in enumerate(operations):
        operation['id']=HOSTILE+f' operation {i}'
        operation['kind']='question' if i==len(operations)-1 else HOSTILE+f' kind {i}'
        operation['reason']=HOSTILE;operation['short']=HOSTILE
        operation['line']=HOSTILE;operation['subcommand']=HOSTILE
        if tasks:
            target=tasks[i%len(tasks)]
            operation['task']={'key':target['key'],'accredited':True}
            target['operations'].append(operation['id'])
    for opening in view['opening'] or []:
        opening['ref']=HOSTILE;opening['title']=HOSTILE
    view['harness']['commit']=HOSTILE
    view['harness']['version']=HOSTILE
    payload['report']={'kind':'error','markdown':HOSTILE}
    payload['status']['notices']=[{'code':'hostile','message':HOSTILE}]
    payload['generation']+=1
    return payload


def hostile_run(out,run_index):
    payload=hostile_payload()
    def body(page,url,cycle,commands):
        checks=[];data={}
        expressions={
         1400:"(()=>{const b=document.querySelector('#board'),th=b.querySelector('thead th:nth-child(2)'),lane=b.querySelector('tbody th');b.scrollTo(250,200);const r=b.getBoundingClientRect(),tr=th.getBoundingClientRect(),lr=lane.getBoundingClientRect();const text=document.body.textContent;const out={pwned:typeof window.__pwned,scripts:document.scripts.length,dangerous_elements:document.querySelectorAll('img,iframe,a[href^=\\\"javascript\\\" i]').length,script_literal:text.includes('<script>alert(1)</script>'),bidi_visible:text.includes('\\u202e'),wide_zeros:text.includes('\\uff10\\uff10\\uff10\\uff10'),document_width:document.documentElement.scrollWidth,viewport:innerWidth,cards:document.querySelectorAll('.card').length,header_position:getComputedStyle(th).position,lane_position:getComputedStyle(lane).position,header_offset:Math.round(tr.top-r.top),lane_offset:Math.round(lr.left-r.left),border_top:b.clientTop,border_left:b.clientLeft,scrolled:Math.round(b.scrollLeft)>0&&Math.round(b.scrollTop)>0,product_literal:document.querySelector('#product-name').textContent.includes('<script>alert(1)</script>'),markers:{product:document.querySelector('#product-name').textContent.includes('<script>alert(1)</script>'),harness:document.querySelector('#harness-info').textContent.includes('<script>'),notices:document.querySelector('#banners').textContent.includes('<script>alert(1)</script>'),zones:document.querySelector('#zones').textContent.includes('<script>alert(1)</script>'),board:document.querySelector('#board').textContent.includes('<script>alert(1)</script>'),report:document.querySelector('#report').textContent.includes('<script>alert(1)</script>')},questionWarnings:document.querySelectorAll('.warning.aviso--question').length};b.scrollTo(0,0);return out})()",
         600:"(()=>{const b=document.querySelector('#board'),th=b.querySelector('thead th:nth-child(2)'),lane=b.querySelector('tbody th');b.scrollTo(200,150);const r=b.getBoundingClientRect(),tr=th.getBoundingClientRect(),lr=lane.getBoundingClientRect();const text=document.body.textContent;const out={pwned:typeof window.__pwned,scripts:document.scripts.length,dangerous_elements:document.querySelectorAll('img,iframe,a[href^=\\\"javascript\\\" i]').length,script_literal:text.includes('<script>alert(1)</script>'),bidi_visible:text.includes('\\u202e'),wide_zeros:text.includes('\\uff10\\uff10\\uff10\\uff10'),document_width:document.documentElement.scrollWidth,viewport:innerWidth,cards:document.querySelectorAll('.card').length,header_position:getComputedStyle(th).position,lane_position:getComputedStyle(lane).position,header_offset:Math.round(tr.top-r.top),lane_offset:Math.round(lr.left-r.left),border_top:b.clientTop,border_left:b.clientLeft,scrolled:Math.round(b.scrollLeft)>0&&Math.round(b.scrollTop)>0,product_literal:document.querySelector('#product-name').textContent.includes('<script>alert(1)</script>'),markers:{product:document.querySelector('#product-name').textContent.includes('<script>alert(1)</script>'),harness:document.querySelector('#harness-info').textContent.includes('<script>'),notices:document.querySelector('#banners').textContent.includes('<script>alert(1)</script>'),zones:document.querySelector('#zones').textContent.includes('<script>alert(1)</script>'),board:document.querySelector('#board').textContent.includes('<script>alert(1)</script>'),report:document.querySelector('#report').textContent.includes('<script>alert(1)</script>')},questionWarnings:document.querySelectorAll('.warning.aviso--question').length};b.scrollTo(0,0);return out})()",
        }
        def hostile_ready():
            state=eval_value(page,url,"(()=>({p:document.querySelector('#product-name').textContent.includes('<script>alert(1)</script>'),c:document.querySelectorAll('.card').length}))()",commands,'wait-hostile')
            return state['p'] and state['c']>0
        ok,_=wait_until(hostile_ready,timeout=40)
        if not ok:raise RuntimeError('la vista hostil no llegó a pintarse')
        for width in (600,1400):
            call('viewport','--page',page,'--width',str(width),'--height','800')
            commands.append({'label':f'viewport-{width}','argv':['viewport','--page',page,'--width',str(width),'--height','800']})
            time.sleep(.4)
            data[str(width)]=eval_value(page,url,expressions[width],commands,f'hostile-{width}')
            screenshot(page,out,run_index,width,commands)
        h=data['1400'];h600=data['600']
        check(checks,'pwned',EXPECT_HOSTILE['pwned'],h['pwned'])
        check(checks,'scripts',EXPECT_HOSTILE['scripts'],h['scripts'])
        check(checks,'dangerous_elements',EXPECT_HOSTILE['dangerous_elements'],h['dangerous_elements'])
        check(checks,'script_literal',EXPECT_HOSTILE['script_literal'],h['script_literal'])
        check(checks,'document_width_equals_viewport@1400',EXPECT_HOSTILE['document_width_equals_viewport'],h['document_width']==h['viewport'])
        check(checks,'document_width_equals_viewport@600',EXPECT_HOSTILE['document_width_equals_viewport'],h600['document_width']==h600['viewport'])
        check(checks,'header_position',EXPECT_HOSTILE['header_position'],h['header_position'])
        check(checks,'lane_position',EXPECT_HOSTILE['lane_position'],h['lane_position'])
        check(checks,'offsets_within_border@1400',EXPECT_HOSTILE['offsets_within_border'],0<=h['header_offset']<=h['border_top'] and 0<=h['lane_offset']<=h['border_left'])
        check(checks,'offsets_within_border@600',EXPECT_HOSTILE['offsets_within_border'],0<=h600['header_offset']<=h600['border_top'] and 0<=h600['lane_offset']<=h600['border_left'])
        check(checks,'cards_positive',EXPECT_HOSTILE['cards_positive'],h['cards']>0)
        check(checks,'boards_scrolled',True,h['scrolled'] and h600['scrolled'])
        check(checks,'literal_product',True,h['product_literal'])
        check(checks,'injected_in_every_region',True,{k:v for k,v in h['markers'].items()},ok=all(h['markers'].values()))
        check(checks,'question_warning',True,h['questionWarnings']>0)
        errors=console_errors(page,commands)
        check(checks,'console_errors',EXPECT_HOSTILE['console_errors'],len(errors))
        return {'checks':checks,'measurements':data,'signature':{'pwned':h['pwned'],'scripts':h['scripts'],'dangerous_elements':h['dangerous_elements'],'script_literal':h['script_literal'],'bidi_visible':h['bidi_visible'],'wide_zeros':h['wide_zeros'],'width_ok':h['document_width']==h['viewport'] and h600['document_width']==h600['viewport'],'header_offset':h['header_offset'],'header_position':h['header_position'],'lane_offset':h['lane_offset'],'lane_position':h['lane_position'],'scrolled':h['scrolled'] and h600['scrolled'],'markers':h['markers'],'questionWarnings':h['questionWarnings'],'cards_positive':h['cards']>0},'commands':commands}
    return open_page(payload,body)


# --- Scenario 2: E23 in DOM/CSS -------------------------------------------
def e23_payload():
    payload=copy.deepcopy(cases()['f2-derived'])
    view=payload['view']
    now=datetime.now(timezone.utc).isoformat()
    view['product']={'name':'E23','root':'/tmp/e23','docs_repo':'docs','actor':'Release owner','repos':['server']}
    view['proposals']=[{'id':'p1','status':'ok','title':'E23','opened':'2026-12-05','sprints':[],'read_at':now,'stale':False}]
    view['findings']=[];view['opening']=[]
    def task(num,op_id):
        return {'key':f'p1/T{num}/server','proposal':'p1','id':f'T{num}','repo':'server','title':f'E23 task {num}',
            'status':'ok','state':'planned','commit':None,'priority':0,'depends_on':[],'sprint':'','blockers':[],
            'blockers_incomplete':False,'action':None,'action_unknown':False,'phases':None,'plan_status':'none',
            'phase_findings':[],'operations':[op_id],'read_at':now,'stale':False,'stage_stale':False,'stage_read_at':now,
            'blockers_known':True,'action_known':False,'phases_known':False,'operations_known':True}
    def operation(op_id,age,text):
        return {'id':op_id,'subcommand':'plan','line':text,'state':'blocked','kind':'question','updated_at':now,
            'age_s':age,'task':{'key':'p1/T1/server','accredited':True},'reason':text,'short':text,'pending':None,
            'read_at':now,'stale':False,'age_s_at_read':age}
    # Received order is oldest first: if the view sorted or marked by age, order/order styling changes.
    view['operations']=[operation('op-old',18000,'E23 texto de la operacion con cinco horas'),operation('op-new',5,'E23 texto de la operacion con cinco segundos')]
    view['tasks']=[task(1,'op-old'),task(2,'op-new')]
    view['operations'][0]['task']={'key':'p1/T1/server','accredited':True}
    view['operations'][1]['task']={'key':'p1/T2/server','accredited':True}
    view['components']['operations']={'status':'ok','errors':[],'read_at':now,'last_ok_at':now}
    view['components']['tasks']={'status':'ok','errors':[],'read_at':now,'last_ok_at':now}
    view['components']['findings']={'status':'ok','errors':[],'read_at':now,'last_ok_at':now}
    view['components']['drafts']={'status':'ok','errors':[],'read_at':now,'last_ok_at':now}
    payload['status']={'overall':'ok','last_complete_at':now,'last_cycle':{'ok':True},'cycle_running':False,'slow':False,'interval_s':10,'backoff_s':0,'possibly_inconsistent':False,'notices':[]}
    payload['generation']+=1
    return payload


def e23_run(out,run_index):
    payload=e23_payload()
    def body(page,url,cycle,commands):
        checks=[]
        ok,_=wait_until(lambda:call('eval','--page',page,'--expect-url',url,'--expression',"document.querySelectorAll('.zone-item').length===2 && document.querySelectorAll('.card').length===2")['result']['result'],timeout=30)
        if not ok:raise RuntimeError('las dos operaciones no llegaron a pintarse')
        expression="""(()=>{
const zone=document.querySelector('#zones details.zone[data-key="zone:attention"]');zone.open=true;
const items=[...zone.querySelectorAll('.zone-item')];items.forEach(d=>d.open=true);
const pick=e=>{const s=getComputedStyle(e);return {opacity:s.opacity,color:s.color,filter:s.filter,display:s.display,textDecorationLine:s.textDecorationLine,fontStyle:s.fontStyle}};
const summaries=items.map(d=>d.querySelector(':scope > summary'));
const bodies=items.map(d=>d.querySelector(':scope > p'));
const warnings=[...document.querySelectorAll('.card .warning.aviso--question')];
return {count:items.length,classes:items.map(d=>d.className),summaryStyles:summaries.map(pick),bodyStyles:bodies.map(pick),warningStyles:warnings.map(pick),warningClasses:warnings.map(e=>e.className),summaryTexts:summaries.map(e=>e.textContent),bodyTexts:bodies.map(e=>e.textContent),visible:items.map(d=>!!(d.offsetParent||d.getClientRects().length)),summaryRects:summaries.map(e=>e.getClientRects().length),bodyRects:bodies.map(e=>e.getClientRects().length),warningRects:warnings.map(e=>e.getClientRects().length),staleMarkers:document.querySelectorAll('.card--stale,[class*=stale],[class*=obsolet]').length,pageText:document.body.textContent,warningCount:warnings.length};
})()"""
        data=eval_value(page,url,expression,commands,'e23')
        for width in (1400,):
            call('viewport','--page',page,'--width',str(width),'--height','800')
            commands.append({'label':f'viewport-{width}','argv':['viewport','--page',page,'--width',str(width),'--height','800']})
        screenshot(page,out,run_index,'1400',commands)
        styles_equal=lambda seq:len(seq)==2 and seq[0]==seq[1]
        check(checks,'operations',EXPECT_E23['operations'],data['count'])
        check(checks,'card_warnings',EXPECT_E23['card_warnings'],data['warningCount'])
        check(checks,'zone_classes_identical',EXPECT_E23['zone_classes_identical'],len(set(data['classes']))==1)
        check(checks,'warning_classes_identical',EXPECT_E23['warning_classes_identical'],len(set(data['warningClasses']))==1)
        check(checks,'summary_styles_identical',EXPECT_E23['summary_styles_identical'],styles_equal(data['summaryStyles']))
        check(checks,'body_styles_identical',EXPECT_E23['body_styles_identical'],styles_equal(data['bodyStyles']))
        check(checks,'warning_styles_identical',EXPECT_E23['warning_styles_identical'],styles_equal(data['warningStyles']))
        order_ok=(len(data['summaryTexts'])==2 and 'hace 5 h' in data['summaryTexts'][0] and bool(re.search(r'hace \d+ s$',data['summaryTexts'][1])))
        check(checks,'dom_order_is_received_order',EXPECT_E23['dom_order_is_received_order'],order_ok)
        check(checks,'all_visible',EXPECT_E23['all_visible'],all(data['visible']) and all(n>0 for n in data['summaryRects']+data['bodyRects']+data['warningRects']))
        all_styles=data['summaryStyles']+data['bodyStyles']+data['warningStyles']
        check(checks,'opacity_one',EXPECT_E23['opacity_one'],all(s['opacity']=='1' for s in all_styles))
        check(checks,'filter_none',EXPECT_E23['filter_none'],all(s['filter']=='none' for s in all_styles))
        forbidden=[word for word in ('obsolet','atenuad','antiguo','anticuad') if word in data['pageText'].lower()]
        check(checks,'no_stale_marker',EXPECT_E23['no_stale_marker'],data['staleMarkers']==0 and not forbidden)
        errors=console_errors(page,commands)
        check(checks,'console_errors',0,len(errors))
        signature={'styles_equal':styles_equal(data['summaryStyles']) and styles_equal(data['bodyStyles']) and styles_equal(data['warningStyles']),'summaryStyles':data['summaryStyles'],'bodyStyles':data['bodyStyles'],'warningStyles':data['warningStyles'],'classes':data['classes'],'warningClasses':data['warningClasses'],'orderKinds':['h' if 'hace 5 h' in t else ('s' if re.search(r'hace \d+ s$',t) else '?') for t in data['summaryTexts']],'staleMarkers':data['staleMarkers'],'forbidden':forbidden,'visible':data['visible']}
        return {'checks':checks,'measurements':data,'signature':signature,'commands':commands}
    return open_page(payload,body)


# --- Scenario 3: basic accessibility --------------------------------------
def a11y_run(out,run_index):
    payload=copy.deepcopy(cases()['f2-derived'])
    payload['report']={'kind':'error','markdown':'Informe de prueba de accesibilidad'}
    payload['generation']+=1
    def body(page,url,cycle,commands):
        checks=[]
        ok,_=wait_until(lambda:call('eval','--page',page,'--expect-url',url,'--expression',"document.querySelectorAll('.card').length>0 && document.querySelector('#status-pill').textContent!=='Arrancando'")['result']['result'],timeout=30)
        if not ok:raise RuntimeError('el tablero no llegó a pintarse')
        call('viewport','--page',page,'--width','900','--height','800')
        commands.append({'label':'viewport-900','argv':['viewport','--page',page,'--width','900','--height','800']})
        time.sleep(.4)
        # Tab order with real key input; activeElement starts at BODY.
        tab_sequence=[]
        for _ in range(2):
            res=call('keypress','--page',page,'--key','Tab')
            commands.append({'label':'keypress-Tab','argv':['keypress','--page',page,'--key','Tab'],'result':res})
            active=eval_value(page,url,"(()=>{const e=document.activeElement;return {tag:e.tagName,id:e.id,cls:e.className}})()",commands,'active-element')
            tab_sequence.append(active)
        expression="""(()=>{document.querySelector('#diagnostics').open=true;const parse=c=>{if(!c)return null;let m=c.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i);if(m){let h=m[1];if(h.length===3)h=h.split('').map(x=>x+x).join('');return {r:parseInt(h.slice(0,2),16),g:parseInt(h.slice(2,4),16),b:parseInt(h.slice(4,6),16),a:1}}m=c.match(/rgba?\\(([\\d.]+),\\s*([\\d.]+),\\s*([\\d.]+)(?:,\\s*([\\d.]+))?\\)/);return m?{r:+m[1],g:+m[2],b:+m[3],a:m[4]===undefined?1:+m[4]}:null};
const lum=c=>{const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};return .2126*f(c.r)+.7152*f(c.g)+.0722*f(c.b)};
const effBg=el=>{for(let n=el;n;n=n.parentElement){const c=parse(getComputedStyle(n).backgroundColor);if(c&&c.a>0)return c}return {r:255,g:255,b:255,a:1}};
const ratio=(fg,bg)=>{const a=lum(fg),b=lum(bg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)};
const cs=el=>getComputedStyle(el),root=cs(document.documentElement);
const pill=document.querySelector('#status-pill'),board=document.querySelector('#board');
const focusables=[...document.querySelectorAll('a[href],button,[tabindex]')].filter(e=>e.tabIndex>=0).map(e=>({tag:e.tagName,id:e.id,cls:e.className,tab:e.tabIndex,visible:!!(e.offsetParent||e.getClientRects().length)}));
let focusRule=null;for(const ss of document.styleSheets){try{for(const r of ss.cssRules){if(r.selectorText&&r.selectorText.split(',').some(x=>x.trim()===':focus-visible')){const outline=r.style.getPropertyValue('outline');const width=r.style.getPropertyValue('outline-width')||outline;const style=r.style.getPropertyValue('outline-style')||outline;const color=r.style.getPropertyValue('outline-color')||outline;focusRule={selector:r.selectorText,outline:outline,width:width,style:style,color:color};}}}catch(e){}}
const focusColor=parse(root.getPropertyValue('--focus'));
return {
 lang:document.documentElement.lang,
 h1Count:document.querySelectorAll('h1').length,
 h1Text:(document.querySelector('h1')||{}).textContent||'',
 headerBanner:document.querySelectorAll('header[role=banner]').length,
 main:document.querySelectorAll('main').length,
 boardRole:board.getAttribute('role'),boardTabindex:board.getAttribute('tabindex'),boardLabel:board.getAttribute('aria-label'),
 labelledSections:document.querySelectorAll('section[aria-labelledby]').length,
 zonesLabel:(document.querySelector('#zones')||{}).getAttribute?document.querySelector('#zones').getAttribute('aria-label'):null,
 bannersLabel:(document.querySelector('#banners')||{}).getAttribute?document.querySelector('#banners').getAttribute('aria-label'):null,
 liveRole:document.querySelector('#live-status').getAttribute('aria-live'),
 liveAtomic:document.querySelector('#live-status').getAttribute('aria-atomic'),
 liveText:document.querySelector('#live-status').textContent,
 connectionHidden:document.querySelector('#connection').hidden,
 connectionClass:document.querySelector('#connection').className,
 hasFocus:document.hasFocus(),
 focusables:focusables,
 focusRule:focusRule,
 focusColorRoot:root.getPropertyValue('--focus'),
 focusContrast:focusColor?ratio(focusColor,effBg(document.querySelector('.topbar'))):null,
 pillColor:cs(pill).color,pillBg:effBg(pill),pillContrast:ratio(parse(cs(pill).color),effBg(pill)),
 bodyColor:cs(document.body).color,bodyBg:parse(cs(document.body).backgroundColor),bodyContrast:ratio(parse(cs(document.body).color),parse(cs(document.body).backgroundColor)),
 secondaryContrast:ratio(parse(cs(document.querySelector('#status-line')).color),effBg(document.querySelector('#status-line'))),
 skipHref:document.querySelector('.skip-link').getAttribute('href'),
 dark:matchMedia('(prefers-color-scheme: dark)').matches
};
})()"""
        data=eval_value(page,url,expression,commands,'a11y')
        snapshot=call('snapshot','--page',page,'--interactive','--json')
        commands.append({'label':'snapshot','argv':['snapshot','--page',page,'--interactive','--json'],'result':snapshot})
        refs=snapshot['result'].get('refs') or {}
        names_by_role={}
        for item in refs.values():
            names_by_role.setdefault(item.get('role',''),set()).add(item.get('name',''))
        button_names=names_by_role.get('button',set())
        link_names=names_by_role.get('link',set())
        region_names=names_by_role.get('region',set())
        check(checks,'lang',EXPECT_A11Y['lang'],data['lang'])
        check(checks,'h1_count',EXPECT_A11Y['h1_count'],data['h1Count'])
        check(checks,'h1_text',EXPECT_A11Y['h1_text'],data['h1Text'].strip())
        check(checks,'header_banner',EXPECT_A11Y['header_banner'],data['headerBanner'])
        check(checks,'main',EXPECT_A11Y['main'],data['main'])
        check(checks,'board_role',EXPECT_A11Y['board_role'],data['boardRole'])
        check(checks,'board_tabindex',EXPECT_A11Y['board_tabindex'],data['boardTabindex'])
        check(checks,'board_label',True,bool(data['boardLabel']))
        check(checks,'labelled_sections',EXPECT_A11Y['labelled_sections'],data['labelledSections'])
        check(checks,'zones_label','Resumen y atención',data['zonesLabel'])
        check(checks,'banners_label','Avisos de estado',data['bannersLabel'])
        check(checks,'aria_live',EXPECT_A11Y['aria_live'],data['liveRole'])
        check(checks,'aria_atomic',EXPECT_A11Y['aria_atomic'],data['liveAtomic'])
        check(checks,'live_text_present',True,bool(data['liveText']))
        check(checks,'connection_hidden',EXPECT_A11Y['connection_hidden'],data['connectionHidden'])
        check(checks,'connection_class','banner banner--error',data['connectionClass'])
        pos=[f['tab'] for f in data['focusables'] if f['tab']>0]
        check(checks,'positive_tabindex',EXPECT_A11Y['positive_tabindex'],len(pos))
        check(checks,'tab_first',True,'skip-link' in tab_sequence[0]['cls'])
        check(checks,'tab_second',True,tab_sequence[1]['id']=='refresh')
        check(checks,'buttons_named',True,'Actualizar ahora' in button_names and 'Copiar informe' in button_names)
        check(checks,'links_named',True,'Saltar al tablero' in link_names)
        check(checks,'regions_named',True,{'Tablero de tasks','Resumen y atención','Actividad del producto','Tablero de tareas'}<=region_names)
        check(checks,'skip_link_target','#board',data['skipHref'])
        width=float(''.join(ch for ch in str(data['focusRule']['width']) if ch.isdigit() or ch=='.') or 0)
        style='solid' if 'solid' in str(data['focusRule']['style']) else str(data['focusRule']['style'])
        check(checks,'focus_outline_rule',True,data['focusRule'] is not None)
        check(checks,'focus_outline_min_px',EXPECT_A11Y['focus_outline_min_px'],width,ok=width>=EXPECT_A11Y['focus_outline_min_px'])
        check(checks,'focus_outline_style',EXPECT_A11Y['focus_outline_style'],style)
        check(checks,'focus_contrast',EXPECT_A11Y['focus_contrast_min'],round(data['focusContrast'],2),ok=round(data['focusContrast'],2)>=EXPECT_A11Y['focus_contrast_min'])
        check(checks,'pill_contrast',EXPECT_A11Y['pill_contrast_min'],round(data['pillContrast'],2),ok=round(data['pillContrast'],2)>=EXPECT_A11Y['pill_contrast_min'])
        check(checks,'body_contrast',EXPECT_A11Y['body_contrast_min'],round(data['bodyContrast'],2),ok=round(data['bodyContrast'],2)>=EXPECT_A11Y['body_contrast_min'])
        check(checks,'console_errors',EXPECT_A11Y['console_errors'],len(console_errors(page,commands)))
        screenshot(page,out,run_index,'900',commands)
        signature={'lang':data['lang'],'h1':data['h1Count'],'headerBanner':data['headerBanner'],'main':data['main'],'board':[data['boardRole'],data['boardTabindex'],bool(data['boardLabel'])],'sections':data['labelledSections'],'nav':[(f['tag'],f['id'] or f['cls'],f['tab']) for f in data['focusables']],'tab':[(x['tag'],x['id'] or x['cls']) for x in tab_sequence],'aria':[data['liveRole'],data['liveAtomic'],data['connectionHidden'],data['connectionClass']],'names':sorted(n for n in button_names|link_names|region_names),'focus':[width,style,round(data['focusContrast'],1)],'ratios':[round(data['pillContrast'],1),round(data['bodyContrast'],1)],'dark':data['dark']}
        return {'checks':checks,'measurements':data,'signature':signature,'commands':commands}
    return open_page(payload,body)


RUNNERS={'hostil-completo':hostile_run,'e23-dom':e23_run,'a11y':a11y_run}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--scenario',choices=SCENARIOS,required=True)
    parser.add_argument('--repeat',type=int,default=1)
    parser.add_argument('--out',type=pathlib.Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        status=call('status')
    except Exception as exc:
        print(f'NO VERIFICADO: no se pudo consultar Orca ({exc})')
        return 3
    runtime=((status.get('result') or {}).get('runtime') or {})
    if status.get('ok') is False or not runtime.get('reachable') or runtime.get('state')!='ready':
        print(f"NO VERIFICADO: Orca runtime {runtime.get('state')!r}, reachable={runtime.get('reachable')!r}")
        return 3
    runs=[];failures=[];error=None
    try:
        for index in range(args.repeat):
            print(f'[{args.scenario}] repetición {index+1}/{args.repeat}',flush=True)
            run=RUNNERS[args.scenario](args.out,index+1)
            runs.append(run)
            failures.extend(c['name'] for c in run['checks'] if not c['pass'])
    except Exception as exc:
        error=f'{type(exc).__name__}: {exc}'
        print('FALLO DE MEDICIÓN:',error)
    report={'scenario':args.scenario,'orca':{'executable':ORCA,'runtime':runtime.get('state'),'version':runtime.get('appVersion')},'runs':runs,'error':error}
    if len(runs)>1:
        first=runs[0]['signature']
        report['repetitions_identical']=all(run['signature']==first for run in runs[1:])
        if not report['repetitions_identical']:failures.append('repetitions-identical')
    (args.out/'mediciones.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for run in runs:
        for item in run['checks']:
            if not item['pass']:
                print(f"  FALLA {item['name']}: esperado={item['expected']!r} medido={item['actual']!r}")
    if error or failures:
        print(f"FALLO: {len(set(failures))} comprobaciones no cumplidas")
        return 1
    print(f"PASA: {args.scenario}, {len(runs)} repetición(es), {len(runs[0]['checks'])} comprobaciones")
    return 0


if __name__=='__main__':
    raise SystemExit(main())
