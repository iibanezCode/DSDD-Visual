/* Pure presentation model; time is supplied by the caller. */
(function (scope) {
  'use strict';
  const columns = [
    ['pending', 'Pendiente'], ['planning', 'Planificando'], ['planned', 'Planificada'],
    ['implementing', 'Implementando'], ['implemented', 'Implementada'],
    ['integrated', 'Integrada'], ['cancelled', 'Cancelada']
  ];
  const operationLabels = {question:'Pregunta pendiente', role:'Rol pendiente', blocked:'Operación bloqueada', interrupted:'Interrumpida', running:'En curso'};
  function safeText(value, limit = 4000) {
    const cleaned = String(value ?? '').replace(/[\u0000-\u0009\u000B-\u001F\u007F-\u009F\u200B-\u200F\u202A-\u202E\u2066-\u2069\uFEFF]/gu, '');
    const chars = Array.from(cleaned);
    return chars.length > limit ? chars.slice(0, Math.max(0, limit - 1)).join('') + '…' : cleaned;
  }
  function short(value) { return safeText(String(value ?? '').split('\n')[0], 140); }
  function full(value) {
    const valueText = safeText(value, 4001);
    return Array.from(valueText).length > 4000 ? Array.from(valueText).slice(0, 3988).join('') + ' [recortado]' : valueText;
  }
  function ageSeconds(entity, nowMs) {
    if (!entity || typeof entity !== 'object') return null;
    const stamp = Date.parse(entity.read_at || '');
    if (!Number.isFinite(stamp) || !Number.isFinite(nowMs)) return null;
    if (Object.prototype.hasOwnProperty.call(entity,'age_s_at_read') && entity.age_s_at_read == null) return null;
    const base = entity.age_s_at_read == null ? 0 : Number(entity.age_s_at_read);
    if (!Number.isFinite(base) || base < 0 || nowMs < stamp) return null;
    return Math.floor(base + (nowMs - stamp) / 1000);
  }
  function formatAge(value) {
    if (!Number.isFinite(value) || value < 0) return 'hace tiempo desconocido';
    const sec = Math.floor(value);
    if (sec < 60) return `hace ${sec} s`;
    if (sec < 3600) return `hace ${Math.floor(sec / 60)} min`;
    if (sec < 86400) return `hace ${Math.floor(sec / 3600)} h ${Math.floor(sec % 3600 / 60)} min`;
    return `hace ${Math.floor(sec / 86400)} d ${Math.floor(sec % 86400 / 3600)} h`;
  }
  function columnOf(state) {
    if (state === 'draft') return 'planning';
    return columns.some(([id]) => id === state) ? state : 'other';
  }
  function cycleError(status) {
    const item = status && status.last_cycle;
    if (!item || item.ok) return '';
    const elapsed = Number.isFinite(item.duration_ms) ? `${(item.duration_ms / 1000).toFixed(1)} s` : 'duración desconocida';
    const exit = item.exit_code == null ? 'exit desconocido' : `exit ${safeText(item.exit_code, 20)}`;
    const messages = {
      'visor-timeout':'El visor terminó el proceso de snapshot por superar su plazo externo. No hay datos nuevos.',
      'cycle-timeout':'DSDD agotó su propio plazo interno.',
      'output-too-large':'La salida de DSDD superó el límite permitido.',
      'json-invalid':'La salida de DSDD no es JSON legible.',
      'runner-unavailable':'No se pudo iniciar el proceso de DSDD.',
      'harness-failed':'DSDD terminó con error; consulta el informe.',
      'contract-invalid':'El contrato recibido no es válido; no se fusionó.',
      'schema-unsupported':'La versión del contrato no es compatible; no se fusionó.',
      'contract-duplicate-key':'El contrato contiene identidades duplicadas; no se fusionó.',
      'scope-unavailable':'No se pudo identificar el alcance; se conserva la vista anterior.',
      'product-identity-changed':'Cambió la identidad del producto; se conserva la vista anterior.'
    };
    return `${messages[item.error_code] || `Error: ${safeText(item.error_code, 100)}`} (${elapsed}, ${exit})`;
  }
  function describeStatus(status, nowMs) {
    status = status || {};
    const labels = {ok:'Correcto',partial:'Parcial',failed:'Fallido',starting:'Arrancando'};
    const parsed=status.last_complete_at ? new Date(status.last_complete_at) : null;
    const clock=parsed && Number.isFinite(parsed.getTime()) ? parsed.toLocaleTimeString('es-ES') : null;
    const read = status.last_complete_at ? formatAge(ageSeconds({read_at:status.last_complete_at}, nowMs)) : 'aún ninguna';
    const notices = (status.notices || []).map(x => safeText(x.message, 500));
    if (status.possibly_inconsistent) notices.push('Posiblemente inconsistente');
    if (status.cycle_running) notices.push('Actualizando…');
    const error = cycleError(status);if (error) notices.push(error);
    if (status.overall === 'failed') notices.push(status.backoff_s > 0 ? `Fallo persistente: reintentos espaciados (siguiente en ≤ ${status.backoff_s} s)` : 'Fallo transitorio: se reintenta en el siguiente ciclo');
    return {label:labels[status.overall] || safeText(status.overall || 'Arrancando', 60), read, clock, notices, error};
  }
  function cardOf(task, context) {
    const view=context.view, now=context.nowMs, warnings=[], represented=[];
    const allTasks = view.tasks || [], allFindings = view.findings || [], operations = view.operations || [];
    const retired = ['integrated','cancelled'].includes(task.state);
    if (!retired) for (const id of task.phase_findings || []) {
      const finding=allFindings.find(x => x.id===id && x.proposal===task.proposal);
      if (finding && (finding.affected || []).some(x => x.task===task.id && x.repo===task.repo && x.accredited && x.phase_accredited)) {
        const text=`Hallazgo de fase ${safeText(finding.phase,80)}: ${safeText(finding.id,100)} ${short(finding.summary)}`;
        warnings.push({type:'finding-phase',label:'Hallazgo de fase',short:short(text),full:full(finding.summary)});represented.push(finding.id);
      }
    }
    for (const op of [...operations.filter(x=>x.kind==='question'), ...operations.filter(x=>x.kind!=='question')]) {
      const linked = (task.operations || []).includes(op.id) || (op.task && op.task.accredited && op.task.key===task.key);
      if (!linked) continue;
      const age=ageSeconds(op, now), label=operationLabels[op.kind] || 'Operación';
      warnings.push({type:op.kind==='question'?'question':'operation',label,short:short(`${label} · ${formatAge(age)}`),full:full(op.reason || op.short || ''),ageSeconds:age,operation:op.kind,readAt:op.read_at,baseAge:op.age_s_at_read,stale:!!op.stale});
    }
    const blockers=task.blockers || [];
    for (const blocker of [...blockers.filter(x=>x.kind==='finding'), ...blockers.filter(x=>x.kind==='dependency'), ...blockers.filter(x=>x.kind!=='finding' && x.kind!=='dependency')]) {
      let type,label,message;
      if (blocker.kind==='dependency') {
        type='blocker-dependency';label='Dependencia';const dep=allTasks.find(x => x.proposal===task.proposal && x.repo===task.repo && x.id===blocker.ref);
        message=`Espera a ${safeText(blocker.ref,100)}${dep && dep.state ? ` · ${safeText(dep.state,60)}` : ''}`;
      } else if (blocker.kind==='finding') {
        type='blocker-finding';label='Bloqueo registrado';message=`${safeText(blocker.ref,100)}: ${safeText(blocker.short || blocker.message,4000)}`;represented.push(blocker.ref);
      } else {type='blocker-unclassified';label='Sin clasificar';message=`Bloqueo sin clasificar: ${safeText(blocker.short || blocker.message,4000)}`;}
      warnings.push({type,label,short:short(message),full:full(blocker.message || message)});
    }
    if (!task.blockers_known || task.blockers_incomplete) warnings.push({type:'blockers-unknown',label:'Bloqueos desconocidos',short:'Bloqueos desconocidos',full:'No se pudieron leer todos los bloqueos.'});
    if (!task.operations_known) warnings.push({type:'operations-unknown',label:'Operaciones desconocidas',short:'Operaciones desconocidas',full:'No se pudieron leer todos los vínculos de operaciones.'});
    const phases = task.phases;
    const phasesText = phases && Array.isArray(phases.completed) && Number.isFinite(phases.total) ? `${phases.completed.length}/${phases.total} fases` : task.plan_status==='error' || !task.phases_known ? 'Fases desconocidas' : null;
    const detail=[];
    if (task.action_known && task.action) detail.push(`Siguiente: ${safeText(task.action.id,200)}`, `Comando: ${safeText(task.action.command,1000)}`);
    if (phases && phases.blocked_by_unknown) detail.push('Bloqueos de fase desconocidos');
    if (phases && phases.current) detail.push(`Fase actual: ${safeText(phases.current,100)}`);
    if (Array.isArray(phases && phases.ready) && phases.ready_known) detail.push(`Fases listas: ${phases.ready.map(x=>safeText(x,100)).join(', ')}`);
    detail.push(`Plan: ${safeText(task.plan_status,40)}`);
    if (task.commit) detail.push(`Commit: ${safeText(task.commit,80)}`);
    if (Array.isArray(task.depends_on) && task.depends_on.length) detail.push(`Depende de: ${task.depends_on.map(x=>safeText(x,100)).join(', ')}`);
    if (task.error) detail.push(`Error: ${full(task.error.message)}`);
    const stale=!!task.stale || !!task.stage_stale, stamp=task.stage_stale ? task.stage_read_at : task.read_at;
    return {key:task.key,staleReadAt:stamp,id:safeText(task.id,80),title:safeText(task.title,4000),state:safeText(task.state ?? 'desconocido',80),column:columnOf(task.state),sprintLabel:safeText(task.sprint || '',120),phasesText,warnings,detail,represented,stale,staleAge:formatAge(ageSeconds({read_at:stamp},now))};
  }
  function buildBoard(payload, nowMs) {
    const status=describeStatus(payload && payload.status,nowMs), view=payload && payload.view;
    if (!view) return {status,empty:true,columns:[],lanes:[],zones:[],summary:'Sin datos todavía',banners:[],report:(payload && payload.report) || null};
    const tasks=view.tasks || [], cards=tasks.map(t=>cardOf(t,{view,nowMs})), represented=new Set(cards.flatMap(c=>c.represented));
    const repoOrder=(view.product.repos || []).slice(), extras=[...new Set(tasks.map(t=>t.repo).filter(r=>!repoOrder.includes(r)))].sort();
    const names=repoOrder.concat(extras), proposals=view.proposals || [], cmp=k=>view.components && view.components[k], unreadable=proposals.filter(p=>p.status==='error'), unknownTasks=tasks.length===0 && ((cmp('tasks') && cmp('tasks').status!=='ok') || unreadable.length>0), active=columns.map(([id,label])=>({id,label,count:unknownTasks?null:cards.filter(c=>c.column===id).length}));
    const other=cards.filter(c=>c.column==='other').length;if(other)active.push({id:'other',label:'Otros (estado desconocido)',count:other});
    const lanes=[];for(const repo of names)for(const proposal of proposals){const items=tasks.map((t,i)=>({t,c:cards[i]})).filter(x=>x.t.repo===repo && x.t.proposal===proposal.id);if(items.length)lanes.push({repo:safeText(repo,200),proposal:safeText(proposal.id,200),title:safeText(proposal.title || proposal.id,4000),cells:Object.fromEntries(active.map(col=>[col.id,items.filter(x=>x.c.column===col.id).map(x=>x.c)]))});}
    const unknown=tasks.filter(x=>!x.blockers_known || x.blockers_incomplete).length, withWarnings=cards.filter(c=>c.warnings.some(w=>!['blockers-unknown','operations-unknown'].includes(w.type))).length;
    const component=(key)=>view.components && view.components[key];
    const zones=[
      {id:'attention',label:'Requiere atención',error:component('operations') && component('operations').status!=='ok',last:component('operations') && component('operations').last_ok_at,items:(view.operations || []).map(op=>({title:`${operationLabels[op.kind] || 'Operación'} · ${formatAge(ageSeconds(op,nowMs))}`,body:full([op.line,op.task && op.task.key,op.reason,op.kind==='running'?'La antigüedad no prueba que el proceso siga vivo ni que haya terminado.':''].filter(Boolean).join('\n')),stale:!!op.stale,readAt:op.read_at,baseAge:op.age_s_at_read,ageLabel:operationLabels[op.kind] || 'Operación'}))},
      {id:'proposals',label:'Proposals con error',error:component('proposals') && component('proposals').status!=='ok',last:component('proposals') && component('proposals').last_ok_at,items:unreadable.map(p=>({title:short(`${p.id} · ${p.title || 'proposal ilegible'}`),body:full(`Proposal ilegible\n${p.id}\n${p.error && p.error.message || 'Error desconocido'}${p.error && p.error.scope ? '\n'+p.error.scope : ''}`),stale:!!p.stale}))},
      {id:'opening',label:'Proposals en apertura',error:component('drafts') && component('drafts').status!=='ok',last:component('drafts') && component('drafts').last_ok_at,items:(view.opening || []).map(x=>({title:safeText(x.title || x.ref,300),body:full(`${x.status==='error'?'Borrador ilegible\n':''}${x.ref}\n${x.updated_at || 'Fecha desconocida'} (fecha del fichero)`),stale:!!x.stale}))},
      {id:'findings',label:'Hallazgos globales',error:component('findings') && component('findings').status!=='ok',last:component('findings') && component('findings').last_ok_at,items:(view.findings || []).filter(x=>!represented.has(x.id)).map(x=>({title:short(`${x.id} · ${x.summary}`),body:full(`${x.proposal} · ${x.repo}/${x.task} · ${x.phase || 'sin fase'}\n${x.blocking?'Bloqueante':'No bloqueante'}\n${x.summary}`),stale:!!x.stale}))},
      {id:'sprints',label:'Resumen de sprints',error:component('sprints') && component('sprints').status!=='ok',last:component('sprints') && component('sprints').last_ok_at,items:proposals.flatMap(p=>(p.sprints || []).map(s=>({title:short(`${p.id} · ${s.implicit?'Sprint único (implícito)':s.id}`),body:full(`${s.integrated == null?'?':s.integrated}/${s.total} integradas · Listo para probar: ${s.ready_to_test == null?'desconocido':s.ready_to_test?'sí':'no'}${s.note?'\n'+s.note:''}`)})))}
    ];
    const banners=extras.length?[`Repositorios fuera del manifiesto: ${extras.map(x=>safeText(x,100)).join(', ')}`]:[];
    if (payload.status && payload.status.overall==='failed')banners.push(`Mostrando datos conservados de la última lectura correcta (${status.read})`);
    const taskStatus=component('tasks');
    const taskCount=unknownTasks ? 'Tareas desconocidas' : `${tasks.length} tareas${taskStatus && taskStatus.status!=='ok'?' conservadas':''}${unreadable.length?` · proposals ilegibles: ${unreadable.length}`:''}`;
    const tasksUnknown=unknownTasks;
    const ops=view.operations || [], opCounts=Object.entries(operationLabels).map(([kind,label])=>`${label}: ${ops.filter(x=>x.kind===kind).length}`).join(', ');
    const sprints=proposals.flatMap(p=>p.sprints || []), sprintCounts=[true,false,null].map(value=>sprints.filter(s=>value===null?s.ready_to_test==null:s.ready_to_test===value).length);
    const operationsSummary=component('operations') && component('operations').status!=='ok' ? 'Operaciones: lectura incompleta' : opCounts;
    const sprintSummary=(component('sprints') && component('sprints').status!=='ok' ? 'Sprints: lectura incompleta' : `Sprints listos: ${sprintCounts[0]}, no listos: ${sprintCounts[1]}, desconocidos: ${sprintCounts[2]}`)+(unreadable.length?` · sprints de proposals ilegibles: desconocidos (${unreadable.length})`:'');
    const taskSummary=tasksUnknown?'Avisos, bloqueos y estados desconocidos':`${withWarnings} con avisos · bloqueos desconocidos: ${unknown} · estado desconocido: ${other}`;
    return {status,empty:false,columns:active,lanes,zones,banners,summary:`${taskCount} · ${taskSummary} · ${operationsSummary} · ${sprintSummary}`,product:safeText(view.product.name,200),harness:safeText(view.harness && view.harness.commit ? view.harness.commit.slice(0,12) + (view.harness.local_changes?' (cambios locales)':'') : 'desconocido',60),report:payload.report || null};
  }
  const api={safeText,short,full,ageSeconds,formatAge,columnOf,cardOf,buildBoard,describeStatus,cycleError};
  if (typeof module !== 'undefined' && module.exports) module.exports=api;
  scope.DsddModel=api;
})(globalThis);
