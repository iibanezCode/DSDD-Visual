import io,json,tempfile,unittest
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from dsdd_visual import cli
from dsdd_visual.runner import Result

DISCOVERY='{"error": "Cannot discover a DSDD product. Use --root or run setup.", "exit_code": 3}'
MULTIPLE='{"error": "Multiple products match. Select --root: /a, /b", "exit_code": 3}'
MANIFEST='{"error": "fitos-docs: use one platform per product repository", "exit_code": 2}'
class ScopeFailureTests(unittest.TestCase):
 def test_explicit_root_without_product_ends_the_process(self):
  with tempfile.TemporaryDirectory() as tmp:
   missing=Result(None,'harness-failed',2,False,[],'{"error": "Missing x/product.yaml", "exit_code": 2}')
   self.assertTrue(cli.scope_failure(missing,SimpleNamespace(root=tmp)))
   (Path(tmp)/'product.yaml').write_text('schema: 99\n')
   self.assertFalse(cli.scope_failure(missing,SimpleNamespace(root=tmp)))
   self.assertFalse(cli.scope_failure(missing,SimpleNamespace(root=None)))
 def test_only_discovery_failures_end_the_process(self):
  self.assertTrue(cli.scope_failure(Result(None,'harness-failed',3,False,[],DISCOVERY)))
  self.assertTrue(cli.scope_failure(Result(None,'harness-failed',3,False,[],MULTIPLE)))
  for result in (Result(None,'harness-failed',2,False,[],MANIFEST),Result(None,'harness-failed',4,False,[],'{}'),Result(None,'visor-timeout',None,True,[],''),Result(None,'json-invalid',0,True,[],'x'),Result(None,'runner-unavailable',None,True,[],''),None):
   with self.subTest(result=result):self.assertFalse(cli.scope_failure(result))
class FirstCycleTests(unittest.TestCase):
 def run_main(self,result):
  with tempfile.TemporaryDirectory() as tmp:
   (Path(tmp)/'scripts').mkdir();(Path(tmp)/'scripts/workflow.py').write_text('')
   config=SimpleNamespace(dsdd=Path(tmp),root=None,state_dir=None,interval=10,port=0)
   served=[]
   class FakeCycle:
    def __init__(self,*a,**k):self.last_result=result;self.stop_event=mock.Mock();self.wake=mock.Mock()
    def run_once(self):return False
    def current(self):return json.dumps({'report':{'markdown':'informe'},'status':{'last_cycle':{'exit_code':result.exit_code,'error_code':result.code}}})
    def start(self):served.append('start')
    def stop(self):pass
   class FakeServer:
    server_address=('127.0.0.1',1)
    def __init__(self,*a,**k):pass
    def serve_forever(self,**k):served.append('serve')
    def shutdown(self):pass
    def server_close(self):pass
   errors=io.StringIO()
   with mock.patch.object(cli,'load',return_value=config),mock.patch.object(cli.shutil,'which',return_value='/usr/bin/uv'),mock.patch.object(cli,'Cycle',FakeCycle),mock.patch.object(cli,'Server',FakeServer),mock.patch.object(cli.signal,'signal'),redirect_stderr(errors):code=cli.main([])
  return code,served,errors.getvalue()
 def test_identified_product_failure_keeps_service_and_retries(self):
  code,served,errors=self.run_main(Result(None,'harness-failed',2,False,[],MANIFEST))
  self.assertEqual(code,0);self.assertEqual(served,['start','serve']);self.assertIn('sigue y reintenta',errors)
 def test_discovery_failure_exits_with_the_harness_code(self):
  code,served,errors=self.run_main(Result(None,'harness-failed',3,False,[],DISCOVERY))
  self.assertEqual(code,3);self.assertEqual(served,[])
