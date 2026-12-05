#!/usr/bin/env python3
"""F: búsqueda activa de efectos colaterales en merge.py, cycle.py, model.js y render.js."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Users/igoribanez/Documents/Personal/DSDD-Visual")
OUT = ROOT / "docs/fases/F6/evidencia/verificacion-hallazgos"
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tests")]
from dsdd_visual.merge import merge  # noqa: E402
from support.view_cases import cases  # noqa: E402

EXAMPLES = ROOT / "contract/examples"
NODE = r"""
const M=require(process.argv[1]);
const v=JSON.parse(process.argv[2]);
const out={};
const empty=M.buildBoard({status:{overall:'failed',last_complete_at:null,notices:[{code:'x',message:'fallo'}]},view:null,report:{kind:'harness-failed',markdown:'# Diagnóstico\ninforme'}},0);
out.empty_view_report=typeof empty.report;
out.empty_view_has_report_key=Object.prototype.hasOwnProperty.call(empty,'report');
const muted=JSON.parse(JSON.stringify(v));muted.view.tasks=[];muted.view.components.tasks.status='error';
const u=M.buildBoard(muted,0);out.unknown_counts=u.columns.map(c=>c.count);
const other=JSON.parse(JSON.stringify(v));const t=JSON.parse(JSON.stringify(other.view.tasks[0]));t.key+='-x';t.state='mystery';other.view.tasks.push(t);
const o=M.buildBoard(other,0);out.other_column=o.columns.filter(c=>c.id==='other').map(c=>c.count);
const normal=M.buildBoard(v,0);out.normal_counts=normal.columns.map(c=>c.count);
console.log(JSON.stringify(out));
"""


def main():
    results = {}
    partial = json.loads((EXAMPLES / "partial/proposal.json").read_text())
    valid = json.loads((EXAMPLES / "valid/implicit.json").read_text())
    first = merge(None, partial, "2026-01-01T00:00:00+00:00")
    second = merge(first, partial, "2026-01-01T00:01:00+00:00")
    normal = merge(None, valid, "2026-01-01T00:00:00+00:00")
    results["merge"] = {
        "fresh_proposal_stale": first["proposals"][0]["stale"],
        "repeat_proposal_stale": second["proposals"][0]["stale"],
        "repeat_proposal_status": second["proposals"][0]["status"],
        "fresh_tasks": len(first["tasks"]),
        "repeat_stale_tasks": sum(1 for t in second["tasks"] if t["stale"]),
        "normal_complete": normal["last_complete_at"] == "2026-01-01T00:00:00+00:00",
        "normal_any_stale": any(x.get("stale") for name in ("proposals", "tasks", "findings", "operations", "opening") for x in normal[name]),
    }
    node = subprocess.run(["node", "-e", NODE, str(ROOT / "src/dsdd_visual/static/model.js"), json.dumps(cases()["implicit"])],
                          capture_output=True, text=True, check=True)
    results["model"] = json.loads(node.stdout)
    (OUT / "f-efectos-colaterales.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
