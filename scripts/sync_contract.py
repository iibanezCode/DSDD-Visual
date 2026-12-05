#!/usr/bin/env python3
"""Copy or verify the pinned snapshot contract from DSDD Git objects."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DSDD=Path('/Users/igoribanez/Documents/Personal/DSDD')
PIN=json.loads((ROOT/'compat/dsdd.json').read_text())['sha']
def git(*args):return subprocess.check_output(['git','-C',str(DSDD),*args])
def main():
 global DSDD
 p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');p.add_argument('--dsdd',type=Path,default=DSDD);p.add_argument('--sha',default=PIN);args=p.parse_args();DSDD=args.dsdd
 names=git('ls-tree','-r','--name-only',args.sha,'--','reference/snapshot-schema.json','reference/snapshot-examples','tests/snapshot_schema_support.py').decode().splitlines(); failures=[]; entries={}
 for name in names:
  target=ROOT/('contract/schema.json' if name=='reference/snapshot-schema.json' else 'tests/support/contract_validator.py' if name=='tests/snapshot_schema_support.py' else 'contract/examples/'+name.removeprefix('reference/snapshot-examples/'))
  content=git('show',f'{args.sha}:{name}');entries[str(target.relative_to(ROOT))]=hashlib.sha256(content).hexdigest()
  if args.check:
   if not target.is_file() or target.read_bytes()!=content:failures.append(str(target))
  else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
 sums=''.join(f'{v}  {k}\n' for k,v in sorted(entries.items()));meta={'sha':args.sha,'cierre':None,'auditado':False,'schema_sha256':entries['contract/schema.json']}
 if args.check:
  if (ROOT/'contract/SHA256SUMS').read_text()!=sums:failures.append('contract/SHA256SUMS')
  if json.loads((ROOT/'compat/dsdd.json').read_text())!=meta:failures.append('compat/dsdd.json')
 else:
  (ROOT/'contract/SHA256SUMS').write_text(sums);(ROOT/'compat/dsdd.json').write_text(json.dumps(meta,indent=2)+'\n')
 if failures:print('mismatch: '+', '.join(failures),file=sys.stderr);return 1
 print(f'{len(entries)} pinned files match {args.sha}');return 0
if __name__=='__main__':sys.exit(main())
