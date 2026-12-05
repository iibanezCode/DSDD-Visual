import json,os,shutil,subprocess,tempfile,unittest
from pathlib import Path
from support.view_cases import cases
ROOT=Path(__file__).resolve().parents[1]
class ModelJsTests(unittest.TestCase):
 def test_model_in_node(self):
  node=shutil.which('node');self.assertIsNotNone(node,'Node.js es necesario para las pruebas del modelo web')
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'cases.json';path.write_text(json.dumps(cases()));p=subprocess.run([node,'--test',str(ROOT/'tests/js/model.test.js')],env=dict(os.environ,DSDD_CASES=str(path)),capture_output=True,text=True,cwd=ROOT);self.assertEqual(p.returncode,0,p.stdout+'\n'+p.stderr)
