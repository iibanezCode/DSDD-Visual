"""Measure `workflow.py status` cycles on a fixture built by build_fixture.py (read-only).
Usage: python measure.py FIXTURE_DIR [RUNS]"""
import json, os, subprocess, sys, time, hashlib, statistics
from pathlib import Path
DSDD = Path(os.environ.get("DSDD", "/Users/igoribanez/Documents/Personal/DSDD"))
fx = Path(sys.argv[1]); runs = int(sys.argv[2]) if len(sys.argv) > 2 else 5
env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
def snap():
    h = hashlib.sha256(); n = 0
    for root in (fx / "docs/.git", fx / "server/.git", fx / "client/.git", fx / "state"):
        for d, _, fs in os.walk(root):
            if "/locks" in d: continue
            for f in sorted(fs):
                p = os.path.join(d, f); st = os.lstat(p); h.update(f"{p}{st.st_size}{st.st_mtime_ns}".encode()); n += 1
    return h.hexdigest()[:12], n
cmd = [str(DSDD / ".venv/bin/python"), str(DSDD / "scripts/workflow.py"), "--root", str(fx / "docs"), "--state-dir", str(fx / "state"), "--json", "status"]
before = snap(); times = []
for _ in range(runs):
    t = time.perf_counter(); r = subprocess.run(cmd, capture_output=True, text=True, env=env); times.append(time.perf_counter() - t)
    assert r.returncode == 0, r.stdout[:300] + r.stderr[:300]
d = json.loads(r.stdout)
states = {}
for t in d["tasks"]: states[t["state"]] = states.get(t["state"], 0) + 1
print(json.dumps({"fixture": fx.name, "tasks": len(d["tasks"]), "states": states, "findings": len(d["findings"]),
                  "runs_s": [round(x, 2) for x in times], "median_s": round(statistics.median(times), 2),
                  "unchanged": before == snap(), "json_bytes": len(r.stdout)}))
