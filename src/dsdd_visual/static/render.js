/* Rendering uses DOM nodes and text only. */
(function (scope) {
  'use strict';
  const M=scope.DsddModel;
  const icons={'finding-phase':'◆','question':'?','operation':'●','blocker-finding':'!','blocker-dependency':'↳','blocker-unclassified':'!','blockers-unknown':'?','operations-unknown':'?'};
  function node(tag, className, text) {
    const item=document.createElement(tag);if(className)item.className=className;if(text !== undefined)item.textContent=String(text);return item;
  }
  function text(parent,tag,className,value) {const item=node(tag,className,value);parent.append(item);return item;}
  function ageNode(element, readAt, baseAge, label) {
    if (!readAt) return;
    element.dataset.ageRead=readAt;element.dataset.ageBase=baseAge == null ? '' : String(baseAge);element.dataset.ageLabel=label || '';
  }
  function restoreState(board) {
    const all=[...document.querySelectorAll('details[data-key]')], known=new Set(all.map(x=>x.dataset.key));
    const open=new Set(all.filter(x=>x.open).map(x=>x.dataset.key));
    const focus=document.activeElement && document.activeElement.dataset ? document.activeElement.dataset.key : null;
    return {open,known,focus,left:board.scrollLeft,top:board.scrollTop};
  }
  function restoreAfter(state,board) {
    for (const item of document.querySelectorAll('details[data-key]')) if(state.known.has(item.dataset.key))item.open=state.open.has(item.dataset.key);
    board.scrollLeft=state.left;board.scrollTop=state.top;
    if(state.focus)for(const item of document.querySelectorAll('[data-key]'))if(item.dataset.key===state.focus){item.focus({preventScroll:true});break;}
  }
  function render(payload, nowMs) {
    const model=M.buildBoard(payload,nowMs), board=document.getElementById('board'), saved=restoreState(board);
    document.title=`${model.status.label} · ${model.product || 'DSDD'} — DSDD Visual`;
    const pill=document.getElementById('status-pill');pill.textContent=model.status.label;pill.className=`status-pill status-pill--${M.safeText(payload.status && payload.status.overall || 'starting',30)}`;
    document.getElementById('product-name').textContent=model.product || 'Producto desconocido';
    document.getElementById('harness-info').textContent=`Harness ${model.harness || 'desconocido'}`;
    const line=document.getElementById('status-line');const prefix=`Última lectura completa: ${model.status.clock ? model.status.clock+' · ' : ''}`;line.textContent=prefix+model.status.read;
    if(payload.status && payload.status.last_complete_at)ageNode(line,payload.status.last_complete_at,0,prefix);else delete line.dataset.ageRead;
    const banners=document.getElementById('banners');banners.replaceChildren();
    for(const message of [...model.banners,...model.status.notices])text(banners,'p','banner',message);
    document.getElementById('summary').textContent=model.summary;
    const zones=document.getElementById('zones');zones.replaceChildren();
    for(const zone of model.zones){
      const details=node('details','zone');details.dataset.key=`zone:${zone.id}`;details.open=zone.id==='attention' && zone.items.length>0;
      text(details,'summary','',`${zone.label} · ${zone.error?'?':zone.items.length}`);const body=node('div','zone-body');
      if(zone.error)text(body,'p','banner',`Lista posiblemente incompleta; última lectura correcta ${zone.last ? M.formatAge(M.ageSeconds({read_at:zone.last},nowMs)) : 'desconocida'}.`);
      if(!zone.error && !zone.items.length)text(body,'p','secondary','Sin elementos');
      for(const entry of zone.items){const item=node('details','zone-item');const title=text(item,'summary','',entry.title);if(entry.readAt)ageNode(title,entry.readAt,entry.baseAge,`${entry.ageLabel} · `);text(item,'p','',entry.body || '');if(entry.stale)text(item,'p','secondary','Dato anterior');body.append(item);}
      details.append(body);zones.append(details);
    }
    board.replaceChildren();
    if(model.empty){text(board,'p','empty','Sin datos todavía');}
    else {
      const table=node('table');text(table,'caption','','Tareas por repositorio, propuesta y etapa');const head=node('thead'),header=node('tr');const corner=text(header,'th','','Repositorio / proposal');corner.scope='col';
      for(const column of model.columns){const th=text(header,'th','',`${column.label} · ${column.count===null?'?':column.count}`);th.scope='col';}head.append(header);table.append(head);
      const body=node('tbody');
      for(const lane of model.lanes){const tr=node('tr'),label=node('th');label.scope='row';text(label,'strong','',lane.repo);const description=node('details');description.dataset.key=`lane:${lane.repo}/${lane.proposal}`;text(description,'summary','lane-title',`${lane.proposal} · ${lane.title}`);text(description,'p','card-detail',lane.title);label.append(description);tr.append(label);
        for(const column of model.columns){const td=node('td'),list=node('ul','card-list');
          for(const card of lane.cells[column.id]){const li=node('li',card.stale?'card card--stale':'card'),details=node('details');details.dataset.key=`task:${card.key}`;const summary=node('summary');summary.dataset.key=`focus:${card.key}`;text(summary,'span','card-id',card.id);text(summary,'span','card-title',card.title);text(summary,'span','card-meta',card.state);if(card.sprintLabel)text(summary,'span','card-meta card-meta--secondary',` · ${card.sprintLabel}`);if(card.phasesText)text(summary,'span','card-meta card-meta--secondary',` · ${card.phasesText}`);details.append(summary);
            for(const line of card.detail)text(details,'p','card-detail',line);for(const warning of card.warnings)if(warning.full)text(details,'p','card-detail',`${warning.label}: ${warning.full}`);li.append(details);
            if(card.stale){const stale=text(li,'p','card-meta',`Dato anterior · ${card.staleAge}`);ageNode(stale,card.staleReadAt,0,'Dato anterior · ');}
            for(const warning of card.warnings){const alert=node('p',`warning aviso--${warning.type}`);const label=`${icons[warning.type] || '•'} ${warning.short}`;alert.textContent=label;if(warning.readAt)ageNode(alert,warning.readAt,warning.baseAge,`${icons[warning.type] || '•'} ${warning.label} · `);li.append(alert);}
            list.append(li);
          }td.append(list);tr.append(td);
        }body.append(tr);
      }table.append(body);board.append(table);
    }
    const report=document.getElementById('diagnostics');report.hidden=!model.report;document.getElementById('report').textContent=model.report ? M.safeText(model.report.markdown,30000) : '';
    restoreAfter(saved,board);return model;
  }
  function updateAges(nowMs) {
    for(const item of document.querySelectorAll('[data-age-read]')){
      const age=M.ageSeconds({read_at:item.dataset.ageRead,age_s_at_read:item.dataset.ageBase===''?null:Number(item.dataset.ageBase)},nowMs);item.textContent=(item.dataset.ageLabel || '')+M.formatAge(age);
    }
  }
  scope.DsddRender={render,updateAges};
})(globalThis);
