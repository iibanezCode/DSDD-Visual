#!/usr/bin/env python3
"""Count only session metadata; immutable SQLite ignores the WAL."""
import json, sqlite3
from pathlib import Path
db=(Path.home()/'.local/share/opencode/opencode.db').as_uri()+'?immutable=1'
connection=sqlite3.connect(db,uri=True)
row=connection.execute('select count(*), count(id), count(directory), count(time_created) from session_v2').fetchone()
print(json.dumps({'table':'session_v2','total':row[0],'id':row[1],'directory':row[2],'time_created':row[3],'mode':'immutable: WAL not included'},indent=2))
