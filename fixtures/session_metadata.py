#!/usr/bin/env python3
"""Count session metadata files without reading their content."""
import json
from pathlib import Path
roots={'claude':Path.home()/'.claude/projects','codex':Path.home()/'.codex/sessions','opencode':Path.home()/'.local/share/opencode'}
result={}
for name,root in roots.items():
    dirs=[p for p in root.iterdir() if p.is_dir()] if root.exists() else []
    result[name]={'exists':root.exists(),'directories':len(dirs),'latest_directory_mtime_ns':max((p.stat().st_mtime_ns for p in dirs),default=None)}
codex=roots['codex']; metadata=0; cwd=0; session_id=0
if codex.exists():
    for path in codex.rglob('*.jsonl'):
        try:
            with path.open() as stream: first=stream.readline()
            if '"session_meta"' not in first: continue
            data=json.loads(first)
            if data.get('type')!='session_meta': continue
            metadata+=1; payload=data.get('payload',{}); cwd+=bool(payload.get('cwd')); session_id+=bool(payload.get('id'))
        except (OSError,ValueError): continue
result['codex']['session_meta_records']=metadata; result['codex']['with_cwd']=cwd; result['codex']['with_id']=session_id
print(json.dumps(result,indent=2))
