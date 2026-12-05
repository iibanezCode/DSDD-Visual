"""Single-flight polling and immutable JSON publication."""
from datetime import datetime,timezone
import copy,json,threading,time
from .contract import ContractError,validate
from .merge import merge
from .report import report
from .runner import Result,run_snapshot

def utc():return datetime.now(timezone.utc).isoformat()
class Cycle:
    def __init__(self,config,runner=run_snapshot,clock=time.monotonic,pin=None):
        self.config=config;self.runner=runner;self.clock=clock;self.pin=pin;self.lock=threading.Lock();self.mutex=threading.Lock();self.wake=threading.Event();self.stop_event=threading.Event();self.thread=None;self.view=None;self.generation=0;self.last_refresh=float('-inf');self.last_start=self.clock();self.backoff=0;self.failures=0;self.state={'overall':'starting','last_complete_at':None,'last_cycle':None,'cycle_running':False,'slow':False,'interval_s':config.interval,'backoff_s':0,'possibly_inconsistent':False,'notices':[]};self.diagnostic=None;self.published=b'{}';self.last_result=None;self._publish()
    def _publish(self):
        body={'generation':self.generation,'published_at':utc(),'status':self.state,'view':self.view,'report':self.diagnostic};self.published=json.dumps(body,ensure_ascii=False).encode()
    def current(self):
        with self.mutex:return self.published
    def refresh(self):
        with self.mutex:
            if self.state['cycle_running']:return {'accepted':False,'reason':'running'}
            at=self.clock()
            if at-self.last_refresh<1:return {'accepted':False,'reason':'too-soon'}
            self.last_refresh=at;self.wake.set();return {'accepted':True}
    def run_once(self):
        if not self.lock.acquire(False):return False
        start=self.clock();self.last_start=start;started=utc()
        with self.mutex:self.state['cycle_running']=True;self._publish()
        try:
            try:r=self.runner(self.config.dsdd,self.config.root,self.config.state_dir,self.config.interval,cancel_event=self.stop_event)
            except Exception as exc:r=Result(None,'runner-unavailable',None,True,[],stderr=str(exc))
            try:
                if r.code is None:
                    validate(r.data);new=merge(self.view,r.data);self.view=new;self.failures=0;self.backoff=0;self.diagnostic=None
                    notices=[];commit=r.data.get('harness',{}).get('commit')
                    if self.pin and commit and commit!=self.pin:notices.append({'code':'compat-mismatch','message':'El harness difiere del contrato fijado.'})
                    stale=any(x.get('stale') or x.get('stage_stale') for name in ('proposals','tasks','findings','operations','opening') for x in new[name])
                    if stale:notices.append({'code':'stale-units','message':'Hay datos anteriores conservados.'})
                    if any(x['status']=='error' for x in new['proposals']):notices.append({'code':'unreadable-proposals','message':'Hay proposals que no se pudieron leer.'})
                    unstable=not r.data['consistency']['stable'];unreadable=any(x['status']=='error' for x in new['proposals']);partial=unstable or stale or unreadable or any(c['status']!='ok' for c in r.data['components'].values());self.state.update(overall='partial' if partial else 'ok',last_complete_at=new['last_complete_at'],possibly_inconsistent=unstable,notices=notices);success=True
                else:success=False
            except ContractError as exc:
                if exc.code in ('scope-unavailable','product-identity-changed') and self.view is not None:
                    self.view=copy.deepcopy(self.view)
                    for collection in ('proposals','tasks','findings','operations','opening'):
                        for unit in self.view[collection]:unit['stale']=True;unit.setdefault('stale_since',utc())
                r=Result(None,exc.code,r.exit_code,False,r.command,r.stdout,exc.args[0]);success=False
            if not success:
                if not r.transient:self.failures+=1;self.backoff=max(self.config.interval,min(60,self.config.interval*2**min(self.failures-1,12)))
                else:self.backoff=0
                self.state['overall']='failed';self.diagnostic=report(self.config,r)
            self.last_result=r
            elapsed=self.clock()-start
            with self.mutex:
                self.state.update(last_cycle={'started_at':started,'duration_ms':int(elapsed*1000),'ok':success,'error_code':r.code,'exit_code':r.exit_code},cycle_running=False,slow=elapsed>self.config.interval,backoff_s=self.backoff)
                if self.state['slow']:self.state['notices']=[x for x in self.state['notices'] if x['code']!='slow']+[{'code':'slow','message':f'Ciclo lento ({elapsed:.1f} s).'}]
                self.generation+=1;self._publish()
            return success
        finally:self.lock.release()
    def _loop(self):
        while not self.stop_event.is_set():
            delay=self.backoff or self.config.interval
            self.wake.wait(max(0,self.last_start+delay-self.clock()));self.wake.clear()
            if not self.stop_event.is_set():self.run_once()
    def start(self):self.thread=threading.Thread(target=self._loop,name='dsdd-visual-cycle',daemon=True);self.thread.start()
    def stop(self):
        self.stop_event.set();self.wake.set()
        if self.thread:self.thread.join(timeout=5)
