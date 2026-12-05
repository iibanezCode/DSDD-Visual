import re,unittest
from pathlib import Path
CSS=(Path(__file__).resolve().parents[1]/'src/dsdd_visual/static/app.css').read_text()
def luminance(color):
 rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)];linear=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb];return .2126*linear[0]+.7152*linear[1]+.0722*linear[2]
def contrast(a,b):
 x,y=sorted((luminance(a),luminance(b)));return (y+.05)/(x+.05)
class ContrastTests(unittest.TestCase):
 def test_light_and_dark_token_contrast(self):
  blocks=re.findall(r':root\s*\{([^}]+)\}',CSS);self.assertGreaterEqual(len(blocks),2)
  for block in blocks[:2]:
   values=dict(re.findall(r'--([\w-]+):\s*(#[0-9a-fA-F]{6})',block))
   for fg,bg,limit in [('text','surface',4.5),('text','page',4.5),('muted','surface',4.5),('muted','page',4.5),('muted','surface-alt',4.5),('accent','surface',4.5),('warning','surface',4.5),('danger','surface',4.5),('success','surface',4.5),('border','surface',3),('focus','surface',3)]:
    with self.subTest(fg=fg,bg=bg,colors=(values.get(fg),values.get(bg))):self.assertGreaterEqual(contrast(values[fg],values[bg]),limit)
