#!/usr/bin/env python3
"""F.4: ámbito explícito inválido y A2/A3 en arranque real.

Casos:
  A. --root inexistente                       -> termina (código != 0) con informe.
  B. --root existente sin product.yaml        -> termina (código != 0) con informe.
  C. --root con product.yaml inválido (99)    -> sigue vivo, backoff creciente.
  D. sin --root desde carpeta vacía           -> termina con código 3.
  E. sin --root con varios candidatos         -> termina con código 3.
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
VERIF = Path("/private/tmp/dsdd-visual-verif/v2")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos-2"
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
for d in ("tmp", "config", "root-vacia", "vacia"):
    (VERIF / d).mkdir(parents=True, exist_ok=True)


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


def terminating_case(name, cwd, state, extra, expected_exit):
    print(f"[{name}] cwd={cwd} extra={extra}", flush=True)
    proc = launch(cwd, state, extra)
    try:
        out, err = proc.communicate(timeout=60)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        return {"pass": False, "error": "no terminó", "exit": proc.returncode,
                "stdout": out[-2000:], "stderr": err[-4000:]}
    result = {
        "exit": proc.returncode,
        "report": "# Diagnóstico de DSDD Visual" in (out + err),
        "stdout_tail": out[-2000:],
        "stderr_tail": err[-4000:],
    }
    ok_exit = (proc.returncode == expected_exit) if expected_exit is not None else (proc.returncode not in (0, None))
    result["pass"] = ok_exit and result["report"]
    print(f"[{name}] exit={proc.returncode} report={result['report']} -> {'PASA' if result['pass'] else 'FALLA'}", flush=True)
    return result


def alive_case(name, cwd, state, extra, observe=22):
    print(f"[{name}] cwd={cwd} extra={extra}", flush=True)
    proc = launch(cwd, state, extra)
    cycles = []
    try:
        url = read_url(proc)
        if not url:
            code, out, err = stop(proc)
            return {"pass": False, "error": "no publicó URL (terminó)", "exit": code, "stderr_tail": err[-4000:]}
        print(f"[{name}] URL={url}", flush=True)
        last_start = None
        end = time.time() + observe
        while time.time() < end and proc.poll() is None:
            try:
                payload = snapshot(url)
            except Exception as exc:
                cycles.append({"error": repr(exc)})
                time.sleep(1)
                continue
            status = payload.get("status") or {}
            cycle = status.get("last_cycle") or {}
            if cycle.get("started_at") != last_start:
                last_start = cycle.get("started_at")
                cycles.append({
                    "overall": status.get("overall"),
                    "backoff_s": status.get("backoff_s"),
                    "ok": cycle.get("ok"),
                    "error_code": cycle.get("error_code"),
                    "exit_code": cycle.get("exit_code"),
                    "report": (payload.get("report") or {}).get("kind"),
                    "report_has_markdown": bool((payload.get("report") or {}).get("markdown")),
                })
                print(f"[{name}] ciclo={cycles[-1]}", flush=True)
            time.sleep(0.5)
        alive = proc.poll() is None
        code, out, err = stop(proc)
    finally:
        if proc.poll() is None:
            stop(proc)
    backs = [c.get("backoff_s") or 0 for c in cycles if "backoff_s" in c]
    increasing = len(backs) >= 3 and all(b > a for a, b in zip(backs, backs[1:]))
    result = {
        "url": url,
        "alive_during_observation": alive,
        "cycles": cycles,
        "backoffs": backs,
        "increasing_backoff": increasing,
        "stderr_mentions_retry": "sigue y reintenta" in err,
        "stderr_tail": err[-4000:],
    }
    result["pass"] = (alive and increasing and result["stderr_mentions_retry"]
                      and bool(cycles) and cycles[0].get("report") == "harness-failed"
                      and cycles[0].get("report_has_markdown"))
    print(f"[{name}] vivo={alive} backoffs={backs} creciente={increasing} -> {'PASA' if result['pass'] else 'FALLA'}", flush=True)
    return result


def main():
    results = {}
    results["A_root_inexistente"] = terminating_case(
        "A", VERIF, VERIF / "state-root-inexistente", ["--root", str(VERIF / "no-existe")], None)
    results["B_root_sin_manifest"] = terminating_case(
        "B", VERIF, VERIF / "state-root-sin-manifest", ["--root", str(VERIF / "root-vacia")], None)
    results["C_root_manifest_invalido"] = alive_case(
        "C", VERIF / "fixtures/broken/docs", VERIF / "fixtures/broken/state", [])
    results["D_sin_root_vacia"] = terminating_case(
        "D", VERIF / "vacia", VERIF / "state-vacia", [], 3)
    multi_state = VERIF / "state-multi"
    multi_state.mkdir(exist_ok=True)
    (multi_state / "products.json").write_text(json.dumps([
        str(VERIF / "fixtures/multi-a/docs"), str(VERIF / "fixtures/multi-b/docs")]))
    results["E_varios_candidatos"] = terminating_case(
        "E", VERIF / "fixtures", multi_state, [], 3)
    results["E_varios_candidatos"]["multiple_message"] = "Multiple products match" in (
        results["E_varios_candidatos"].get("stdout_tail", "") + results["E_varios_candidatos"].get("stderr_tail", ""))
    results["pass"] = all(v.get("pass") for k, v in results.items() if k not in ("pass",))
    (OUT / "f4-arranque.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: v.get("pass") for k, v in results.items() if k != "pass"}, ensure_ascii=False))
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
