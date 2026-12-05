"""Build model fixtures through the real F4 contract and merger."""
import json
from pathlib import Path
from dsdd_visual.contract import validate
from dsdd_visual.merge import merge
from support.contract_validator import validate as validate_producer
ROOT=Path(__file__).resolve().parents[2]
def cases():
 schema=json.loads((ROOT/'contract/schema.json').read_text());result={}
 for name,folder,example in (('implicit','valid','implicit'),('f2-derived','valid','f2-derived'),('unreadable-proposal','partial','proposal')):
  data=json.loads((ROOT/'contract/examples'/folder/f'{example}.json').read_text());validate_producer(data,schema);validate(data);view=merge(None,data,'2026-01-01T00:00:00+00:00');result[name]={'generation':1,'published_at':'2026-01-01T00:00:00+00:00','status':{'overall':'ok','last_complete_at':'2026-01-01T00:00:00+00:00','last_cycle':{'ok':True},'cycle_running':False,'slow':False,'interval_s':10,'backoff_s':0,'possibly_inconsistent':False,'notices':[]},'view':view,'report':None}
 return result
if __name__=='__main__':print(json.dumps(cases()))
