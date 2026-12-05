import unittest
from support.view_cases import cases
class ViewCasesTests(unittest.TestCase):
 def test_cases_have_real_contract(self):
  for name,case in cases().items():
   with self.subTest(name=name):self.assertEqual(set(case),{'generation','published_at','status','view','report'});self.assertIsNotNone(case['view'])
