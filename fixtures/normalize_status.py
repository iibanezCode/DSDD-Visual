#!/usr/bin/env python3
"""Normalize volatile IDs, timestamps and the fixture root in JSON text."""
import re, sys
text=sys.stdin.read().replace(sys.argv[1],'<root>')
text=re.sub(r'\b\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)?\b','<ts>',text)
for pattern,label in [(r'\b[0-9a-f]{40}\b','sha'),(r'(?<=-F)[0-9a-f]{32}\b','finding'),(r'\b(?:[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{16})\b','id')]:
    seen={}
    def replace(m):
        value=m.group(); seen.setdefault(value,len(seen)+1); return f'<{label}:{seen[value]}>'
    text=re.sub(pattern,replace,text,flags=re.I)
print(text,end='')
