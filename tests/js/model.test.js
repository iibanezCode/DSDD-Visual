'use strict';
const {test}=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');
const M=require('../../src/dsdd_visual/static/model.js');
const cases=JSON.parse(fs.readFileSync(process.env.DSDD_CASES,'utf8'));const now=Date.parse('2026-01-01T00:01:00Z');
const copy=x=>JSON.parse(JSON.stringify(x));
const declared=[];
function reg(name,fn){declared.push(name);test(name,fn);}
function firstTask(){return copy(cases.implicit.view.tasks[0]);}
function emptyView(extra){return Object.assign({tasks:[],findings:[],operations:[],opening:[],proposals:[],product:{repos:[]},components:{}},extra||{});}
reg('T200: siete columnas, planning con draft y estado crudo; lanes por manifiesto y repo ausente al final',()=>{
 let x=copy(cases.implicit),t=x.view.tasks[0];t.state='draft';let b=M.buildBoard(x,now);
 assert.equal(b.columns.length,7);assert.equal(M.columnOf('draft'),'planning');
 let card=b.lanes.flatMap(l=>Object.values(l.cells).flat()).find(c=>c.key===t.key);assert.ok(card);
 assert.equal(card.column,'planning');assert.equal(card.state,'draft');
 let y=copy(cases.implicit),z=copy(y.view.tasks[0]);z.key+='-new';z.repo='zzz';y.view.tasks.push(z);const b2=M.buildBoard(y,now);
 assert.deepEqual([...new Set(b2.lanes.map(l=>l.repo))],['server','client','zzz']);assert.equal(b2.lanes.at(-1).repo,'zzz');assert.match(b2.banners[0],/zzz/);
});
reg('T201: estado null o fuera de enum va a Otros, columna solo si hay alguno y sin sobrescribir',()=>{
 let base=M.buildBoard(copy(cases.implicit),now);assert.equal(base.columns.length,7);assert.ok(!base.columns.some(c=>c.id==='other'));
 let x=copy(cases.implicit),task=copy(x.view.tasks[0]);task.key+='-other';task.state='mystery';x.view.tasks.push(task);let b=M.buildBoard(x,now);
 assert.equal(b.columns.length,8);assert.equal(b.columns.at(-1).id,'other');assert.equal(M.columnOf(null),'other');
 assert.equal(task.state,'mystery');assert.equal(x.view.tasks[0].state,'pending');
 let card=b.lanes.flatMap(l=>Object.values(l.cells).flat()).find(c=>c.key===task.key);assert.ok(card);assert.equal(card.state,'mystery');
});
reg('T202: dependencia con estado vivo y sin estado inventado si falta',()=>{
 let t=firstTask(),dep=copy(t);dep.id='T99';dep.key=dep.proposal+'/T99/'+dep.repo;dep.state='planned';t.blockers=[{kind:'dependency',ref:'T99',message:'need',short:'need'}];let view={tasks:[t,dep],findings:[],operations:[]};let c=M.cardOf(t,{view,nowMs:now});assert.match(c.warnings[0].short,/T99 · planned/);view.tasks.pop();c=M.cardOf(t,{view,nowMs:now});assert.doesNotMatch(c.warnings[0].short,/planned/);
});
reg('T203: bloqueo finding con ref y kind desconocido o ausente como Sin clasificar',()=>{
 let t=firstTask();t.blockers=[{kind:'finding',ref:'F1',message:'F1: bad'},{kind:'new-kind',message:'new'},{message:'sin kind'}];
 let c=M.cardOf(t,{view:emptyView(),nowMs:now});
 assert.deepEqual(c.warnings.map(w=>w.type),['blocker-finding','blocker-unclassified','blocker-unclassified']);
 assert.match(c.warnings[0].short,/F1: bad/);assert.match(c.warnings[1].short,/sin clasificar/i);assert.match(c.warnings[2].short,/sin clasificar/i);
});
reg('T204: blockers incompletos o null dan Bloqueos desconocidos y listan los parciales',()=>{
 let t=firstTask();t.blockers=[{kind:'finding',ref:'F1',message:'F1: bad'}, {kind:'new-kind',message:'new'}];t.blockers_known=false;t.blockers_incomplete=true;let c=M.cardOf(t,{view:{tasks:[t],findings:[],operations:[]},nowMs:now});assert.deepEqual(c.warnings.map(x=>x.type),['blocker-finding','blocker-unclassified','blockers-unknown']);
 let n=firstTask();n.blockers=null;n.blockers_known=false;n.blockers_incomplete=false;assert.deepEqual(M.cardOf(n,{view:emptyView(),nowMs:now}).warnings.map(x=>x.type),['blockers-unknown']);
});
reg('T205: pregunta viva y rótulos de role/blocked/interrupted/running; no asociada solo en zona',()=>{
 let t=firstTask();t.operations=['q','r','b','i','run'];
 const ops=[['q','question'],['r','role'],['b','blocked'],['i','interrupted'],['run','running'],['zz','question']].map(([id,kind])=>({id,kind,read_at:'2026-01-01T00:00:00Z',age_s_at_read:5}));
 const view=emptyView({tasks:[t],operations:ops});const c=M.cardOf(t,{view,nowMs:now});
 assert.deepEqual(c.warnings.map(w=>w.label),['Pregunta pendiente','Rol pendiente','Operación bloqueada','Interrumpida','En curso']);
 assert.equal(c.warnings[0].ageSeconds,65);assert.equal(c.warnings.length,5);
 let zone=M.buildBoard({status:{overall:'ok'},view},now).zones.find(z=>z.id==='attention');assert.equal(zone.items.length,6);
});
reg('T206: operaciones de 5 s y 5 h, misma clase y orden, sin obsolescencia; running con nota D9',()=>{
 let t=firstTask();t.operations=['one','two'];let ops=[{id:'one',kind:'question',read_at:'2026-01-01T00:00:00Z',age_s_at_read:5},{id:'two',kind:'question',read_at:'2026-01-01T00:00:00Z',age_s_at_read:18000}];let c=M.cardOf(t,{view:{tasks:[t],findings:[],operations:ops},nowMs:now});assert.deepEqual(c.warnings.map(x=>x.type),['question','question']);assert.equal(c.warnings[0].ageSeconds,65);assert.equal(c.warnings[1].ageSeconds,18060);assert.deepEqual(c.warnings.map(x=>x.stale),[false,false]);
 const view=emptyView({tasks:[t],operations:[{id:'one',kind:'running',read_at:'2026-01-01T00:00:00Z',age_s_at_read:18000}]});let zone=M.buildBoard({status:{overall:'ok'},view},now).zones.find(z=>z.id==='attention');assert.match(zone.items[0].body,/no prueba que el proceso siga vivo/);
});
reg('T207: hallazgo de fase acreditado en tarjeta y no acreditado en zona global',()=>{
 let x=copy(cases['f2-derived']);let f=x.view.findings[0];assert.ok(f);let task=x.view.tasks.find(t=>t.proposal===f.proposal && t.id===f.task && t.repo===f.repo);assert.ok(task);task.phase_findings=[f.id];f.affected=[{task:task.id,repo:task.repo,accredited:true,phase_accredited:true}];let b=M.buildBoard(x,now);assert.ok(b.lanes.flatMap(l=>Object.values(l.cells).flat()).some(c=>c.warnings.some(w=>w.type==='finding-phase')));f.affected[0].phase_accredited=false;b=M.buildBoard(x,now);assert.ok(b.zones.find(z=>z.id==='findings').items.some(z=>z.title.includes(f.id)));
});
reg('T207: task integrada o cancelada deja el hallazgo de fase solo en la zona global',()=>{
 let x=copy(cases['f2-derived']);let f=x.view.findings[0];let task=x.view.tasks.find(t=>t.proposal===f.proposal && t.id===f.task && t.repo===f.repo);task.phase_findings=[f.id];task.state='integrated';f.affected=[{task:task.id,repo:task.repo,accredited:true,phase_accredited:true}];let b=M.buildBoard(x,now);let card=b.lanes.flatMap(l=>Object.values(l.cells).flat()).find(c=>c.key===task.key);assert.ok(card);assert.ok(!card.warnings.some(w=>w.type==='finding-phase'));assert.ok(b.zones.find(z=>z.id==='findings').items.some(z=>z.title.includes(f.id)));
});
reg('T208: short recorta a 140 y primera línea; full acota a 4000 con recortado',()=>{
 assert.ok(Array.from(M.short('x'.repeat(100000))).length<=140);assert.equal(M.short('one\ntwo'),'one');let full=M.full('x'.repeat(100000));assert.ok(full.includes('[recortado]'));assert.ok(Array.from(full).length<=4000);
});
reg('T209: safeText limpia controles, bidi y ceros, y admite null, número y objeto',()=>{
 assert.equal(M.safeText('a\u202Eb\u2066c\u200Bd\u0000'),'abcd');assert.equal(M.safeText('a\u0085b'),'ab');assert.equal(M.safeText(null),'');assert.equal(M.safeText(3),'3');assert.equal(M.safeText({}),'[object Object]');let big=M.safeText('x'.repeat(1000000));assert.ok(Array.from(big).length<=4000);assert.ok(big.endsWith('…'));
});
reg('T210: sprints implícitos, integrated/ready nulos y note literal sin tocar otras proposals',()=>{
 let x=copy(cases.implicit);x.view.proposals[0].sprints[0]={id:'implicit',implicit:true,integrated:null,total:4,ready_to_test:null,note:'cancelada'};x.view.proposals.push({id:'beta',title:'Beta',sprints:[{id:'s2',implicit:false,integrated:4,total:4,ready_to_test:true,note:null}]});let items=M.buildBoard(x,now).zones.find(z=>z.id==='sprints').items;
 assert.equal(items[0].title,'alpha · Sprint único (implícito)');assert.match(items[0].body,/\?\/4 integradas/);assert.match(items[0].body,/Listo para probar: desconocido/);assert.match(items[0].body,/cancelada/);
 assert.equal(items[1].title,'beta · s2');assert.match(items[1].body,/4\/4 integradas/);assert.match(items[1].body,/Listo para probar: sí/);assert.doesNotMatch(items[1].body,/cancelada/);
});
reg('T211: fases ausentes, desconocidas y sin ready; current solo si viene',()=>{
 let t=firstTask(),view={tasks:[t],findings:[],operations:[]};t.plan_status='none';t.phases=null;t.phases_known=true;assert.equal(M.cardOf(t,{view,nowMs:now}).phasesText,null);t.plan_status='error';t.phases_known=false;assert.equal(M.cardOf(t,{view,nowMs:now}).phasesText,'Fases desconocidas');t.phases={completed:['one'],total:2,ready:null,ready_known:false,blocked_by_unknown:true,current:null};let card=M.cardOf(t,{view,nowMs:now});assert.equal(card.phasesText,'1/2 fases');assert.ok(!card.detail.some(x=>x.includes('Fases listas')));assert.ok(card.detail.includes('Bloqueos de fase desconocidos'));assert.ok(!card.detail.some(x=>x.includes('Fase actual')));t.phases.current='two';assert.ok(M.cardOf(t,{view,nowMs:now}).detail.includes('Fase actual: two'));
});
reg('T212: contadores solo con conocidos y desconocidos aparte',()=>{
 let x=copy(cases.implicit),t=x.view.tasks[0];t.operations=['run','ask'];x.view.operations=[{id:'run',kind:'running',read_at:'2026-01-01T00:00:00Z',age_s_at_read:5},{id:'ask',kind:'question',read_at:'2026-01-01T00:00:00Z',age_s_at_read:5}];t.blockers=[{kind:'dependency',ref:'T99'},{kind:'finding',ref:'F1',short:'texto'}];let c=M.cardOf(t,{view:x.view,nowMs:now});assert.deepEqual(c.warnings.slice(0,4).map(w=>w.type),['question','operation','blocker-finding','blocker-dependency']);assert.match(c.warnings[2].short,/F1: texto/);x.view.tasks=[];x.view.components.tasks.status='error';x.view.components.operations.status='error';x.view.components.sprints.status='error';let b=M.buildBoard(x,now);assert.match(b.summary,/Avisos, bloqueos y estados desconocidos/);assert.match(b.summary,/Operaciones: lectura incompleta/);assert.match(b.summary,/Sprints: lectura incompleta/);assert.doesNotMatch(b.summary,/bloqueos desconocidos: 0/);
 let y=copy(cases.implicit),u=y.view.tasks[0];u.blockers_known=false;let w=copy(u);w.key+='-x';w.state='mystery';y.view.tasks.push(w);assert.match(M.buildBoard(y,now).summary,/bloqueos desconocidos: 2 · estado desconocido: 1/);
});
reg('T213: componente en error avisa con last_ok_at y no finge zona conocida',()=>{
 let x=copy(cases.implicit);x.view.opening=[];x.view.components.drafts.status='error';let zone=M.buildBoard(x,now).zones.find(z=>z.id==='opening');assert.equal(zone.error,true);assert.equal(zone.items.length,0);assert.equal(zone.last,'2026-01-01T00:00:00+00:00');
 let y=copy(cases.implicit);y.view.components.findings.status='error';let fz=M.buildBoard(y,now).zones.find(z=>z.id==='findings');assert.equal(fz.error,true);assert.equal(fz.last,'2026-01-01T00:00:00+00:00');
 let z=copy(cases.implicit);z.view.components.operations.status='error';let az=M.buildBoard(z,now).zones.find(z=>z.id==='attention');assert.equal(az.error,true);assert.equal(az.last,'2026-01-01T00:00:00+00:00');
});
reg('T214: stale y stage_stale usan su read_at sin mezclarse con la edad de operaciones',()=>{
 let t=firstTask();t.stale=true;t.read_at='2026-01-01T00:00:00Z';t.operations_known=false;let c=M.cardOf(t,{view:{tasks:[t],findings:[],operations:[]},nowMs:now});assert.equal(c.staleAge,'hace 1 min');assert.ok(c.warnings.some(w=>w.type==='operations-unknown'));
 t.stage_stale=true;t.stage_read_at='2026-01-01T00:00:00Z';t.read_at='2025-12-31T23:00:00Z';t.operations=['o'];let ops=[{id:'o',kind:'role',read_at:'2026-01-01T00:00:00Z',age_s_at_read:5}];let c2=M.cardOf(t,{view:{tasks:[t],findings:[],operations:ops},nowMs:now});assert.equal(c2.stale,true);assert.equal(c2.staleReadAt,'2026-01-01T00:00:00Z');assert.equal(c2.staleAge,'hace 1 min');assert.equal(c2.warnings.find(w=>w.type==='operation').ageSeconds,65);
});
reg('T215: describeStatus cubre etiquetas, lectura, avisos y backoff',()=>{
 assert.equal(M.describeStatus({overall:'ok'},now).label,'Correcto');assert.equal(M.describeStatus({overall:'partial'},now).label,'Parcial');assert.equal(M.describeStatus({overall:'failed'},now).label,'Fallido');assert.equal(M.describeStatus({overall:'starting'},now).label,'Arrancando');
 assert.equal(M.describeStatus({last_complete_at:null},now).read,'aún ninguna');let read=M.describeStatus({last_complete_at:'2026-01-01T00:00:00Z'},now);assert.equal(read.read,'hace 1 min');assert.ok(read.clock);
 let inc=M.describeStatus({overall:'ok',possibly_inconsistent:true,notices:[{message:'compat-mismatch'},{message:'stale-units'},{message:'slow'}]},now);assert.deepEqual(inc.notices,['compat-mismatch','stale-units','slow','Posiblemente inconsistente']);
 let soft=M.describeStatus({overall:'failed',backoff_s:0},now).notices.join(' ');let hard=M.describeStatus({overall:'failed',backoff_s:30},now).notices.join(' ');assert.match(soft,/transitorio/);assert.match(hard,/Fallo persistente/);assert.match(hard,/30 s/);assert.notEqual(soft,hard);
});
reg('T216: cycleError distingue códigos, duración/exit y backoff 0 frente a >0',()=>{
 let x=copy(cases.implicit);x.status.overall='failed';x.status.last_cycle={ok:false,error_code:'visor-timeout',exit_code:null,duration_ms:30000};let b=M.buildBoard(x,now);assert.ok(b.lanes.length);assert.match(b.status.error,/plazo externo/);assert.match(b.banners[0],/datos conservados/);x.status.last_cycle.error_code='cycle-timeout';assert.match(M.cycleError(x.status),/plazo interno/);
 const codes=['visor-timeout','cycle-timeout','output-too-large','json-invalid','runner-unavailable','harness-failed','contract-invalid','schema-unsupported','contract-duplicate-key','scope-unavailable','product-identity-changed'];
 for(const code of codes){let msg=M.cycleError({last_cycle:{ok:false,error_code:code,duration_ms:1000,exit_code:2}});assert.ok(msg.length>0);assert.doesNotMatch(msg,/^Error:/);}
 let visor=M.cycleError({last_cycle:{ok:false,error_code:'visor-timeout',duration_ms:30000,exit_code:1}});assert.match(visor,/30\.0 s/);assert.match(visor,/exit 1/);assert.notEqual(visor,M.cycleError({last_cycle:{ok:false,error_code:'cycle-timeout',duration_ms:30000,exit_code:1}}));
 let unknown=M.cycleError({last_cycle:{ok:false,error_code:'raro',duration_ms:null,exit_code:null}});assert.match(unknown,/Error: raro/);assert.match(unknown,/duración desconocida/);assert.match(unknown,/exit desconocido/);assert.equal(M.cycleError({last_cycle:{ok:true}}),'');
 assert.match(M.describeStatus({overall:'failed',backoff_s:0},now).notices.join(' '),/transitorio/);assert.match(M.describeStatus({overall:'failed',backoff_s:5},now).notices.join(' '),/persistente/);
});
reg('T217: formatAge con límites y valores inválidos',()=>{
 assert.equal(M.formatAge(0),'hace 0 s');assert.equal(M.formatAge(59),'hace 59 s');assert.equal(M.formatAge(60),'hace 1 min');assert.equal(M.formatAge(3599),'hace 59 min');assert.equal(M.formatAge(3600),'hace 1 h 0 min');assert.equal(M.formatAge(90061),'hace 1 d 1 h');assert.equal(M.formatAge(NaN),'hace tiempo desconocido');assert.equal(M.formatAge(-1),'hace tiempo desconocido');assert.equal(M.ageSeconds({read_at:'bad'},now),null);
});
reg('T218: view null es explícita',()=>{
 assert.equal(M.buildBoard({status:{overall:'starting'},view:null},now).summary,'Sin datos todavía');
});
reg('T219: mismo id en proposals distintas no se mezcla ni resuelve mal la dependencia',()=>{
 let a=firstTask();a.key='alpha/T01/server';a.proposal='alpha';a.id='T01';a.repo='server';a.state='planned';a.blockers=[{kind:'dependency',ref:'T01',message:'need'}];let b=copy(a);b.key='beta/T01/server';b.proposal='beta';b.state='implementing';b.blockers=[];let view={tasks:[a,b],findings:[],operations:[],proposals:[{id:'alpha',title:'A'},{id:'beta',title:'B'}],product:{repos:['server']},components:{}};let board=M.buildBoard({status:{overall:'ok'},view},now);assert.equal(board.lanes.length,2);assert.deepEqual(board.lanes.map(l=>l.proposal),['alpha','beta']);assert.deepEqual(board.lanes.map(l=>Object.values(l.cells).flat().map(c=>c.state)),[['planned'],['implementing']]);let alpha=Object.values(board.lanes[0].cells).flat()[0];assert.match(alpha.warnings[0].short,/T01 · planned/);assert.deepEqual(Object.values(board.lanes[1].cells).flat()[0].warnings,[]);
 let r=copy(a);r.key='alpha/T01/client';r.repo='client';r.state='implemented';r.blockers=[];let view2={tasks:[a,r],findings:[],operations:[],proposals:[{id:'alpha',title:'A'}],product:{repos:['server','client']},components:{}};let board2=M.buildBoard({status:{overall:'ok'},view:view2},now);assert.deepEqual(board2.lanes.map(l=>l.repo),['server','client']);assert.deepEqual(board2.lanes.map(l=>Object.values(l.cells).flat().map(c=>c.state)),[['planned'],['implemented']]);assert.match(Object.values(board2.lanes[0].cells).flat()[0].warnings[0].short,/T01 · planned/);
});
const IDS=['T200','T201','T202','T203','T204','T205','T206','T207','T208','T209','T210','T211','T212','T213','T214','T215','T216','T217','T218','T219'];
reg('T2xx-ids: todos los IDs cubiertos aparecen en algún título declarado',()=>{
 for(const id of IDS)assert.ok(declared.some(n=>n.startsWith(id+':')),`falta ${id}`);
});
reg('H-01: una proposal ilegible aparece en su zona y las tareas se cuentan como desconocidas',()=>{const b=M.buildBoard(cases['unreadable-proposal'],now),zone=b.zones.find(z=>z.id==='proposals');assert.ok(zone);assert.equal(zone.items.length,1);assert.match(zone.items[0].title,/alpha/);assert.match(zone.items[0].body,/Proposal ilegible/);assert.match(b.summary,/Tareas desconocidas/);assert.ok(b.columns.every(c=>c.count===null));});
reg('F6-H-01: con tareas desconocidas las cabeceras no muestran cero',()=>{let x=copy(cases.implicit);x.view.tasks=[];x.view.components.tasks.status='error';const b=M.buildBoard(x,now);assert.match(b.summary,/Tareas desconocidas/);assert.ok(b.columns.length>0&&b.columns.every(c=>c.count===null));});
reg('H-01: con tareas conocidas las cabeceras cuentan y sin proposals ilegibles no hay avisos de error',()=>{const b=M.buildBoard(cases.implicit,now),zone=b.zones.find(z=>z.id==='proposals');assert.equal(zone.items.length,0);assert.ok(b.columns.every(c=>Number.isInteger(c.count)));});
reg('F.3: el informe del primer ciclo llega al modelo aunque no haya vista',()=>{const b=M.buildBoard({status:{overall:'failed'},view:null,report:{kind:'harness-failed',markdown:'informe'}},now);assert.equal(b.empty,true);assert.equal(b.report.markdown,'informe');assert.equal(M.buildBoard({status:{overall:'starting'},view:null},now).report,null);});
reg('F.5: una proposal antes legible y ahora con error aparece en su zona con el motivo',()=>{let x=copy(cases.implicit);const p=x.view.proposals[0];p.status='error';p.stale=true;p.error={message:'base sin fijar',scope:'proposal/'+p.id};const b=M.buildBoard(x,now),zone=b.zones.find(z=>z.id==='proposals');assert.equal(zone.items.length,1);assert.match(zone.items[0].body,/base sin fijar/);assert.match(b.summary,/proposals ilegibles: 1/);assert.match(b.summary,/sprints de proposals ilegibles: desconocidos \(1\)/);assert.ok(b.columns.every(c=>Number.isInteger(c.count)));});

