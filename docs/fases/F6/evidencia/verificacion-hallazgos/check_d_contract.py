#!/usr/bin/env python3
"""D: validación de formas elementales (M-05) y rechazo en una snapshot servida."""
import copy
import json
import sys
import threading
import urllib.request
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
sys.path.insert(0, str(ROOT / "src"))
from dsdd_visual.contract import ContractError, validate  # noqa: E402
from dsdd_visual.cycle import Cycle  # noqa: E402
from dsdd_visual.runner import Result  # noqa: E402
from dsdd_visual.server import Server  # noqa: E402

OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos"
EXAMPLES = ROOT / "contract/examples"


class Config:
    interval = 10
    root = None
    state_dir = None
    dsdd = ROOT
    port = 0


def main():
    results = {"accepted": {}, "rejected": {}, "served": {}}
    for folder in ("valid", "partial"):
        for path in sorted((EXAMPLES / folder).glob("*.json")):
            data = json.loads(path.read_text())
            try:
                validate(data)
                results["accepted"][f"{folder}/{path.name}"] = "ok"
            except ContractError as exc:
                results["accepted"][f"{folder}/{path.name}"] = f"RECHAZADO {exc.code}: {exc}"
    base = json.loads((EXAMPLES / "valid/implicit.json").read_text())
    task_index = next(i for i, task in enumerate(base["tasks"]) if task.get("blockers") is not None)
    for field, bad in (("blockers", [None]), ("operations", [3]), ("phase_findings", [{}])):
        data = copy.deepcopy(base)
        data["tasks"][task_index][field] = bad
        try:
            validate(data)
            results["rejected"][field] = "ACEPTADO (fallo)"
        except ContractError as exc:
            results["rejected"][field] = exc.code
    # Snapshot servida por el servidor real: el ciclo rechaza y publica failed con informe.
    invalid = copy.deepcopy(base)
    invalid["tasks"][task_index]["blockers"] = [None]
    cycle = Cycle(Config(), runner=lambda *a, **k: Result(invalid, None, 0, False, []))
    ok = cycle.run_once()
    server = Server(0, cycle)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/api/snapshot"
        with urllib.request.urlopen(url, timeout=5) as response:
            served = json.load(response)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
    results["served"] = {
        "cycle_ok": ok,
        "overall": served["status"]["overall"],
        "view_is_null": served.get("view") is None,
        "report_kind": (served.get("report") or {}).get("kind"),
        "last_cycle_error": (served["status"].get("last_cycle") or {}).get("error_code"),
        "markdown_present": bool((served.get("report") or {}).get("markdown")),
    }
    failures = ([k for k, v in results["accepted"].items() if v != "ok"]
                + [k for k, v in results["rejected"].items() if v != "contract-invalid"]
                + ([] if not ok and results["served"]["overall"] == "failed"
                   and results["served"]["view_is_null"] and results["served"]["report_kind"] == "contract-invalid"
                   else ["served"]))
    results["pass"] = not failures
    results["failures"] = failures
    (OUT / "d-contrato.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
