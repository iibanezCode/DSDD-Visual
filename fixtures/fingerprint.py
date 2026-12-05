#!/usr/bin/env python3
"""Capture read-only F0 environmental fingerprints."""
import hashlib, json, os, subprocess
from pathlib import Path

main = Path('/Users/igoribanez/Documents/Personal/DSDD')
other = Path('/Users/igoribanez/orca/workspaces/DSDD/DSDD-2')
def command(*args):
    p = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return {'exit': p.returncode, 'output': p.stdout.decode(errors='replace')}
def digest(b): return hashlib.sha256(b).hexdigest()
def status(path):
    data = subprocess.check_output(['git', '-C', str(path), 'status', '--porcelain=v1', '--untracked-files=all', '-z'])
    return {'sha256': digest(data), 'entries': data.decode().split('\0')[:-1]}
def inventory(path):
    rows = []
    if path.exists():
        for p in sorted(path.rglob('*')):
            if p.is_file():
                s = p.stat(); rows.append([str(p.relative_to(path)), s.st_size, s.st_mtime_ns])
    data = json.dumps(rows, ensure_ascii=False, separators=(',', ':')).encode()
    return {'count': len(rows), 'sha256': digest(data)}
files = ['docs/workflow.md', 'reference/roles.md', 'docs/skills-roles-model.md']
result = {'main_head': command('git','-C',str(main),'rev-parse','HEAD'), 'main_status': status(main),
          'other_status': status(other), 'other_files': {f: digest((other/f).read_bytes()) for f in files},
          'branches': command('git','-C',str(main),'branch','-a','-vv'),
          'worktrees': command('git','-C',str(main),'worktree','list','--porcelain'),
          'state': inventory(Path.home()/'.local/state/dsdd'), 'cache': inventory(Path.home()/'.cache/dsdd'),
          'suite_resources_count': len(list(Path('/tmp/dsdd-suite-resources-'+str(os.getuid())).iterdir())),
          'git': command('git','--version'), 'uv': command('uv','--version'),
          'python': command(str(main/'.venv/bin/python'),'--version'), 'os': command('sw_vers'),
          'cpu': command('sysctl','-n','machdep.cpu.brand_string','hw.ncpu')}
print(json.dumps(result, indent=2, ensure_ascii=False))
