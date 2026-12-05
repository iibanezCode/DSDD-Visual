"""Percentiles count every failed cycle as exceeding the limit."""
import importlib.util
from pathlib import Path
import unittest
spec=importlib.util.spec_from_file_location('measure_cycle',Path(__file__).resolve().parents[1]/'scripts/measure_cycle.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class PercentileTests(unittest.TestCase):
 def test_nearest_rank_for_30_and_60(self):
  for n,expected in ((30,29),(60,57)):
   rows=[{'wall_s':i,'ok':True} for i in range(1,n+1)]
   self.assertEqual(module.summary(rows)['p95_s'],expected)
 def test_fast_failure_counts_over_limit(self):
  result=module.summary([{'wall_s':1,'ok':False},{'wall_s':2,'ok':True}])
  self.assertEqual(result['over_10_s'],1);self.assertEqual(result['failures'],1)
