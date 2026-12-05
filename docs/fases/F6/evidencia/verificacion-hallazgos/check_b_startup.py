#!/usr/bin/env python3
"""B: arranque real del visor ante fallo del primer ciclo (H-02) y casos A2.

Evidencia: lanza `python3 -c "from dsdd_visual.cli import main; raise SystemExit(main())"`
con PYTHONPATH=src sobre productos de fixture en /private/tmp/dsdd-visual-verif.
"""
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
DSDD = Path("/Users/igoribanez/Documents/Personal/DSDD")
VERIF = Path("/private/tmp/dsdd-visual-verif")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos"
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
}
(VERIF / "tmp").mkdir(parents=True, exist_ok=True)
(VERIF / "config").mkdir(parents=True, exist_ok=True)


def launch(cwd, state, extra=()):
    args = [sys.executable, "-c", "from dsdd_visual.cli import main; raise SystemExit(main())",
            "--dsdd", str(DSDD), "--state-dir", str(state), "--port", "0", "--interval", "2", *extra]
    return subprocess.Popen(args, cwd=str(cwd), env={**os.environ, **ENV},
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def read_url(proc, timeout=40):
    end = time.time() + timeout
    while time.time() < end:
        line = proc.stdout.readline()
        if line:
            return line.strip()
        if proc.poll() is not None:
            return None
        time.sleep(0.1)
    return None


def snapshot(url):
    with urllib.request.urlopen(url + "api/snapshot", timeout=5) as response:
        return json.load(response)


def stop(proc):
    proc.terminate()
    try:
        out, err = proc.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
    return proc.returncode, out, err


def broken_case():
    fixture = VERIF / "fixtures/broken"
    print("[B1] producto identificado con manifiesto inválido:", fixture, flush=True)
    proc = launch(fixture / "docs", fixture / "state")
    url = read_url(proc)
    if not url:
        return {"pass": False, "error": "no publicó URL", "exit": proc.poll(),
                "stderr": proc.stderr.read() if proc.poll() is not None else ""}
    print("[B1] URL:", url, flush=True)
    cycles = []
    last_start = None
    end = time.time() + 22
    while time.time() < end and proc.poll() is None:
        try:
            payload = snapshot(url)
        except Exception as exc:  # el servicio debe seguir respondiendo
            cycles.append({"t": round(time.time() - end + 22, 2), "error": repr(exc)})
            time.sleep(1)
            continue
        status = payload.get("status") or {}
        cycle = status.get("last_cycle") or {}
        if cycle.get("started_at") != last_start:
            last_start = cycle.get("started_at")
            cycles.append({
                "at": cycle.get("started_at"),
                "overall": status.get("overall"),
                "backoff_s": status.get("backoff_s"),
                "ok": cycle.get("ok"),
                "error_code": cycle.get("error_code"),
                "exit_code": cycle.get("exit_code"),
                "report": (payload.get("report") or {}).get("kind"),
                "report_has_markdown": bool((payload.get("report") or {}).get("markdown")),
            })
            print("[B1] ciclo:", cycles[-1], flush=True)
        time.sleep(0.5)
    alive = proc.poll() is None
    code, out, err = stop(proc)
    result = {
        "url": url,
        "alive_during_observation": alive,
        "cycles": cycles,
        "retried": len(cycles) >= 2,
        "increasing_backoff": len(cycles) >= 2 and all(
            (b or 0) >= (a or 0) for a, b in zip([c.get("backoff_s") for c in cycles], [c.get("backoff_s") for c in cycles][1:])),
        "first_overall_failed": bool(cycles) and cycles[0].get("overall") == "failed",
        "first_report": cycles[0].get("report") if cycles else None,
        "stderr_mentions_retry": "sigue y reintenta" in err,
        "stderr_tail": err[-3000:],
        "exit_after_terminate": code,
    }
    result["pass"] = (alive and result["retried"] and result["first_overall_failed"]
                      and result["first_report"] == "harness-failed"
                      and (cycles[0].get("backoff_s") or 0) > 0
                      and result["stderr_mentions_retry"])
    return result


def empty_case():
    empty = VERIF / "empty"
    empty.mkdir(exist_ok=True)
    state = VERIF / "state-empty"
    print("[B2] carpeta vacía sin producto:", empty, flush=True)
    proc = launch(empty, state)
    try:
        out, err = proc.communicate(timeout=40)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        return {"pass": False, "error": "no terminó", "stdout": out, "stderr": err}
    print("[B2] exit:", proc.returncode, flush=True)
    return {"exit": proc.returncode,
            "report": "# Diagnóstico de DSDD Visual" in err,
            "stderr_tail": err[-3000:],
            "pass": proc.returncode not in (0, None) and "# Diagnóstico de DSDD Visual" in err}


def multiple_case():
    state = VERIF / "state-multi"
    state.mkdir(exist_ok=True)
    products = [str(VERIF / "fixtures/multi-a/docs"), str(VERIF / "fixtures/multi-b/docs")]
    (state / "products.json").write_text(json.dumps(products))
    print("[B3] varios candidatos:", products, flush=True)
    proc = launch(VERIF / "fixtures", state)
    try:
        out, err = proc.communicate(timeout=40)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        return {"pass": False, "error": "no terminó", "stdout": out, "stderr": err}
    print("[B3] exit:", proc.returncode, flush=True)
    return {"exit": proc.returncode,
            "multiple_message": "Multiple products match" in (out + err),
            "report": "# Diagnóstico de DSDD Visual" in err,
            "stderr_tail": err[-3000:],
            "pass": proc.returncode not in (0, None) and "Multiple products match" in (out + err)}


def main():
    results = {}
    for name, fn in (("B1_manifest", broken_case), ("B2_empty", empty_case), ("B3_multiple", multiple_case)):
        try:
            results[name] = fn()
        except Exception as exc:
            results[name] = {"pass": False, "exception": repr(exc)}
        print(name, "PASA" if results[name].get("pass") else "FALLA", flush=True)
    target = OUT / "b-arranque.json"
    target.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: v.get("pass") for k, v in results.items()}, ensure_ascii=False))
    return 0 if all(v.get("pass") for v in results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
