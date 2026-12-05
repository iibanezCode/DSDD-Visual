#!/usr/bin/env python3
"""F.5/C2 y C1 en la página real.

C2: vista previa buena -> proposal rota (base: develop) -> recuperación (base fijada).
C1: proposal ilegible desde el primer arranque, sin datos anteriores.

Comprueba zona «Proposals con error», avisos, resumen (tareas/proposals ilegibles y
sprints desconocidos), tarjetas marcadas como dato anterior y la vuelta a ok.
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
VERIF = Path("/private/tmp/dsdd-visual-verif/v2")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos-2"
ORCA = "/Applications/Orca.app/Contents/Resources/bin/orca"
WORKTREE = "folder:9f97826c-1723-454a-bcb6-34af1727c571"
ENV = {
    "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src"), "DSDD_ROOT": str(DSDD),
    "UV_OFFLINE": "1", "UV_CACHE_DIR": "/private/tmp/dsdd-visual-f6/uv-cache",
    "TMPDIR": str(VERIF / "tmp"), "XDG_CONFIG_HOME": str(VERIF / "config"),
    "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.test",
    "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.test",
}
DEV = """(()=>{const z=[...document.querySelectorAll('#zones details.zone')].map(d=>({label:d.querySelector(':scope > summary').textContent,items:[...d.querySelectorAll('.zone-item')].map(i=>({title:i.querySelector('summary').textContent,body:i.textContent}))}));
 const zone=z.find(z=>z.label.startsWith('Proposals con error'));
 return {summary:document.querySelector('#summary').textContent,zoneLabels:z.map(x=>x.label),proposalZone:zone||null,
 zonesOpen:[...document.querySelectorAll('#zones details.zone[open]')].map(d=>d.querySelector(':scope > summary').textContent),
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


def wait_until(fn, timeout=60, step=0.5):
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
    shutil.copyfile(result["result"]["path"], OUT / name)
    return name


def proposal_text(fixture):
    return (fixture / "docs/propose/alpha/propose.yaml").read_text()


def write_proposal(fixture, text, message):
    (fixture / "docs/propose/alpha/propose.yaml").write_text(text)
    subprocess.run(["git", "-C", str(fixture / "docs"), "add", "propose/alpha/propose.yaml"], check=True, env={**os.environ, **ENV})
    subprocess.run(["git", "-C", str(fixture / "docs"), "commit", "-qm", message], check=True, env={**os.environ, **ENV})


def break_proposal(fixture):
    text = proposal_text(fixture)
    broken, count = re.subn(r"(?m)^base: [0-9a-f]{40}$", "base: develop", text)
    if count != 1:
        raise RuntimeError("no se pudo sustituir base en propose.yaml")
    write_proposal(fixture, broken, "break proposal")
    return text


def api_proposals(payload):
    return [{"id": p["id"], "status": p["status"], "stale": p.get("stale"),
             "error": (p.get("error") or {}).get("message"), "sprints": p.get("sprints")}
            for p in payload["view"]["proposals"]]


def broken_api(payload):
    return any(p["status"] == "error" for p in payload["view"]["proposals"])


def healthy_api(payload):
    return all(p["status"] == "ok" and not p.get("error") for p in payload["view"]["proposals"])


def scenario_c2():
    fixture = VERIF / "fixtures/seq"
    evidence = {"scenario": "C2-vista-previa-luego-rota", "fixture": str(fixture)}
    proc = launch(fixture)
    page = None
    try:
        url = wait_url(proc)
        evidence["url"] = url
        first = wait_until(lambda: (lambda p: p if p["status"]["overall"] == "ok" and p.get("view") else None)(api(url)), timeout=40)
        if not first:
            raise RuntimeError("sin snapshot ok inicial")
        evidence["api_before"] = {"overall": first["status"]["overall"],
                                  "notices": [n["code"] for n in first["status"]["notices"]],
                                  "proposals": api_proposals(first),
                                  "tasks": len(first["view"]["tasks"]),
                                  "last_complete_at": first["status"].get("last_complete_at")}
        page = open_page(url)
        before = wait_until(lambda: (lambda d: d if d["summary"].startswith("4 tareas") and d["statusPill"] not in ("Arrancando",) else None)(dev(page, url)), timeout=40)
        if not before:
            raise RuntimeError("la página no llegó al estado bueno")
        evidence["dom_before"] = before
        evidence["screenshot_before"] = shot(page, "f5-c2-antes.png")

        original = break_proposal(fixture)
        broken = wait_until(lambda: (lambda p: p if broken_api(p) else None)(api(url)), timeout=60)
        if not broken:
            raise RuntimeError("la proposal no quedó ilegible en el servidor")
        evidence["api_broken"] = {"overall": broken["status"]["overall"],
                                  "notices": [n["code"] for n in broken["status"]["notices"]],
                                  "proposals": api_proposals(broken),
                                  "tasks": len(broken["view"]["tasks"]),
                                  "stale_tasks": sum(1 for t in broken["view"]["tasks"] if t.get("stale")),
                                  "last_complete_at": broken["status"].get("last_complete_at")}
        after = wait_until(lambda: (lambda d: d if "proposals que no se pudieron leer" in d["banners"] and "datos anteriores conservados" in d["banners"].lower() else None)(dev(page, url)), timeout=40)
        if not after:
            after = dev(page, url)
        evidence["dom_broken"] = after
        evidence["screenshot_broken"] = shot(page, "f5-c2-rota.png")

        write_proposal(fixture, original, "restore proposal base")
        recovered = wait_until(lambda: (lambda p: p if healthy_api(p) and p["status"]["overall"] == "ok" else None)(api(url)), timeout=60)
        if not recovered:
            recovered = api(url)
        evidence["api_recovered"] = {"overall": recovered["status"]["overall"],
                                     "notices": [n["code"] for n in recovered["status"]["notices"]],
                                     "proposals": api_proposals(recovered),
                                     "tasks": len(recovered["view"]["tasks"]),
                                     "stale_tasks": sum(1 for t in recovered["view"]["tasks"] if t.get("stale")),
                                     "last_complete_at": recovered["status"].get("last_complete_at")}
        recovered_dom = wait_until(lambda: (lambda d: d if d["proposalZone"] and not d["proposalZone"]["items"] and "proposals ilegibles" not in d["summary"] else None)(dev(page, url)), timeout=40)
        if not recovered_dom:
            recovered_dom = dev(page, url)
        evidence["dom_recovered"] = recovered_dom
        evidence["screenshot_recovered"] = shot(page, "f5-c2-recuperada.png")
    finally:
        if page:
            try:
                orca("tab", "close", "--page", page)
            except Exception as exc:
                evidence["tab_close_error"] = str(exc)
        proc.terminate()
        try:
            _, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            _, err = proc.communicate()
        evidence["visor_stderr_tail"] = err[-1000:]
    return evidence


def scenario_c1():
    fixture = VERIF / "fixtures/c1"
    evidence = {"scenario": "C1-sin-datos-previos", "fixture": str(fixture)}
    proc = launch(fixture)
    page = None
    try:
        url = wait_url(proc)
        evidence["url"] = url
        first = wait_until(lambda: (lambda p: p if p["status"]["overall"] in ("partial", "failed") and p.get("view") else None)(api(url)), timeout=40)
        if not first:
            raise RuntimeError("sin snapshot parcial")
        evidence["api"] = {"overall": first["status"]["overall"],
                           "notices": [n["code"] for n in first["status"]["notices"]],
                           "proposals": api_proposals(first),
                           "tasks": len(first["view"]["tasks"]),
                           "last_complete_at": first["status"].get("last_complete_at")}
        page = open_page(url)
        dom = wait_until(lambda: (lambda d: d if d["statusPill"] not in ("Arrancando",) and d["summary"] != "Sin datos todavía" else None)(dev(page, url)), timeout=40)
        if not dom:
            raise RuntimeError("la página no llegó a un estado estable")
        evidence["dom"] = dom
        evidence["screenshot"] = shot(page, "f5-c1-sin-datos.png")
    finally:
        if page:
            try:
                orca("tab", "close", "--page", page)
            except Exception as exc:
                evidence["tab_close_error"] = str(exc)
        proc.terminate()
        try:
            _, err = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            _, err = proc.communicate()
        evidence["visor_stderr_tail"] = err[-1000:]
    return evidence


def main():
    results = {}
    results["C2"] = scenario_c2()
    results["C1"] = scenario_c1()
    c2, c1 = results["C2"], results["C1"]
    bdom, rdom = c2.get("dom_broken", {}), c2.get("dom_recovered", {})
    bzone = bdom.get("proposalZone") or {}
    rzone = rdom.get("proposalZone") or {}
    checks = {
        "C2_before_tasks": c2["dom_before"]["summary"].startswith("4 tareas"),
        "C2_before_zone_empty": bool(c2["dom_before"].get("proposalZone")) and not c2["dom_before"]["proposalZone"]["items"],
        "C2_broken_api_error": c2["api_broken"]["proposals"][0]["status"] == "error" and c2["api_broken"]["proposals"][0]["stale"] is True,
        "C2_broken_notices": {"unreadable-proposals", "stale-units"} <= set(c2["api_broken"]["notices"]),
        "C2_broken_zone_item": len(bzone.get("items") or []) == 1 and "alpha" in bzone["items"][0]["title"],
        "C2_broken_zone_reason": bool(bzone.get("items")) and ("Unpinned ref: develop" in bzone["items"][0]["body"] or "unpinned" in bzone["items"][0]["body"].lower()),
        "C2_broken_banner_unreadable": "Hay proposals que no se pudieron leer." in bdom.get("banners", ""),
        "C2_broken_banner_stale": "datos anteriores conservados" in bdom.get("banners", "").lower(),
        "C2_broken_summary_count": "4 tareas" in bdom.get("summary", "") and "proposals ilegibles: 1" in bdom.get("summary", ""),
        "C2_broken_sprint_unknown": "sprints de proposals ilegibles: desconocidos (1)" in bdom.get("summary", ""),
        "C2_broken_stale_cards": bdom.get("staleCards", 0) >= 4 and c2["api_broken"]["stale_tasks"] >= 4,
        "C2_broken_headers_count": all(not h.rstrip().endswith("· ?") for h in bdom.get("headers", [])),
        "C2_broken_api_overall_partial": c2["api_broken"]["overall"] == "partial",
        "C2_recovered_api": c2["api_recovered"]["proposals"][0]["status"] == "ok" and c2["api_recovered"]["proposals"][0]["stale"] is False,
        "C2_recovered_notices": "unreadable-proposals" not in c2["api_recovered"]["notices"],
        "C2_recovered_zone_empty": len(rzone.get("items") or []) == 0,
        "C2_recovered_summary": "proposals ilegibles" not in rdom.get("summary", "") and rdom.get("summary", "").startswith("4 tareas"),
        "C2_recovered_banner": "proposals que no se pudieron leer" not in rdom.get("banners", ""),
        "C2_recovered_no_stale": rdom.get("staleCards", 0) == 0 and c2["api_recovered"]["stale_tasks"] == 0,
        "C2_recovered_overall_ok": c2["api_recovered"]["overall"] == "ok",
        "C1_zone_item": len((c1["dom"].get("proposalZone") or {}).get("items") or []) == 1 and "alpha" in (c1["dom"].get("proposalZone") or {}).get("items", [{}])[0].get("title", ""),
        "C1_tareas_desconocidas": "Tareas desconocidas" in c1["dom"]["summary"],
        "C1_headers_q": len(c1["dom"]["headers"]) > 1 and all(h.rstrip().endswith("· ?") for h in c1["dom"]["headers"][1:]),
        "C1_no_datos_anteriores": "datos anteriores conservados" not in c1["dom"]["banners"].lower(),
        "C1_si_proposals_ilegibles": "proposals que no se pudieron leer" in c1["dom"]["banners"],
        "C1_api_stale_false": c1["api"]["proposals"][0]["stale"] is False,
        "C1_api_partial": c1["api"]["overall"] == "partial",
    }
    results["checks"] = checks
    results["pass"] = all(checks.values())
    (OUT / "f5-c2-c1.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"checks": checks, "pass": results["pass"]}, ensure_ascii=False, indent=2))
    print("C2 rota:", bdom.get("summary"))
    print("C2 banners:", bdom.get("banners"))
    print("C2 recuperada:", rdom.get("summary"))
    print("C1:", c1["dom"]["summary"], "|", c1["dom"]["banners"])
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
