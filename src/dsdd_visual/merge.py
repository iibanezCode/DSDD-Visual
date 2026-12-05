"""Replace independent units while preserving explicitly unreadable data."""
from copy import deepcopy
from datetime import datetime,timezone
from .contract import ContractError,validate

def now():return datetime.now(timezone.utc).isoformat()
def _stamp(item,at,stale=False):
    value=deepcopy(item);value['read_at']=at;value['stale']=stale
    if stale:value['stale_since']=value.get('stale_since',at)
    else:value.pop('stale_since',None)
    return value

def _stale(item,at):
    value=deepcopy(item);value['stale']=True;value.setdefault('stale_since',at);return value

def _identity(product):return tuple(product.get(k) for k in ('root','name','docs_repo'))

def _task(row,at,old=None):
    value=_stamp(row,at);value['stage_stale']=False;value['stage_read_at']=at
    if row['status']=='error':
        value['state']=(old or {}).get('state');value['commit']=(old or {}).get('commit');value['stage_read_at']=(old or {}).get('stage_read_at',(old or {}).get('read_at'));value['stage_stale']=bool(old)
    value['blockers_known']=row.get('blockers') is not None and not row.get('blockers_incomplete',True)
    value['action_known']=not row.get('action_unknown',True)
    value['phases_known']=row.get('plan_status')!='error'
    phases=value.get('phases')
    if isinstance(phases,dict):
        ready=phases.get('ready');phases['ready']=ready if isinstance(ready,list) and all(isinstance(x,str) for x in ready) else None;phases['ready_known']=phases['ready'] is not None;phases['blocked_by_unknown']=phases.get('blocked_by') is None
    value['operations_known']=row.get('operations') is not None
    return value

def merge(previous,snapshot,at=None):
    validate(snapshot)
    snapshot=deepcopy(snapshot)
    allowed={
        'proposals':{'id','status','title','opened','revision','sprints','error','findings_status'},
        'tasks':{'key','proposal','id','repo','title','status','state','commit','priority','depends_on','sprint','error','blockers','blockers_incomplete','action','action_unknown','phases','plan_status','phase_findings','operations'},
        'findings':{'id','proposal','summary','blocking','phase','repo','task','affected'},
        'operations':{'id','subcommand','line','state','kind','updated_at','age_s','task','reason','short','pending'},
        'opening':{'ref','status','title','updated_at','error'},
    }
    for name,fields in allowed.items():
        if snapshot[name] is not None:
            snapshot[name]=[{k:v for k,v in item.items() if k in fields} for item in snapshot[name]]
    for task in snapshot['tasks'] or []:
        if isinstance(task.get('phases'),dict):task['phases']={k:v for k,v in task['phases'].items() if k in {'total','completed','pending','blocked_by','current','ready'}}
    snapshot['components']={k:v for k,v in snapshot['components'].items() if k in {'product','proposals','tasks','sprints','plans','findings','operations','drafts'}}
    at=at or now();old=previous or {};product=snapshot['product']
    if old and _identity(old['product'])!=_identity(product):raise ContractError('product-identity-changed','product identity changed')
    if snapshot['components']['product']['status']!='ok' or snapshot['proposals'] is None:raise ContractError('scope-unavailable','product or proposals unavailable')
    result={'product':deepcopy(product),'harness':deepcopy(snapshot['harness']),'consistency':deepcopy(snapshot['consistency']),'generated_at':snapshot['generated_at'],'read_at':at,'components':{},'last_complete_at':old.get('last_complete_at')}
    for name,component in snapshot['components'].items():
        prev=old.get('components',{}).get(name,{});entry=deepcopy(component);entry['read_at']=at;entry['last_ok_at']=at if entry['status']=='ok' else prev.get('last_ok_at');result['components'][name]=entry
    old_props={x['id']:x for x in old.get('proposals',[])};old_tasks={x['key']:x for x in old.get('tasks',[])};broken=set();result['proposals']=[]
    for item in snapshot['proposals']:
        if item['status']=='error':
            broken.add(item['id']);prior=old_props.get(item['id']);row=_stale(prior,at) if prior else _stamp(item,at,False);row['status']='error';row['error']=deepcopy(item.get('error'));result['proposals'].append(row)
        else:result['proposals'].append(_stamp(item,at))
    if snapshot['tasks'] is None:result['tasks']=[_stale(x,at) for x in old.get('tasks',[])]
    else:
        fresh={x['key']:_task(x,at,old_tasks.get(x['key'])) for x in snapshot['tasks']};result['tasks']=[]
        for proposal in snapshot['proposals']:
            pid=proposal['id']
            if pid in broken:result['tasks'].extend(_stale(t,at) for t in old.get('tasks',[]) if t['proposal']==pid)
            else:result['tasks'].extend(fresh[t['key']] for t in snapshot['tasks'] if t['proposal']==pid)
    for col,key,component in (('findings','id','findings'),('operations','id','operations'),('opening','ref','drafts')):
        incoming=snapshot[col];prior=old.get(col,[]);prior_by={x[key]:x for x in prior}
        if incoming is None:result[col]=[_stale(x,at) for x in prior];continue
        rows=[];seen=set()
        for item in incoming:
            ident=item[key];seen.add(ident)
            if col=='opening' and item.get('status')=='error' and ident in prior_by:
                row=_stale(prior_by[ident],at);row['error']=deepcopy(item.get('error'))
            else:
                row=_stamp(item,at,item.get('status')=='error')
                if col=='operations':row['age_s_at_read']=item.get('age_s')
            rows.append(row)
        if col=='operations' and snapshot['components'][component]['errors']:rows.extend(_stale(x,at) for x in prior if x[key] not in seen)
        if col=='findings':
            failed={p['id'] for p in snapshot['proposals'] if p.get('findings_status')=='error'}
            rows.extend(_stale(x,at) for x in prior if x.get('proposal') in failed and x[key] not in seen)
        result[col]=rows
    complete=all(c['status']=='ok' for c in snapshot['components'].values()) and snapshot['consistency']['stable'] and not any(x.get('stale') or x.get('stage_stale') for c in ('proposals','tasks','findings','operations','opening') for x in result[c])
    if complete:result['last_complete_at']=at
    return result
