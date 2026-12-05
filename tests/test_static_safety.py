import re,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'src/dsdd_visual/static'
class StaticSafetyTests(unittest.TestCase):
 def test_no_html_interpretation_or_inline_handlers(self):
  banned=[r'innerHTML',r'outerHTML',r'insertAdjacentHTML',r'document\.write',r'DOMParser',r'createContextualFragment',r'\beval\s*\(',r'new\s+Function',r'javascript:',r'\son\w+\s*=',r'\sstyle\s*=']
  for p in ROOT.iterdir():
   if p.suffix not in ('.html','.js','.css'):continue
   text=p.read_text()
   for pattern in banned:
    with self.subTest(file=p.name,pattern=pattern):self.assertIsNone(re.search(pattern,text,re.I),f'{p.name}: {pattern}')
  html=(ROOT/'index.html').read_text();self.assertNotRegex(html,r'<script(?![^>]+src=)[^>]*>');self.assertNotRegex(html,r'<style\b')
