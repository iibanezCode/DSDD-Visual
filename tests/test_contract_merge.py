import copy,json,unittest
from pathlib import Path
from dsdd_visual.contract import ContractError,validate
from dsdd_visual.merge import merge
ROOT=Path(__file__).resolve().parents[1]
class ContractMergeTests(unittest.TestCase):
 def setUp(self):self.data=json.loads((ROOT/'contract/examples/valid/f2-derived.json').read_text())
 def test_valid_and_partial_examples(self):
  for category in ('valid','partial'):
   for path in (ROOT/'contract/examples'/category).glob('*.json'):
    with self.subTest(path=path.name):
     value=json.loads(path.read_text());validate(value)
     if value['proposals'] is not None:merge(None,value,'first')
 def test_unsupported_version_and_duplicate(self):
  data=copy.deepcopy(self.data);data['schema']['version']=10
  with self.assertRaises(ContractError) as caught:validate(data)
  self.assertEqual(caught.exception.code,'schema-unsupported');data=copy.deepcopy(self.data);data['tasks'].append(copy.deepcopy(data['tasks'][0]))
  with self.assertRaises(ContractError) as caught:validate(data)
  self.assertEqual(caught.exception.code,'contract-duplicate-key')
 def test_task_error_preserves_stage_but_not_derivatives(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);task=data['tasks'][0];task.update(status='error',state=None,commit=None,blockers=None,blockers_incomplete=True,action=None,action_unknown=True,phases=None,plan_status='error',phase_findings=None,operations=None,error={'code':'bad','component':'tasks','scope':'task/x','message':'bad','retryable':False});view=merge(prior,data,'second');old=prior['tasks'][0];new=view['tasks'][0]
  self.assertEqual(new['state'],old['state']);self.assertTrue(new['stage_stale']);self.assertIsNone(new['blockers']);self.assertFalse(new['blockers_known']);self.assertFalse(new['action_known']);self.assertFalse(new['phases_known']);self.assertEqual(view['tasks'][1]['state'],prior['tasks'][1]['state'])
 def test_proposal_error_preserves_its_tasks_only(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);pid=data['proposals'][0]['id'];data['proposals'][0]={'id':pid,'status':'error','findings_status':'error','error':{'code':'x'}};data['tasks']=[t for t in data['tasks'] if t['proposal']!=pid];view=merge(prior,data,'second');self.assertTrue(view['proposals'][0]['stale']);self.assertEqual([x['key'] for x in view['tasks'] if x['proposal']==pid],[x['key'] for x in prior['tasks'] if x['proposal']==pid]);self.assertTrue(all(x['stale'] for x in view['tasks'] if x['proposal']==pid))
 def test_null_collection_keeps_old_and_empty_removes(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);data['operations']=None;view=merge(prior,data,'second');self.assertEqual(len(view['operations']),len(prior['operations']));self.assertTrue(all(x['stale'] for x in view['operations']));data['operations']=[];data['components']['operations']['errors']=[];self.assertEqual(merge(prior,data,'third')['operations'],[])
 def test_unknown_phases_and_product_identity(self):
  data=copy.deepcopy(self.data);p=next(t for t in data['tasks'] if t['phases'] is not None);p['phases']['blocked_by']=None;view=merge(None,data,'first');phase=next(t for t in view['tasks'] if t['phases'] is not None)['phases'];self.assertIsNone(phase['ready']);self.assertFalse(phase['ready_known']);self.assertTrue(phase['blocked_by_unknown']);data['product']['name']='other'
  with self.assertRaises(ContractError) as caught:merge(view,data,'second')
  self.assertEqual(caught.exception.code,'product-identity-changed')

 def test_unknown_fields_are_ignored_and_future_ready_is_explicit(self):
  data=copy.deepcopy(self.data);data['tasks'][0]['unknown_extra']='ignored';phase=next(t for t in data['tasks'] if t['phases'] is not None)['phases'];phase['ready']=['future'];view=merge(None,data,'first');self.assertNotIn('unknown_extra',view['tasks'][0]);phase=next(t for t in view['tasks'] if t['phases'] is not None)['phases'];self.assertEqual(phase['ready'],['future']);self.assertTrue(phase['ready_known'])
 def test_authoritative_absence_removes_task(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);removed=data['tasks'].pop();view=merge(prior,data,'second');self.assertNotIn(removed['key'],[t['key'] for t in view['tasks']])

 def test_each_collection_rejects_duplicate_identity(self):
  for name in ('proposals','tasks','findings','operations','opening'):
   data=copy.deepcopy(self.data);self.assertTrue(data[name],name);data[name].append(copy.deepcopy(data[name][0]))
   with self.subTest(name=name),self.assertRaises(ContractError) as caught:validate(data)
   self.assertEqual(caught.exception.code,'contract-duplicate-key')
 def test_unstable_snapshot_does_not_advance_last_complete(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);data['consistency'].update(stable=False,changed=['state/operations']);result=merge(prior,data,'second');self.assertEqual(result['last_complete_at'],'first');self.assertFalse(result['consistency']['stable'])
 def test_findings_error_preserves_old_finding_and_unknown_blockers(self):
  prior=merge(None,self.data,'first');data=copy.deepcopy(self.data);pid=data['proposals'][0]['id'];data['proposals'][0]['findings_status']='error';data['findings']=[f for f in data['findings'] if f['proposal']!=pid]
  for task in data['tasks']:
   if task['proposal']==pid:task.update(blockers=None,blockers_incomplete=True,action=None,action_unknown=True,phase_findings=None)
  view=merge(prior,data,'second');self.assertTrue(all(not t['blockers_known'] and t['blockers'] is None for t in view['tasks'] if t['proposal']==pid));self.assertTrue(all(f['stale'] for f in view['findings'] if f['proposal']==pid))
 def test_list_elements_are_validated(self):
  for field,bad in (('blockers',[None]),('operations',[3]),('phase_findings',[{}])):
   with self.subTest(field=field):
    data=copy.deepcopy(self.data);data['tasks'][0][field]=bad
    with self.assertRaises(ContractError) as caught:validate(data)
    self.assertEqual(caught.exception.code,'contract-invalid')
 def test_previously_readable_proposal_that_breaks_is_reported_as_error_with_kept_data(self):
  broken=copy.deepcopy(self.data);broken['proposals'][0]['status']='error';broken['proposals'][0]['error']={'code':'proposal-unreadable','component':'proposals','scope':'proposal/'+broken['proposals'][0]['id'],'message':'base sin fijar','retryable':False}
  first=merge(None,self.data,'first');second=merge(first,broken,'second');row=second['proposals'][0]
  self.assertEqual(row['status'],'error');self.assertTrue(row['stale']);self.assertEqual(row['error']['message'],'base sin fijar')
  self.assertTrue(all(t['stale'] for t in second['tasks'] if t['proposal']==row['id']))

