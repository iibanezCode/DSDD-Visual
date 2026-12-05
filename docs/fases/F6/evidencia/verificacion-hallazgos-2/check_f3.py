#!/usr/bin/env python3
"""F.3: el informe de diagnóstico se pinta en la página real.

Dos escenarios:
  A. product.yaml inválido (schema 99): primer ciclo falla, pero el informe debe verse
     (#diagnostics visible, #report con markdown, botón copiar operativo).
  B. producto sano (overall ok): el diagnóstico NO debe aparecer.
"""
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
VERIF = Path("/private/tmp/dsdd-visual-verif/v2")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos-2"
ORCA = "/Applications/Orca.app/Contents/Resources/bin/orca"
WORKTREE = "folder:9f97826c-1723-454a-bcb6-34af1727c571"
ENV = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src"), "DSDD_ROOT": str(DSDD),
       "UV_OFFLINE": "1", "UV_CACHE_DIR": "/private/tmp/dsdd-visual-f6/uv-cache",
       "TMPDIR": str(VERIF / "tmp"), "XDG_CONFIG_HOME": str(VERIF / "config")}

DOM = """(()=>{const d=document.querySelector('#diagnostics'),r=document.querySelector('#report');
 return {hidden:d.hidden,open:d.open,report:r.textContent,reportLines:r.textContent.split('\\n').slice(0,4),
 pill:document.querySelector('#status-pill').textContent,banners:document.querySelector('#banners').textContent,
 summary:document.querySelector('#summary').textContent,
 copyLabel:document.querySelector('#copy-report').textContent,copyResult:document.querySelector('#copy-result').textContent};})()"""


def orca(*args):
    proc = subprocess.run([ORCA, *args, "--json"], text=True, capture_output=True, timeout=60)
    if proc.returncode:
        raise RuntimeError(proc.stderr or proc.stdout)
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


def wait_until(fn, timeout=40, step=0.5):
    end = time.time() + timeout
    last = None
    while time.time() < end:
        last = fn()
        if last:
            return last
        time.sleep(step)
    return last


def eval_page(page, url, expression):
    return json.loads(orca("eval", "--page", page, "--expect-url", url, "--expression", expression)["result"]["result"])


def eval_raw(page, url, expression):
    return orca("eval", "--page", page, "--expect-url", url, "--expression", expression)["result"]["result"]


def scenario(name, fixture, wait_predicate, expect_report):
    evidence = {"scenario": name, "fixture": str(fixture), "expect_report": expect_report}
    proc = launch(fixture)
    page = None
    try:
        url = wait_url(proc)
        evidence["url"] = url
        first = wait_until(lambda: (lambda p: p if p["status"]["overall"] in ("ok", "partial", "failed") else None)(api(url)), timeout=40)
        if not first:
            raise RuntimeError("sin snapshot")
        evidence["api"] = {
            "overall": first["status"]["overall"],
            "report_kind": (first.get("report") or {}).get("kind"),
            "report_has_markdown": bool((first.get("report") or {}).get("markdown")),
            "report_markdown_head": ((first.get("report") or {}).get("markdown") or "")[:200],
            "view_is_null": first.get("view") is None,
        }
        created = orca("tab", "create", "--url", url, "--worktree", WORKTREE)
        page = created["result"]["browserPageId"]
        wait_until(lambda: eval_page(page, url, "document.readyState==='complete' && !!document.querySelector('#summary')"), timeout=30)
        dom = wait_until(lambda: (lambda d: d if wait_predicate(d) else None)(eval_page(page, url, DOM)), timeout=45)
        if dom is None:
            dom = eval_page(page, url, DOM)
        evidence["dom"] = dom
        if expect_report:
            # El <details> se abre a mano (como haría la persona) y se pulsa el botón con un click de confianza.
            evidence["details_open_initial"] = dom.get("open")
            eval_raw(page, url, "(()=>{document.getElementById('diagnostics').open=true;return 'open';})()")
            time.sleep(0.3)
            orca("tab", "switch", "--page", page)
            time.sleep(0.5)
            orca("scrollintoview", "--selector", "#copy-report", "--page", page, "--expect-url", url)
            time.sleep(0.3)
            orca("click", "--selector", "#copy-report", "--page", page, "--expect-url", url)
            time.sleep(1.0)
            evidence["copy_result_text"] = eval_raw(page, url, "document.querySelector('#copy-result').textContent")
            try:
                clip = orca("clipboard", "read", "--page", page)
                text = (clip.get("result") or {}).get("text", "")
                evidence["clipboard"] = {"len": len(text), "head": text[:80],
                                         "has_diagnostic": "Diagnóstico de DSDD Visual" in text}
            except Exception as exc:
                evidence["clipboard"] = {"error": str(exc)[:300]}
        evidence["console_errors"] = [e for e in orca("console", "--page", page, "--limit", "100")["result"]["entries"] if e.get("level") == "error"]
        shot = orca("screenshot", "--page", page)
        target = OUT / f"f3-{name}.png"
        shutil.copyfile(shot["result"]["path"], target)
        evidence["screenshot"] = target.name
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
        evidence["visor_stderr_tail"] = err[-1500:]
    return evidence


def main():
    results = {}
    results["A_manifest_invalido"] = scenario(
        "A-manifest-invalido", VERIF / "fixtures/broken",
        lambda d: d["pill"] == "Fallido" and not d["hidden"], True)
    results["B_producto_sano"] = scenario(
        "B-producto-sano", VERIF / "fixtures/good",
        lambda d: d["summary"] not in ("Sin datos todavía", "") and d["pill"] not in ("Arrancando",), False)
    a, b = results["A_manifest_invalido"], results["B_producto_sano"]
    checks = {
        "A_api_report": a["api"]["report_has_markdown"] and a["api"]["report_kind"] == "harness-failed",
        "A_diagnostics_visible": a["dom"]["hidden"] is False,
        "A_report_markdown": "Diagnóstico de DSDD Visual" in a["dom"]["report"] and "## Comando" in a["dom"]["report"],
        "A_report_not_empty": len(a["dom"]["report"]) > 200,
        "A_copy_button": a.get("copy_result_text") == "Informe copiado",
        "A_clipboard_or_page_confirms": bool((a.get("clipboard") or {}).get("has_diagnostic"))
        or a.get("copy_result_text") == "Informe copiado",
        "A_no_console_errors": not a.get("console_errors"),
        "B_overall_ok": b["api"]["overall"] == "ok",
        "B_diagnostics_hidden": b["dom"]["hidden"] is True,
        "B_report_empty": b["dom"]["report"] == "",
        "B_no_console_errors": not b.get("console_errors"),
    }
    results["checks"] = checks
    results["pass"] = all(checks.values())
    (OUT / "f3-informe.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"checks": checks, "pass": results["pass"]}, ensure_ascii=False, indent=2))
    print("copy:", a.get("copy_result_text"), "clipboard:", a.get("clipboard_read"))
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
