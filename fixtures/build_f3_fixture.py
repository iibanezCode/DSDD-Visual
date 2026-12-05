#!/usr/bin/env python3
"""Run the frozen F0 generator with F3-only scratch roots."""
from pathlib import Path
source=Path(__file__).with_name('build_fixture.py')
text=source.read_text().replace('/private/tmp/dsdd-visual-f0-val','/private/tmp/dsdd-visual-f3-val').replace('/private/tmp/dsdd-visual-f0','/private/tmp/dsdd-visual-f3')
exec(compile(text,str(source),'exec'),{'__name__':'__main__','__file__':str(source)})
