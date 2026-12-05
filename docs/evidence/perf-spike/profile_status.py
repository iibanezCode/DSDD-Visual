"""Profile queries.status in-process on a fixture and estimate the effect of in-cycle memoization.
Monkeypatches only in this process; DSDD sources and the fixture are not modified.
Usage: python profile_status.py FIXTURE_DIR"""
import cProfile, collections, io, os, pstats, subprocess, sys, time
from pathlib import Path
DSDD = Path(os.environ.get("DSDD", "/Users/igoribanez/Documents/Personal/DSDD"))
sys.path.insert(0, str(DSDD / "src")); sys.dont_write_bytecode = True
from dsdd import git, proposals, queries, tasks, workspace
from dsdd.storage import Store

fx = Path(sys.argv[1]); store = Store(fx / "state")
product = workspace.discover(Path.cwd(), store, explicit=fx / "docs")
real_run = git.run
stats = {"calls": 0, "seconds": 0.0, "by_cmd": collections.Counter(), "distinct": set()}

def counting(path, *args, data=None, check=True):
    t = time.perf_counter(); stats["calls"] += 1; stats["by_cmd"][args[0]] += 1
    stats["distinct"].add((str(path), args, data))
    try: return real_run(path, *args, data=data, check=check)
    finally: stats["seconds"] += time.perf_counter() - t

def run_once(label, patch=None):
    git.run = counting
    for k in ("calls", "seconds"): stats[k] = 0
    stats["by_cmd"].clear(); stats["distinct"].clear()
    undo = patch() if patch else (lambda: None)
    t = time.perf_counter(); result = queries.status(product, store, None, None, None); wall = time.perf_counter() - t
    undo(); git.run = real_run
    print(f"{label:34s} wall={wall:6.2f}s git_calls={stats['calls']:6d} distinct={len(stats['distinct']):5d} "
          f"git_time={stats['seconds']:6.2f}s tasks={len(result['tasks'])}", flush=True)
    return result

def memo_findings():
    orig = proposals.findings; cache = {}
    def f(p, proposal):
        key = proposal.id
        if key not in cache: cache[key] = orig(p, proposal)
        return cache[key]
    proposals.findings = f
    return lambda: setattr(proposals, "findings", orig)

def memo_task_status():
    orig = tasks.task_status; cache = {}
    def f(p, proposal, task, repo):
        key = (proposal.id, task, repo.name)
        if key not in cache: cache[key] = orig(p, proposal, task, repo)
        return cache[key]
    tasks.task_status = f
    return lambda: setattr(tasks, "task_status", orig)

def memo_git():
    cache = {}
    def f(path, *args, data=None, check=True):
        key = (str(path), args, data, check)
        if key not in cache: cache[key] = counting(path, *args, data=data, check=check)
        return cache[key]
    git.run = f   # run_once resets git.run to counting afterwards
    return lambda: None

def both():
    u1 = memo_findings(); u2 = memo_task_status()
    return lambda: (u1(), u2())

if not os.environ.get("SKIP_BASELINE"): run_once("baseline")
run_once("memo findings", memo_findings)
run_once("memo findings+task_status", both)
def all_three():
    u = both(); memo_git(); return u
def run_git_memo():
    git.run = None
git.run = counting
# memo of git.run must wrap `counting` inside run_once; do it explicitly:
cache = {}
def cached(path, *args, data=None, check=True):
    key = (str(path), args, data, check)
    if key not in cache: cache[key] = counting(path, *args, data=data, check=check)
    return cache[key]
for k in ("calls", "seconds"): stats[k] = 0
stats["by_cmd"].clear(); stats["distinct"].clear()
u = both(); git.run = cached
t = time.perf_counter(); r = queries.status(product, store, None, None, None); wall = time.perf_counter() - t
u(); git.run = real_run
print(f"{'memo findings+status+git.run':34s} wall={wall:6.2f}s git_calls={stats['calls']:6d} distinct={len(stats['distinct']):5d} git_time={stats['seconds']:6.2f}s", flush=True)

git.run = counting
pr = cProfile.Profile(); pr.enable(); queries.status(product, store, None, None, None); pr.disable(); git.run = real_run
out = io.StringIO(); ps = pstats.Stats(pr, stream=out).sort_stats("cumulative"); ps.print_stats(r"dsdd/(queries|tasks|proposals|git)\.py", 14)
print("\n".join(l for l in out.getvalue().splitlines() if "dsdd" in l or "ncalls" in l))


# Supplementary reads a monitor would add (propose.yaml per proposal, plan.yaml for tasks with a commit)
import yaml
# measure supplementary reads on top of a memoized status result
u = both(); git.run = cached; cache.clear()
result = queries.status(product, store, None, None, None); u(); git.run = real_run
git.run = counting; stats["calls"] = 0; stats["seconds"] = 0
t = time.perf_counter()
heads = product.docs.head(); n_plans = 0
for pid in sorted({r["proposal"] for r in result["tasks"]}):
    yaml.safe_load(git.blob(product.root, heads, f"propose/{pid}/propose.yaml"))
for r in result["tasks"]:
    if r["commit"]:
        repo = product.resolve_repo(r["repo"])
        raw = git.blob(repo.path, r["commit"], tasks.record_path(r["proposal"], r["task"]))
        if raw: yaml.safe_load(raw); n_plans += 1
ops = list((store.path / "operations").glob("*.json"))
print(f"supplementary reads: propose.yaml x{len({r['proposal'] for r in result['tasks']})}, plan.yaml x{n_plans}, "
      f"operation records x{len(ops)}: {time.perf_counter()-t:.2f}s with {stats['calls']} git calls")
git.run = real_run
