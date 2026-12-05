import os
import sqlite3
from pathlib import Path

_default_db = Path(__file__).resolve().parent.parent / "orchestra.db"
_data_dir = os.environ.get("ORCHESTRA_DATA_DIR")
if _data_dir:
    Path(_data_dir).mkdir(parents=True, exist_ok=True)
DB = Path(_data_dir) / "orchestra.db" if _data_dir else _default_db
def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c
def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS providers(
          id TEXT PRIMARY KEY,name TEXT,kind TEXT,base_url TEXT,model TEXT,api_key TEXT,
          external INTEGER,free_tier INTEGER,quota_remaining REAL,quota_source TEXT,
          enabled INTEGER DEFAULT 1,priority INTEGER DEFAULT 100);
        CREATE TABLE IF NOT EXISTS tasks(
          id TEXT PRIMARY KEY,prompt TEXT,status TEXT,result TEXT,provider TEXT,error TEXT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS executions(
          id INTEGER PRIMARY KEY,task_id TEXT,provider TEXT,status TEXT,detail TEXT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
