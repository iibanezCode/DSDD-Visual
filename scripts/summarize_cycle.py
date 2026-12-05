#!/usr/bin/env python3
"""Summarize every recorded cycle with nearest-rank p95."""
import argparse,json,math,statistics
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('inputs',nargs='+',type=Path);args=p.parse_args();rows=[]
for path in args.inputs:
 for line in path.read_text().splitlines():
  if line.strip():rows.append(json.loads(line))
if not rows:raise SystemExit('No hay ciclos')
values=sorted(row['wall_s'] if row['ok'] else max(10.000001,row['wall_s']) for row in rows);n=len(values)
print(json.dumps({'n':n,'median_s':statistics.median(values),'p95_s':values[math.ceil(.95*n)-1],'max_s':values[-1],'over_10_s':sum(x>10 for x in values),'failures':sum(not x['ok'] for x in rows)},indent=2))
