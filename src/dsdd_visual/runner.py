"""Run snapshot with a hard process-group deadline and bounded output."""
from dataclasses import dataclass
import json,math,os,selectors,signal,subprocess,time
from pathlib import Path

@dataclass(frozen=True)
class Result:
    data: dict | None
    code: str | None
    exit_code: int | None
    transient: bool
    command: list
    stdout: str = ''
    stderr: str = ''

def timeout_for(interval):return min(600,max(30,3*interval))
def budget_for(interval):return max(1,math.floor(.8*timeout_for(interval)))

def run_snapshot(dsdd,root,state_dir,interval,*,executable='uv',timeout=None,output_limit=16*1024*1024,stderr_limit=65536,cancel_event=None):
    duration=timeout_for(interval) if timeout is None else timeout;budget=budget_for(interval)
    command=[str(executable),'run','--script',str(Path(dsdd)/'scripts/workflow.py')]
    if root is not None:command+=['--root',str(root)]
    if state_dir is not None:command+=['--state-dir',str(state_dir)]
    command+=['--json','snapshot','--budget',str(budget)]
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','DSDD_ROOT':str(dsdd)}
    if state_dir is not None:env['DSDD_STATE_DIR']=str(state_dir)
    try:proc=subprocess.Popen(command,cwd=str(root) if root else None,env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    except OSError as exc:return Result(None,'runner-unavailable',None,True,command,stderr=str(exc))
    sel=selectors.DefaultSelector();heads=bytearray();err=bytearray();truncated=False;failure=None;deadline=time.monotonic()+duration
    for stream,name in ((proc.stdout,'stdout'),(proc.stderr,'stderr')):os.set_blocking(stream.fileno(),False);sel.register(stream,selectors.EVENT_READ,name)
    def kill_group():
        try:os.killpg(proc.pid,signal.SIGTERM)
        except ProcessLookupError:pass
        try:proc.wait(timeout=2)
        except subprocess.TimeoutExpired:pass
        try:os.killpg(proc.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        proc.wait()
    try:
        while sel.get_map():
            if cancel_event is not None and cancel_event.is_set():failure='cancelled';break
            left=deadline-time.monotonic()
            if left<=0:failure='visor-timeout';break
            for key,_ in sel.select(min(left,.2)):
                try:chunk=os.read(key.fileobj.fileno(),65536)
                except BlockingIOError:continue
                if not chunk:sel.unregister(key.fileobj);key.fileobj.close();continue
                if key.data=='stdout':
                    heads.extend(chunk)
                    if len(heads)>output_limit:failure='output-too-large';break
                else:
                    err.extend(chunk)
                    if len(err)>stderr_limit:
                        half=stderr_limit//2;err[:]=err[:half]+err[-half:];truncated=True
            if failure:break
        if failure:kill_group()
        else:
            try:proc.wait(timeout=max(0,deadline-time.monotonic()))
            except subprocess.TimeoutExpired:failure='visor-timeout';kill_group()
    finally:
        for key in list(sel.get_map().values()):
            sel.unregister(key.fileobj);key.fileobj.close()
        sel.close()
        if proc.poll() is None:kill_group()
    stdout=heads[:output_limit].decode(errors='replace');stderr=err.decode(errors='replace')+('\n[stderr truncado]' if truncated else '')
    if failure:return Result(None,failure,proc.returncode,True,command,'',stderr)
    try:data=json.loads(stdout)
    except (ValueError,TypeError):return Result(None,'json-invalid',proc.returncode,True,command,stdout[:4096],stderr)
    if proc.returncode==0:
        if not isinstance(data,dict) or 'error' in data:return Result(None,'contract-invalid',0,False,command,stdout[:4096],stderr)
        return Result(data,None,0,False,command,'',stderr)
    if proc.returncode==5 and isinstance(data,dict) and data.get('code')=='cycle-timeout':return Result(None,'cycle-timeout',5,True,command,stdout[:4096],stderr)
    if proc.returncode in (2,3,4):return Result(None,'harness-failed',proc.returncode,False,command,stdout[:4096],stderr)
    return Result(None,'harness-failed',proc.returncode,False,command,stdout[:4096],stderr)
