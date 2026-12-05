from html.parser import HTMLParser
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=[];self.h1=0;self.html={};self.board={};self.scripts=[];self.links=[];self.metas=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='html':self.html=d
  if tag=='h1':self.h1+=1
  if d.get('id')=='board':self.board=d
  if tag=='script':self.scripts.append(d)
  if tag=='a':self.links.append(d)
  if tag=='meta':self.metas.append(d)
class IndexTests(unittest.TestCase):
 def test_accessible_structure(self):
  p=Parser();p.feed((ROOT/'src/dsdd_visual/static/index.html').read_text());self.assertEqual(p.html.get('lang'),'es');self.assertEqual(p.h1,1);self.assertEqual(len(p.ids),len(set(p.ids)));self.assertEqual(p.links[0].get('href'),'#board');self.assertEqual(p.board.get('role'),'region');self.assertEqual(p.board.get('tabindex'),'0');self.assertTrue(p.board.get('aria-label'));self.assertTrue(any(x.get('name')=='viewport' for x in p.metas));self.assertEqual([x.get('src') for x in p.scripts],['/static/model.js','/static/render.js','/static/status.js']);self.assertTrue(all('defer' in x for x in p.scripts))
