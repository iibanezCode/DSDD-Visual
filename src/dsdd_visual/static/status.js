(function () {
  'use strict';
  const POLL_MS=3000, FETCH_TIMEOUT_MS=8000, AGE_TICK_MS=1000, SELECTION_DEFER_MAX_MS=30000;
  let last=null, generation=null, failures=0, lastReceived=null, active=false, deferredAt=null, lastAnnounced='';
  const connection=document.getElementById('connection'), live=document.getElementById('live-status'), refresh=document.getElementById('refresh');
  async function get(path) {
    const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),FETCH_TIMEOUT_MS);
    try {const response=await fetch(path,{cache:'no-store',signal:controller.signal});if(!response.ok){const error=new Error(`HTTP ${response.status}`);error.status=response.status;throw error;}return await response.json();}
    finally {clearTimeout(timer);}
  }
  function hasSelection() {
    const selection=window.getSelection(),app=document.getElementById('app');
    return !!selection && !selection.isCollapsed && selection.anchorNode && app.contains(selection.anchorNode);
  }
  function show(payload,force) {
    if(!force && generation===payload.generation)return;
    const now=Date.now();
    if(hasSelection()){
      if(deferredAt===null)deferredAt=now;
      if(now-deferredAt<SELECTION_DEFER_MAX_MS)return;
    }
    deferredAt=null;const model=window.DsddRender.render(payload,now);generation=payload.generation;
    const announcement=`${model.status.label}${model.status.error ? ': '+model.status.error : ''}`;
    if(announcement!==lastAnnounced){live.textContent=announcement;lastAnnounced=announcement;}
  }
  async function poll(force=false) {
    if(active)return;active=true;
    try {const payload=await get('/api/snapshot');last=payload;lastReceived=Date.now();failures=0;connection.hidden=true;show(payload,force);refresh.disabled=!!(payload.status && payload.status.cycle_running);}
    catch(error){failures++;if(failures>=2){connection.hidden=false;connection.textContent=error.status===403?'El servicio solo acepta 127.0.0.1 o localhost con el puerto correcto.':`Sin conexión con el servicio local — último dato recibido ${lastReceived ? window.DsddModel.formatAge(Math.floor((Date.now()-lastReceived)/1000)) : 'hace tiempo desconocido'}`;}}
    finally {active=false;}
  }
  refresh.addEventListener('click',async()=>{
    refresh.disabled=true;const old=generation;
    try {const result=await get('/api/refresh');if(!result.accepted){live.textContent=result.reason==='running'?'Ya hay un ciclo en curso':'Espera un momento';return;}live.textContent='Actualización solicitada';const end=Date.now()+15000;while(Date.now()<end && generation===old){await new Promise(resolve=>setTimeout(resolve,500));await poll();}}
    catch(error){live.textContent='No se pudo solicitar la actualización';}
    finally {refresh.disabled=!!(last && last.status && last.status.cycle_running);}
  });
  document.getElementById('copy-report').addEventListener('click',async()=>{const result=document.getElementById('copy-result');try{await navigator.clipboard.writeText(document.getElementById('report').textContent);result.textContent='Informe copiado';}catch(error){result.textContent='No se pudo copiar; selecciona el texto';}});
  document.getElementById('board').addEventListener('keydown',event=>{const movement={ArrowLeft:[-100,0],ArrowRight:[100,0],ArrowUp:[0,-100],ArrowDown:[0,100]}[event.key];if(event.target===event.currentTarget && movement){event.preventDefault();event.currentTarget.scrollBy(movement[0],movement[1]);}});
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)poll();});
  setInterval(()=>poll(),POLL_MS);setInterval(()=>{window.DsddRender.updateAges(Date.now());if(last && deferredAt!==null)show(last,false);},AGE_TICK_MS);poll();
})();
