import json,threading,unittest
from pathlib import Path
from types import SimpleNamespace
from dsdd_visual.cycle import Cycle
from dsdd_visual.runner import Result
ROOT=Path(__file__).resolve().parents[1]
class CycleTests(unittest.TestCase):
 def setUp(self):self.data=json.loads((ROOT/'contract/examples/valid/f2-derived.json').read_text());self.config=SimpleNamespace(dsdd=ROOT,root=ROOT,state_dir=None,interval=10,port=0)
 def test_failure_retains_view_and_persistent_backoff(self):
  values=[Result(self.data,None,0,False,[]),Result(None,'harness-failed',4,False,[])];cycle=Cycle(self.config,runner=lambda *a,**k:values.pop(0));self.assertTrue(cycle.run_once());first=json.loads(cycle.current())['view'];self.assertFalse(cycle.run_once());last=json.loads(cycle.current());self.assertEqual(last['view'],first);self.assertEqual(last['status']['overall'],'failed');self.assertEqual(last['status']['backoff_s'],10)
 def test_no_overlapping_cycles(self):
  started=threading.Event();release=threading.Event()
  def slow(*args,**kwargs):started.set();release.wait(2);return Result(self.data,None,0,False,[])
  cycle=Cycle(self.config,runner=slow);thread=threading.Thread(target=cycle.run_once);thread.start();self.assertTrue(started.wait(1));self.assertFalse(cycle.run_once());self.assertEqual(cycle.refresh()['reason'],'running');release.set();thread.join()

 def test_identity_change_preserves_previous_units_as_stale(self):
  altered=json.loads(json.dumps(self.data));altered['product']['name']='other';values=[Result(self.data,None,0,False,[]),Result(altered,None,0,False,[])];cycle=Cycle(self.config,runner=lambda *a,**k:values.pop(0));self.assertTrue(cycle.run_once());first=json.loads(cycle.current())['view'];self.assertFalse(cycle.run_once());last=json.loads(cycle.current());self.assertEqual(last['status']['last_cycle']['error_code'],'product-identity-changed');self.assertEqual(last['view']['product'],first['product']);self.assertTrue(all(x['stale'] for x in last['view']['tasks']))
 def test_unsupported_version_rejected_before_merge(self):
  from unittest import mock
  invalid=json.loads(json.dumps(self.data));invalid['schema']['version']=10;cycle=Cycle(self.config,runner=lambda *a,**k:Result(invalid,None,0,False,[]))
  with mock.patch('dsdd_visual.cycle.merge') as fn:self.assertFalse(cycle.run_once());fn.assert_not_called()
  self.assertEqual(json.loads(cycle.current())['status']['last_cycle']['error_code'],'schema-unsupported')
 def test_backoff_caps_and_success_resets(self):
  failure=Result(None,'harness-failed',4,False,[]);cycle=Cycle(self.config,runner=lambda *a,**k:failure)
  for expected in (10,20,40,60,60):self.assertFalse(cycle.run_once());self.assertEqual(cycle.backoff,expected)
  cycle.runner=lambda *a,**k:Result(self.data,None,0,False,[]);self.assertTrue(cycle.run_once());self.assertEqual(cycle.backoff,0)
 def test_refresh_rate_limit(self):
  cycle=Cycle(self.config,runner=lambda *a,**k:Result(self.data,None,0,False,[]));self.assertTrue(cycle.refresh()['accepted']);self.assertEqual(cycle.refresh()['reason'],'too-soon')
 def test_unreadable_proposal_is_partial_and_not_reported_as_kept_data(self):
  data=json.loads((ROOT/'contract/examples/partial/proposal.json').read_text());cycle=Cycle(self.config,runner=lambda *a,**k:Result(data,None,0,False,[]));self.assertTrue(cycle.run_once())
  published=json.loads(cycle.current());codes=[n['code'] for n in published['status']['notices']]
  self.assertEqual(published['status']['overall'],'partial');self.assertIn('unreadable-proposals',codes);self.assertNotIn('stale-units',codes)
  self.assertEqual(published['view']['proposals'][0]['status'],'error');self.assertFalse(published['view']['proposals'][0]['stale'])

