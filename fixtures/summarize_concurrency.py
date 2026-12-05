#!/usr/bin/env python3
"""Summarize collected JSONL without changing the raw observations."""
import collections, json, sys
from pathlib import Path
result={}
for path in map(Path,sys.argv[1:]):
    groups=collections.defaultdict(list)
    for line in path.read_text().splitlines():
        row=json.loads(line); groups[row['case']].append(row)
    for case,rows in groups.items():
        counts=collections.Counter(row['classification'] for row in rows); errors=sorted({json.dumps(x['observed'].get('value',x['observed'].get('error')),ensure_ascii=False) for x in rows if x['classification']=='error'})
        result[case]={'file':str(path),'n':len(rows),'total_calls':rows[0].get('total_calls'),'counts':dict(counts),'rates':{k:v/len(rows) for k,v in counts.items()},'distinct_errors':errors,'mixed_barriers':[x.get('barrier') for x in rows if x['classification']=='mixto']}
print(json.dumps(result,indent=2,ensure_ascii=False))
