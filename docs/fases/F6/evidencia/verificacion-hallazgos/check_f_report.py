#!/usr/bin/env python3
"""F: efecto colateral — un fallo del primer ciclo deja informe visible en la página."""
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
DSDD = Path("/Users/igoribanez/Documents/Personal/DSDD")
VERIF = Path("/private/tmp/dsdd-visual-verif")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos"
ORCA = "/Applications/Orca.app/Contents/Resources/bin/orca"
WORKTREE = "folder:9f97826c-1723-454a-bcb6-34af1727c571"
ENV = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src"), "DSDD_ROOT": str(DSDD),
       "UV_OFFLINE": "1", "UV_CACHE_DIR": "/private/tmp/dsdd-visual-f6/uv-cache",
       "TMPDIR": str(VERIF / "tmp"), "XDG_CONFIG_HOME": str(VERIF / "config")}


def orca(*args):
    proc = subprocess.run([ORCA, *args, "--json"], text=True, capture_output=True, timeout=60)
    if proc.returncode:
        raise RuntimeError(proc.stderr or proc.stdout)
    result = json.loads(proc.stdout)
    if result.get("ok") is False:
        raise RuntimeError(str(result))
    return result


def main():
    fixture = VERIF / "fixtures/broken"
    proc = subprocess.Popen([sys.executable, "-c", "from dsdd_visual.cli import main; raise SystemExit(main())",
                             "--dsdd", str(DSDD), "--state-dir", str(fixture / "state"), "--port", "0", "--interval", "2"],
                            cwd=str(fixture / "docs"), env={**os.environ, **ENV},
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    page = None
    result = {}
    try:
        url = proc.stdout.readline().strip()
        result["url"] = url
        with urllib.request.urlopen(url + "api/snapshot", timeout=5) as response:
            payload = json.load(response)
        result["api"] = {"overall": payload["status"]["overall"],
                         "report_kind": (payload.get("report") or {}).get("kind"),
                         "report_has_markdown": bool((payload.get("report") or {}).get("markdown")),
                         "view_is_null": payload.get("view") is None}
        created = orca("tab", "create", "--url", url, "--worktree", WORKTREE)
        page = created["result"]["browserPageId"]
        expression = """(()=>{const d=document.querySelector('#diagnostics');return {hidden:d.hidden,report:document.querySelector('#report').textContent,
            reportHead:document.querySelector('#report').textContent.split('\\n').slice(0,3),pill:document.querySelector('#status-pill').textContent,
            banners:document.querySelector('#banners').textContent,link:document.querySelector('#diagnostics > summary').textContent};})()"""
        end = time.time() + 30
        dom = None
        while time.time() < end:
            dom = json.loads(orca("eval", "--page", page, "--expect-url", url, "--expression", expression)["result"]["result"])
            if dom["pill"] == "Fallido" and not dom["hidden"]:
                break
            time.sleep(1)
        result["dom"] = dom
        result["console_errors"] = [e for e in orca("console", "--page", page, "--limit", "100")["result"]["entries"] if e.get("level") == "error"]
        screenshot = orca("screenshot", "--page", page)
        shutil.copyfile(screenshot["result"]["path"], OUT / "f-informe-primer-fallo.png")
        result["pass"] = (dom["pill"] == "Fallido" and not dom["hidden"]
                          and "Diagnóstico de DSDD Visual" in dom["report"]
                          and "Fallo persistente" in dom["banners"] and not result["console_errors"])
    finally:
        if page:
            try:
                orca("tab", "close", "--page", page)
            except Exception as exc:
                result["close_error"] = str(exc)
        proc.terminate()
        try:
            _, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            _, err = proc.communicate()
        result["stderr_tail"] = err[-1500:]
    (OUT / "f-informe.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"pass": result.get("pass"), "pill": (result.get("dom") or {}).get("pill"),
                      "hidden": (result.get("dom") or {}).get("hidden"),
                      "banners": (result.get("dom") or {}).get("banners")}, ensure_ascii=False, indent=2))
    return 0 if result.get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
