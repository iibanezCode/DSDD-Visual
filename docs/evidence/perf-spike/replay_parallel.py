"""Record the distinct git calls of one memoized status cycle and replay them sequentially vs in a thread pool.
Usage: python replay_parallel.py FIXTURE_DIR"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
DSDD = Path(os.environ.get("DSDD", "/Users/igoribanez/Documents/Personal/DSDD"))
sys.path.insert(0, str(DSDD / "src")); sys.dont_write_bytecode = True
from dsdd import git, proposals, queries, tasks, workspace
from dsdd.storage import Store
fx = Path(sys.argv[1]); store = Store(fx / "state")
product = workspace.discover(Path.cwd(), store, explicit=fx / "docs")
real = git.run; seen = {}; cache = {}
def rec(path, *args, data=None, check=True):
    k = (str(path), args, data, check)
    if k not in cache: cache[k] = real(path, *args, data=data, check=check); seen[k] = 1
    return cache[k]
of, ot = proposals.findings, tasks.task_status; fc, tc = {}, {}
def fnd(p, pr):
    if pr.id not in fc: fc[pr.id] = of(p, pr)
    return fc[pr.id]
proposals.findings = fnd
def ts(p, pr, t, r):
    k = (pr.id, t, r.name)
    if k not in tc: tc[k] = ot(p, pr, t, r)
    return tc[k]
tasks.task_status = ts
git.run = rec; queries.status(product, store, None, None, None); git.run = real
calls = list(seen)
def go(k): real(k[0], *k[1], data=k[2], check=False)
t = time.perf_counter(); [go(k) for k in calls]; seq = time.perf_counter() - t
out = {"distinct_calls": len(calls), "sequential_s": round(seq, 2)}
for w in (4, 8, 12):
    t = time.perf_counter()
    with ThreadPoolExecutor(w) as ex: list(ex.map(go, calls))
    out[f"threads_{w}_s"] = round(time.perf_counter() - t, 2)
print(out)
