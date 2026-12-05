#!/usr/bin/env python3
"""Measure uv script startup with a disposable cache."""
import json, os, subprocess, sys, time
from pathlib import Path
cache = Path(sys.argv[1] if len(sys.argv) > 1 else '/private/tmp/dsdd-visual-f0/uvcache')
if cache.exists(): sys.exit('Refusing to overwrite existing cache')
env = dict(os.environ, UV_CACHE_DIR=str(cache), PYTHONDONTWRITEBYTECODE='1', DSDD_STATE_DIR='/private/tmp/dsdd-visual-f0/state-uv', DSDD_HOOK_STATE='/private/tmp/dsdd-visual-f0/hooks-uv', TMPDIR='/private/tmp/dsdd-visual-f0/tmp')
script = '/private/tmp/dsdd-visual-f0/baseline/scripts/workflow.py'
results = []
for label, offline in [('cold-offline',True),('cold-online',False)] + [('warm-offline',True)]*5 + [('warm-online',False)]*5:
    cmd = ['uv','run','--script'] + (['--offline'] if offline else []) + [script,'--help']
    start = time.monotonic()
    try:
        p = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=60)
        results.append(dict(label=label, command=cmd, seconds=time.monotonic()-start, exit=p.returncode, stdout=p.stdout, stderr=p.stderr))
    except subprocess.TimeoutExpired:
        results.append(dict(label=label, command=cmd, seconds=time.monotonic()-start, exit=None, stderr='timeout after 60s'))
    if label == 'cold-online' and results[-1]['exit'] != 0: break
print(json.dumps(results, indent=2))
