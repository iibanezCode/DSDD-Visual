from pathlib import Path
import unittest
class ApiDocTests(unittest.TestCase):
 def test_static_routes_documented(self):
  text=(Path(__file__).resolve().parents[1]/'docs/api.md').read_text()
  for name in ('app.css','model.js','render.js','status.js','favicon.svg','/api/snapshot','/api/refresh'):self.assertIn(name,text)
