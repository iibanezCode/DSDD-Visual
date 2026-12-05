import tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from dsdd_visual.report import fence,report
from dsdd_visual.runner import Result
class ReportTests(unittest.TestCase):
 def test_fence_and_bounded_report(self):
  s=fence('```\n<script>\x00');self.assertTrue(s.startswith('````\n'));self.assertNotIn('\x00',s)
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'product.yaml').write_text('fixture');cfg=SimpleNamespace(root=root,dsdd=root,state_dir=root/'state');r=Result(None,'harness-failed',3,False,['uv','x'],stderr='x'*100000);value=report(cfg,r,cwd=root);text=value['markdown'];self.assertIn('solo lectura',text);self.assertIn('product.yaml',text);self.assertIn('[recortado]',text);self.assertLess(len(text),30001)
