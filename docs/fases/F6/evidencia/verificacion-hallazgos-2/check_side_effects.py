#!/usr/bin/env python3
"""Punto 6: búsqueda de efectos colaterales NUEVOS de F.3, F.4 y F.5.

Cubre: `proposals[].status='error'` conservado (y fresco) frente a `complete`,
`last_complete_at`, `stale`, la recuperación en ciclos siguientes y los consumidores
de `proposals[].status` (cycle.py, model.js/render.js). No corrige nada.
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos-2"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
from dsdd_visual.contract import validate  # noqa: E402
from dsdd_visual.cycle import Cycle  # noqa: E402
from dsdd_visual.merge import merge  # noqa: E402
from dsdd_visual.runner import Result  # noqa: E402

EXAMPLES = ROOT / "contract/examples"
T0 = "2026-01-01T00:00:00+00:00"
T1 = "2026-01-01T00:01:00+00:00"
T2 = "2026-01-01T00:02:00+00:00"

NODE = r"""
const M=require(process.argv[1]);
const p=JSON.parse(process.argv[2]);
const out={};
function board(payload){const b=M.buildBoard(payload,0);const z=b.zones.find(z=>z.id==='proposals');
 const s=b.zones.find(z=>z.id==='sprints');
 return {summary:b.summary,columns:b.columns.map(c=>c.count),zoneItems:z.items.map(i=>({title:i.title,body:i.body,stale:!!i.stale})),
   sprintItems:(s.items||[]).map(i=>({title:i.title,body:i.body,stale:!!i.stale})),banners:b.banners};}
out.broken=board(p.broken);out.recovered=board(p.recovered);out.fresh=board(p.fresh);
console.log(JSON.stringify(out));
"""


def task_keys(view):
    return [t["key"] for t in view["tasks"]]


def broken_snapshot(valid):
    """Snapshot realista de una proposal antes legible que ahora es ilegible: tareas=[]."""
    data = copy.deepcopy(valid)
    data["proposals"][0]["status"] = "error"
    data["proposals"][0]["findings_status"] = "error"
    data["proposals"][0]["error"] = {"code": "proposal-unreadable", "component": "proposals",
                                     "scope": "proposal/" + data["proposals"][0]["id"],
                                     "message": "Proposal reads an unpinned revision: Unpinned ref: develop",
                                     "retryable": False}
    data["tasks"] = []
    data["components"]["proposals"]["status"] = "error"
    return data


def run_cycle(steps):
    class Config:
        interval = 1
        root = None
        state_dir = None
        dsdd = ROOT
        port = 0

    queue = list(steps)
    cycle = Cycle(Config(), runner=lambda *a, **k: Result(queue.pop(0), None, 0, False, []))
    rows = []
    for _ in steps:
        ok = cycle.run_once()
        published = json.loads(cycle.current())
        rows.append({
            "ok": ok,
            "overall": published["status"]["overall"],
            "notices": [n["code"] for n in published["status"]["notices"]],
            "last_complete_at": published["status"]["last_complete_at"],
            "proposal_status": published["view"]["proposals"][0]["status"],
            "proposal_stale": published["view"]["proposals"][0]["stale"],
            "proposal_has_error_key": "error" in published["view"]["proposals"][0],
            "stale_tasks": sum(1 for t in published["view"]["tasks"] if t.get("stale")),
            "tasks": len(published["view"]["tasks"]),
            "report": published.get("report"),
        })
    return rows


def main():
    valid = json.loads((EXAMPLES / "valid/implicit.json").read_text())
    partial = json.loads((EXAMPLES / "partial/proposal.json").read_text())
    broken = broken_snapshot(valid)
    validate(broken)

    # --- merge: primero sano, luego roto, luego recuperado ---------------------------------
    first = merge(None, valid, T0)
    second = merge(first, broken, T1)
    third = merge(second, valid, T2)
    merge_results = {
        "fresh_unreadable_no_prior": {
            "proposal_status": partial["proposals"][0]["status"],
            "proposal_stale": (lambda v: v["proposals"][0]["stale"])(merge(None, partial, T0)),
            "tasks": 0,
            "last_complete_at": merge(None, partial, T0)["last_complete_at"],
            "component_proposals": partial["components"]["proposals"]["status"],
        },
        "broken_after_ok": {
            "proposal_status": second["proposals"][0]["status"],
            "proposal_stale": second["proposals"][0]["stale"],
            "error_message": (second["proposals"][0].get("error") or {}).get("message"),
            "stale_tasks": sum(1 for t in second["tasks"] if t["stale"]),
            "tasks": len(second["tasks"]),
            "last_complete_at": second["last_complete_at"],
            "last_complete_preserved": second["last_complete_at"] == first["last_complete_at"],
            "any_stale": any(x.get("stale") or x.get("stage_stale") for name in ("proposals", "tasks", "findings", "operations", "opening") for x in second[name]),
        },
        "recovered": {
            "proposal_status": third["proposals"][0]["status"],
            "proposal_stale": third["proposals"][0]["stale"],
            "proposal_has_error_key": "error" in third["proposals"][0],
            "stale_tasks": sum(1 for t in third["tasks"] if t["stale"]),
            "tasks": len(third["tasks"]),
            "last_complete_at": third["last_complete_at"],
            "last_complete_advanced": third["last_complete_at"] == T2 and third["last_complete_at"] != second["last_complete_at"],
            "any_stale": any(x.get("stale") or x.get("stage_stale") for name in ("proposals", "tasks", "findings", "operations", "opening") for x in third[name]),
        },
    }

    # --- un solo proposal roto no debe envejecer las tareas de otro sano --------------------
    two = copy.deepcopy(valid)
    extra = copy.deepcopy(valid["proposals"][0])
    extra["id"] = "beta"
    extra["title"] = "beta proposal"
    two["proposals"].append(extra)
    for task in list(two["tasks"]):
        clone = copy.deepcopy(task)
        clone["key"] = clone["key"].replace(two["proposals"][0]["id"], "beta")
        clone["proposal"] = "beta"
        two["tasks"].append(clone)
    two_first = merge(None, two, T0)
    two_broken = copy.deepcopy(two)
    two_broken["proposals"][0]["status"] = "error"
    two_broken["proposals"][0]["findings_status"] = "error"
    two_broken["tasks"] = [t for t in two_broken["tasks"] if t["proposal"] != two_broken["proposals"][0]["id"]]
    two_second = merge(two_first, two_broken, T1)
    isolation = {
        "alpha_status": two_second["proposals"][0]["status"],
        "beta_status": two_second["proposals"][1]["status"],
        "alpha_tasks_stale": sum(1 for t in two_second["tasks"] if t["proposal"] == "alpha" and t["stale"]),
        "beta_tasks_stale": sum(1 for t in two_second["tasks"] if t["proposal"] == "beta" and t["stale"]),
        "beta_tasks": sum(1 for t in two_second["tasks"] if t["proposal"] == "beta"),
        "last_complete_preserved": two_second["last_complete_at"] == two_first["last_complete_at"],
    }

    # --- ciclo: sano -> roto -> sano -------------------------------------------------------
    cycle_rows = run_cycle([valid, broken, valid])

    # --- borde latente: proposal error pero componente proposals='ok' (productor incoherente)
    inconsistent = broken_snapshot(valid)
    inconsistent["components"]["proposals"]["status"] = "ok"
    inconsistent["components"]["tasks"]["status"] = "ok"
    edge = merge(None, inconsistent, T0)
    latent = {
        "description": "proposal status=error con components.proposals.status='ok' (el productor real no lo emite)",
        "proposal_status": edge["proposals"][0]["status"],
        "proposal_stale": edge["proposals"][0]["stale"],
        "last_complete_at": edge["last_complete_at"],
        "complete_recorded": edge["last_complete_at"] == T0,
        "validate_accepts": True,
    }

    # --- model.js sobre los payloads fusionados --------------------------------------------
    payloads = {
        "broken": {"status": {"overall": "partial"}, "view": second, "report": None},
        "recovered": {"status": {"overall": "ok"}, "view": third, "report": None},
        "fresh": {"status": {"overall": "partial"}, "view": merge(None, partial, T0), "report": None},
    }
    node = subprocess.run(["node", "-e", NODE, str(ROOT / "src/dsdd_visual/static/model.js"), json.dumps(payloads)],
                          capture_output=True, text=True, check=True)
    model = json.loads(node.stdout)

    results = {
        "merge": merge_results,
        "isolation": isolation,
        "cycle": cycle_rows,
        "latent_inconsistent_component": latent,
        "model": model,
        "observations": {
            "sprints_zone_after_break": {
                "items_in_zone": len(model["broken"]["sprintItems"]),
                "any_item_marked_stale": any(i["stale"] for i in model["broken"]["sprintItems"]),
                "summary_says_unknown": "sprints de proposals ilegibles: desconocidos (1)" in model["broken"]["summary"],
                "contradiction": len(model["broken"]["sprintItems"]) > 0 and "sprints de proposals ilegibles" in model["broken"]["summary"],
            },
            "recovery_clears_error_key": not merge_results["recovered"]["proposal_has_error_key"],
            "last_complete_at_not_advanced_while_broken": merge_results["broken_after_ok"]["last_complete_preserved"],
        },
    }
    checks = {
        "broken_marks_error_stale_with_reason": (merge_results["broken_after_ok"]["proposal_status"] == "error"
                                                 and merge_results["broken_after_ok"]["proposal_stale"] is True
                                                 and "unpinned" in (merge_results["broken_after_ok"]["error_message"] or "").lower()),
        "broken_stales_only_its_tasks": merge_results["broken_after_ok"]["stale_tasks"] == merge_results["broken_after_ok"]["tasks"],
        "broken_does_not_advance_last_complete": merge_results["broken_after_ok"]["last_complete_preserved"],
        "recovered_returns_ok_clean": (merge_results["recovered"]["proposal_status"] == "ok"
                                       and merge_results["recovered"]["proposal_stale"] is False
                                       and not merge_results["recovered"]["proposal_has_error_key"]
                                       and merge_results["recovered"]["stale_tasks"] == 0
                                       and not merge_results["recovered"]["any_stale"]),
        "recovered_advances_last_complete": merge_results["recovered"]["last_complete_advanced"],
        "other_proposal_not_staled": (isolation["beta_status"] == "ok" and isolation["beta_tasks_stale"] == 0
                                      and isolation["alpha_tasks_stale"] > 0),
        "cycle_partial_then_ok": ([r["overall"] for r in cycle_rows] == ["ok", "partial", "ok"]
                                  and cycle_rows[1]["notices"] == ["stale-units", "unreadable-proposals"]
                                  and cycle_rows[2]["notices"] == []),
        "cycle_no_report_when_recovered": cycle_rows[2]["report"] is None,
        "model_broken_zone": len(model["broken"]["zoneItems"]) == 1 and "proposals ilegibles: 1" in model["broken"]["summary"],
        "model_recovered_clean": len(model["recovered"]["zoneItems"]) == 0 and "proposals ilegibles" not in model["recovered"]["summary"],
        "model_fresh_unknown": "Tareas desconocidas" in model["fresh"]["summary"] and all(c is None for c in model["fresh"]["columns"]),
    }
    results["checks"] = checks
    results["findings"] = [k for k, v in checks.items() if not v]
    results["all_expected_behaviour"] = all(checks.values())
    (OUT / "f6-efectos-colaterales.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({"checks": checks, "findings": results["findings"]}, ensure_ascii=False, indent=2))
    print("latent false complete:", latent["complete_recorded"], "| sprints contradiction:", results["observations"]["sprints_zone_after_break"])
    return 0 if results["all_expected_behaviour"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
