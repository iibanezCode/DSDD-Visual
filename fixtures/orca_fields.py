#!/usr/bin/env python3
"""Inventory Orca metadata keys without emitting conversation text."""
import json, subprocess
orca='/Applications/Orca.app/Contents/Resources/bin/orca'
def call(*args):
    p=subprocess.run([orca,*args,'--json'],capture_output=True,text=True)
    return json.loads(p.stdout)
def shape(obj):
    if isinstance(obj,dict): return {k:shape(v) for k,v in obj.items()}
    if isinstance(obj,list):
        return [shape(x) for x in obj[:1]]
    return type(obj).__name__
agents=call('agent','list'); terminals=call('terminal','list')
result={'agent_list_shape':shape(agents),'terminal_list_shape':shape(terminals)}
entries=agents.get('result',{}).get('agents',[])
if entries:
    identity=entries[0].get('orcaSessionId')
    if identity: result['agent_show_shape']=shape(call('agent','show',identity))
print(json.dumps(result,indent=2))
