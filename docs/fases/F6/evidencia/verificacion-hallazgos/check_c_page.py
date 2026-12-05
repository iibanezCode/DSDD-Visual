#!/usr/bin/env python3
"""C: H-01 y F6-H-01 en la página real con una proposal ilegible.

Dos escenarios sobre productos de fixture:
  C1: el visor arranca ya con la proposal alpha ilegible (sin datos anteriores).
  C2: arranca con una vista buena, luego la proposal se rompe (datos anteriores conservados).
"""
import json
import os
import re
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
ENV = {
    "PYTHONDONTWRITEBYTECODE": "1",
    "PYTHONPATH": str(ROOT / "src"),
    "DSDD_ROOT": str(DSDD),
    "UV_OFFLINE": "1",
    "UV_CACHE_DIR": "/private/tmp/dsdd-visual-f6/uv-cache",
    "TMPDIR": str(VERIF / "tmp"),
    "XDG_CONFIG_HOME": str(VERIF / "config"),
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_AUTHOR_NAME": "Fixture",
    "GIT_AUTHOR_EMAIL": "fixture@example.test",
    "GIT_COMMITTER_NAME": "Fixture",
    "GIT_COMMITTER_EMAIL": "fixture@example.test",
}
DEV = """(()=>{const z=[...document.querySelectorAll('#zones details.zone')].map(d=>({label:d.querySelector(':scope > summary').textContent,items:[...d.querySelectorAll('.zone-item')].map(i=>({title:i.querySelector('summary').textContent,body:i.textContent}))}));
 const zone=z.find(z=>z.label.startsWith('Proposals con error'));
 return {summary:document.querySelector('#summary').textContent,zoneLabels:z.map(x=>x.label),proposalZone:zone||null,
 headers:[...document.querySelectorAll('#board thead th')].map(e=>e.textContent),cards:document.querySelectorAll('.card').length,
 staleCards:document.querySelectorAll('.card--stale').length,banners:document.querySelector('#banners').textContent,
 statusPill:document.querySelector('#status-pill').textContent,reportHidden:document.querySelector('#diagnostics').hidden};})()"""


def orca(*args):
    proc = subprocess.run([ORCA, *args, "--json"], text=True, capture_output=True, timeout=60)
    if proc.returncode:
        raise RuntimeError(f"orca {args}: {proc.stderr or proc.stdout}")
    result = json.loads(proc.stdout)
    if result.get("ok") is False:
        raise RuntimeError(str(result))
    return result


def launch(fixture):
    args = [sys.executable, "-c", "from dsdd_visual.cli import main; raise SystemExit(main())",
            "--dsdd", str(DSDD), "--state-dir", str(fixture / "state"), "--port", "0", "--interval", "3"]
    return subprocess.Popen(args, cwd=str(fixture / "docs"), env={**os.environ, **ENV},
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def wait_url(proc, timeout=40):
    end = time.time() + timeout
    while time.time() < end:
        line = proc.stdout.readline()
        if line:
            return line.strip()
        if proc.poll() is not None:
            raise RuntimeError("el visor terminó: " + proc.stderr.read())
        time.sleep(0.1)
    raise RuntimeError("sin URL")


def api(url):
    with urllib.request.urlopen(url + "api/snapshot", timeout=10) as response:
        return json.load(response)


def break_proposal(fixture):
    path = fixture / "docs/propose/alpha/propose.yaml"
    text = path.read_text()
    if re.search(r"(?m)^base: develop$", text):
        return
    broken, count = re.subn(r"(?m)^base: [0-9a-f]{40}$", "base: develop", text)
    if count != 1:
        raise RuntimeError("no se pudo sustituir base en propose.yaml")
    path.write_text(broken)
    subprocess.run(["git", "-C", str(fixture / "docs"), "add", "propose/alpha/propose.yaml"], check=True, env={**os.environ, **ENV})
    subprocess.run(["git", "-C", str(fixture / "docs"), "commit", "-qm", "break proposal"], check=True, env={**os.environ, **ENV})


def wait_until(fn, timeout=40, step=0.5):
    end = time.time() + timeout
    last = None
    while time.time() < end:
        last = fn()
        if last:
            return last
        time.sleep(step)
    return last


def open_page(url):
    created = orca("tab", "create", "--url", url, "--worktree", WORKTREE)
    page = created["result"]["browserPageId"]
    loaded = wait_until(lambda: json.loads(orca("eval", "--page", page, "--expect-url", url, "--expression",
        "document.readyState==='complete' && !!document.querySelector('#summary')")["result"]["result"]), timeout=30)
    if not loaded:
        raise RuntimeError("la página no cargó")
    return page


def dev(page, url):
    return json.loads(orca("eval", "--page", page, "--expect-url", url, "--expression", DEV)["result"]["result"])


def shot(page, name):
    result = orca("screenshot", "--page", page)
    target = OUT / name
    shutil.copyfile(result["result"]["path"], target)
    return name


def scenario(name, fixture, mutate_before, mutate_after=None):
    evidence = {"scenario": name, "fixture": str(fixture)}
    if mutate_before:
        break_proposal(fixture)
    proc = launch(fixture)
    page = None
    try:
        url = wait_url(proc)
        evidence["url"] = url
        first = wait_until(lambda: (lambda p: p if p["status"]["overall"] in ("ok", "partial", "failed") and p.get("view") else None)(api(url)), timeout=40)
        if not first:
            raise RuntimeError("sin snapshot útil")
        evidence["api_before"] = {
            "overall": first["status"]["overall"],
            "notices": [n["code"] for n in first["status"]["notices"]],
            "proposals": [{"id": p["id"], "status": p["status"], "stale": p.get("stale"),
                           "error": (p.get("error") or {}).get("message")} for p in first["view"]["proposals"]],
            "tasks": len(first["view"]["tasks"]),
        }
        page = open_page(url)
        evidence["dom_before"] = wait_until(lambda: (lambda d: d if d["summary"] not in ("Sin datos todavía",) and d["statusPill"] not in ("Arrancando",) else None)(dev(page, url)), timeout=40)
        evidence["screenshot_before"] = shot(page, f"c-{name}-antes.png")
        if mutate_after:
            time.sleep(1.2)
            mutate_after(fixture)
            after = wait_until(lambda: (lambda p: p if any(x.get("error") or x["status"] == "error" for x in p["view"]["proposals"]) else None)(api(url)), timeout=60)
            if not after:
                raise RuntimeError("la proposal no quedó ilegible en el servidor")
            evidence["api_after"] = {
                "overall": after["status"]["overall"],
                "notices": [n["code"] for n in after["status"]["notices"]],
                "proposals": [{"id": p["id"], "status": p["status"], "stale": p.get("stale")} for p in after["view"]["proposals"]],
                "tasks": len(after["view"]["tasks"]),
                "stale_tasks": sum(1 for t in after["view"]["tasks"] if t.get("stale")),
            }
            evidence["dom_after"] = wait_until(lambda: (lambda d: d if "datos anteriores conservados" in d["banners"].lower() else None)(dev(page, url)), timeout=30)
            evidence["screenshot_after"] = shot(page, f"c-{name}-despues.png")
    finally:
        if page:
            try:
                orca("tab", "close", "--page", page)
            except Exception as exc:
                evidence["tab_close_error"] = str(exc)
        proc.terminate()
        try:
            out, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
        evidence["visor_stderr_tail"] = err[-1000:]
    return evidence


def main():
    results = {}
    results["C1"] = scenario("C1-sin-datos-previos", VERIF / "fixtures/c-broken3", mutate_before=True)
    checks = {
        "C1_zone": bool(results["C1"]["dom_before"]["proposalZone"]),
        "C1_zone_item_alpha": bool(results["C1"]["dom_before"]["proposalZone"]) and any("alpha" in i["title"] for i in results["C1"]["dom_before"]["proposalZone"]["items"]),
        "C1_tareas_desconocidas": "Tareas desconocidas" in results["C1"]["dom_before"]["summary"],
        "C1_headers_q": len(results["C1"]["dom_before"]["headers"]) > 1 and all(h.rstrip().endswith("· ?") for h in results["C1"]["dom_before"]["headers"][1:]),
        "C1_no_datos_anteriores": "datos anteriores conservados" not in results["C1"]["dom_before"]["banners"].lower(),
        "C1_si_proposals_ilegibles": "proposals que no se pudieron leer" in results["C1"]["dom_before"]["banners"],
        "C1_api_stale_false": results["C1"]["api_before"]["proposals"][0]["stale"] is False,
    }
    results["C2"] = scenario("C2-vista-previa", VERIF / "fixtures/c-seq4", mutate_before=False, mutate_after=break_proposal)
    before, after = results["C2"].get("dom_before", {}), results["C2"].get("dom_after", {})
    checks.update({
        "C2_before_tasks": before.get("summary", "").startswith("4 tareas"),
        "C2_before_zone_empty": bool(before.get("proposalZone")) and not before["proposalZone"]["items"],
        "C2_after_conservados": "datos anteriores conservados" in after.get("banners", "").lower(),
        "C2_after_stale_cards": after.get("staleCards", 0) > 0,
        "C2_after_stale_proposal": bool(results["C2"].get("api_after", {}).get("proposals")) and results["C2"]["api_after"]["proposals"][0]["stale"] is True,
        "C2_after_headers_count": all(not h.rstrip().endswith("· ?") for h in after.get("headers", [])),
    })
    results["observations"] = {
        "C2_after_proposals_zone_items": len((after.get("proposalZone") or {}).get("items", [])),
        "C2_after_ilegibles_notice": "proposals que no se pudieron leer" in after.get("banners", ""),
        "C2_after_api_proposal_status": (results["C2"].get("api_after", {}).get("proposals") or [{}])[0].get("status"),
    }
    results["checks"] = checks
    results["pass"] = all(checks.values())
    (OUT / "c-pagina.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"checks": checks, "pass": results["pass"]}, ensure_ascii=False, indent=2))
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
