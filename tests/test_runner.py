import json,os,signal,sys,tempfile,time,unittest
from pathlib import Path
from dsdd_visual.runner import run_snapshot,budget_for,timeout_for
class RunnerTests(unittest.TestCase):
 def test_timeouts_and_budget(self):
  for interval in (1,10,100,1000):self.assertLess(budget_for(interval),timeout_for(interval))
 def fake(self,root,body):
  path=Path(root)/'fake';path.write_text('#!'+sys.executable+'\n'+body);path.chmod(0o755);return path
 def test_truncated_output_not_accepted(self):
  with tempfile.TemporaryDirectory() as tmp:
   fake=self.fake(tmp,'print("{\\\"schema\\\":")\n');r=run_snapshot(tmp,tmp,tmp,1,executable=fake,timeout=2);self.assertEqual(r.code,'json-invalid');self.assertTrue(r.transient);self.assertIsNone(r.data)
 def test_large_stdout_terminates(self):
  with tempfile.TemporaryDirectory() as tmp:
   fake=self.fake(tmp,'print("x"*100000)\n');r=run_snapshot(tmp,tmp,tmp,1,executable=fake,timeout=2,output_limit=1024);self.assertEqual(r.code,'output-too-large');self.assertIsNone(r.data)
 def test_timeout_terminates_child_group(self):
  with tempfile.TemporaryDirectory() as tmp:
   pid=Path(tmp)/'pid';fake=self.fake(tmp,f'import subprocess,time\np=subprocess.Popen(["sleep","10"])\nopen({str(pid)!r},"w").write(str(p.pid))\nprint("partial",flush=True)\ntime.sleep(10)\n');r=run_snapshot(tmp,tmp,tmp,1,executable=fake,timeout=.5);self.assertEqual(r.code,'visor-timeout');self.assertIsNone(r.data);self.assertEqual(r.stdout,'');number=int(pid.read_text());deadline=time.monotonic()+3
   while time.monotonic()<deadline:
    try:os.kill(number,0)
    except ProcessLookupError:break
    time.sleep(.05)
   else:self.fail('child process survived')
 def test_stderr_is_bounded_and_marked(self):
  with tempfile.TemporaryDirectory() as tmp:
   fake=self.fake(tmp,'import sys\nsys.stderr.write("x"*200000)\nprint("{}")\n');r=run_snapshot(tmp,tmp,tmp,1,executable=fake,timeout=3,stderr_limit=1024);self.assertLess(len(r.stderr),1100);self.assertIn('[stderr truncado]',r.stderr)
