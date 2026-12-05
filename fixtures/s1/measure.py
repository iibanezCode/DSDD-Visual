#!/usr/bin/env python3
"""Measure an already opened Orca page. Pass its browserPageId."""
import json, shutil, subprocess, sys
from pathlib import Path
orca='/Applications/Orca.app/Contents/Resources/bin/orca'; page=sys.argv[1]
out=Path('/Users/igoribanez/Documents/Personal/DSDD-Visual/docs/fases/F0/evidencia/s1')
records=[]
def run(*args):
    cmd=[orca,*args,'--json']; p=subprocess.run(cmd,capture_output=True,text=True)
    try: result=json.loads(p.stdout)
    except ValueError: result={'raw':p.stdout,'stderr':p.stderr}
    records.append({'command':cmd,'exit':p.returncode,'response':result})
    return result
run('reload','--page',page)
for width in (600,900,1400):
    run('viewport','--page',page,'--width',str(width),'--height','800')
    run('eval','--page',page,'--expression','document.querySelector("#board").scrollTo(0,0)')
    expr='(()=>{const b=document.querySelector("#board"),h=document.querySelector("thead th:nth-child(2)"),l=document.querySelector("tbody th"),r=b.getBoundingClientRect();return {innerWidth,scrollWidth:b.scrollWidth,clientWidth:b.clientWidth,scrollHeight:b.scrollHeight,clientHeight:b.clientHeight,documentScrollWidth:document.documentElement.scrollWidth,scrollLeft:b.scrollLeft,scrollTop:b.scrollTop,headerTop:h.getBoundingClientRect().top,containerTop:r.top,laneLeft:l.getBoundingClientRect().left,containerLeft:r.left}})()'
    run('eval','--page',page,'--expression',expr)
    run('scroll','--page',page,'--direction','right','--amount','400')
    run('scroll','--page',page,'--direction','down','--amount','400')
    run('eval','--page',page,'--expression',expr)
    run('eval','--page',page,'--expression','document.querySelector("#board").scrollBy(400,400)')
    run('eval','--page',page,'--expression',expr)
    screenshot=run('screenshot','--page',page)
    if screenshot.get('ok'):
        shutil.copyfile(screenshot['result']['path'],out/f'screenshot-{width}.png')
    run('console','--page',page,'--limit','50')
(out/'mediciones.json').write_text(json.dumps(records,indent=2,ensure_ascii=False))
