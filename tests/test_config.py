import tempfile,unittest
from pathlib import Path
from dsdd_visual.config import load
class ConfigTests(unittest.TestCase):
 def test_precedence_and_unknown_host(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);folder=root/'dsdd-visual';folder.mkdir();(folder/'config.toml').write_text('interval = 8\nport = 1234\ndsdd = "/file"\n');env={'XDG_CONFIG_HOME':tmp,'DSDD_ROOT':'/environment','DSDD_VISUAL_INTERVAL':'9'};value=load(['--interval','11','--dsdd','/flag'],env);self.assertEqual((value.interval,value.port,str(value.dsdd)),(11,1234,'/flag'))
   with self.assertRaises(ValueError):load([],dict(env,DSDD_VISUAL_HOST='0.0.0.0'))
   (folder/'config.toml').write_text('host = "0.0.0.0"\n')
   with self.assertRaises(ValueError):load([],env)
 def test_invalid_ranges(self):
  with tempfile.TemporaryDirectory() as tmp:
   env={'XDG_CONFIG_HOME':tmp,'DSDD_ROOT':'/tmp'}
   for args in (['--interval','0'],['--port','65536']):
    with self.subTest(args=args),self.assertRaises(ValueError):load(args,env)
