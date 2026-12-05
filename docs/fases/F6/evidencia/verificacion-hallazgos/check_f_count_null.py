#!/usr/bin/env python3
"""F: render real de columnas con count:null (incluida «Otros») sin romper el tablero."""
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
from dsdd_visual.server import Server  # noqa: E402
from support.view_cases import cases  # noqa: E402

ORCA = "/Applications/Orca.app/Contents/Resources/bin/orca"
WORKTREE = "folder:9f97826c-1723-454a-bcb6-34af1727c571"
EXPR = """(()=>{const M=DsddModel,R=DsddRender,orig=M.buildBoard,errors=[];
 window.addEventListener('error',e=>errors.push(String(e.message)),{once:true});
 M.buildBoard=()=>({status:{label:'Correcto',read:'x',clock:null,notices:[],error:''},empty:false,
  columns:[{id:'pending',label:'Pendiente',count:null},{id:'other',label:'Otros (estado desconocido)',count:null}],
  lanes:[],zones:[],summary:'x',banners:[],product:'p',harness:'h',report:null});
 R.render({status:{overall:'ok'},view:{},generation:1},Date.now());
 const headers=[...document.querySelectorAll('#board thead th')].map(e=>e.textContent);
 M.buildBoard=orig;
 return JSON.stringify({headers,errors});})()"""


def orca(*args):
    proc = subprocess.run([ORCA, *args, "--json"], text=True, capture_output=True, timeout=60)
    if proc.returncode:
        raise RuntimeError(proc.stderr or proc.stdout)
    result = json.loads(proc.stdout)
    if result.get("ok") is False:
        raise RuntimeError(str(result))
    return result


class Cycle:
    def __init__(self):
        self.payload = cases()["implicit"]

    def current(self):
        return json.dumps(self.payload).encode()

    def refresh(self):
        return {"accepted": True}


def main():
    cycle = Cycle()
    server = Server(0, cycle)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    page = None
    result = {}
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        page = orca("tab", "create", "--url", url, "--worktree", WORKTREE)["result"]["browserPageId"]
        time.sleep(2)
        result = json.loads(orca("eval", "--page", page, "--expect-url", url, "--expression", EXPR)["result"]["result"])
        result["console_errors"] = [e for e in orca("console", "--page", page, "--limit", "100")["result"]["entries"] if e.get("level") == "error"]
        shot = orca("screenshot", "--page", page)
        shutil.copyfile(shot["result"]["path"], OUT / "f-count-null.png")
    finally:
        if page:
            try:
                orca("tab", "close", "--page", page)
            except Exception as exc:
                result["close_error"] = str(exc)
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
    result["pass"] = (result.get("headers") == ["Repositorio / proposal", "Pendiente · ?", "Otros (estado desconocido) · ?"]
                      and not result.get("errors") and not result.get("console_errors"))
    (OUT / "f-count-null.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
