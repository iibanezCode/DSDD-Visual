#!/usr/bin/env python3
"""Run the frozen F0 fixture generator with F1-only scratch roots."""
from pathlib import Path
source = Path(__file__).with_name("build_fixture.py")
text = source.read_text().replace("/private/tmp/dsdd-visual-f0-val", "/private/tmp/dsdd-visual-f1-val").replace("/private/tmp/dsdd-visual-f0", "/private/tmp/dsdd-visual-f1")
exec(compile(text, str(source), "exec"), {"__name__": "__main__", "__file__": str(source)})
