"""Durable SQLite queue shared by API and worker."""
from __future__ import annotations
import json,sqlite3,uuid
from contextlib import contextmanager
from datetime import datetime,timezone
from typing import Any
from .config import DB_PATH
def now(): return datetime.now(timezone.utc).isoformat()
@contextmanager
def connect():
 DB_PATH.parent.mkdir(parents=True,exist_ok=True); db=sqlite3.connect(DB_PATH,timeout=60); db.row_factory=sqlite3.Row
 db.execute("PRAGMA journal_mode=WAL"); db.execute("PRAGMA synchronous=FULL")
 try:
  yield db; db.commit()
 except Exception:
  db.rollback(); raise
 finally: db.close()
def initialize():
 with connect() as db:
  db.execute("""CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,prompt TEXT NOT NULL,duration_seconds INTEGER NOT NULL,aspect_ratio TEXT NOT NULL,references_json TEXT NOT NULL,status TEXT NOT NULL,progress REAL NOT NULL DEFAULT 0,stage TEXT NOT NULL,message TEXT NOT NULL,output_path TEXT,error TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
  db.execute("CREATE INDEX IF NOT EXISTS jobs_status_created ON jobs(status,created_at)")
def create_job(prompt:str,duration_seconds:int,aspect_ratio:str,references:list[Any]):
 initialize(); jid=uuid.uuid4().hex; stamp=now()
 with connect() as db: db.execute("""INSERT INTO jobs(id,prompt,duration_seconds,aspect_ratio,references_json,status,progress,stage,message,created_at,updated_at) VALUES(?,?,?,?,?,'queued',0,'Na fila','Salvo na fila persistente do motor.',?,?)""",(jid,prompt,duration_seconds,aspect_ratio,json.dumps(references,ensure_ascii=False),stamp,stamp))
 return get_job(jid)
def get_job(jid):
 initialize()
 with connect() as db: row=db.execute("SELECT * FROM jobs WHERE id=?",(jid,)).fetchone()
 return _serialize(row) if row else None
def list_jobs(limit=30):
 initialize()
 with connect() as db: rows=db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",(max(1,min(100,limit)),)).fetchall()
 return [_serialize(r) for r in rows]
def claim_next():
 initialize()
 with connect() as db:
  db.execute("BEGIN IMMEDIATE"); row=db.execute("SELECT * FROM jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
  if row is None: return None
  changed=db.execute("UPDATE jobs SET status='preparing',stage='Preparando',message='Worker iniciou a tarefa.',updated_at=? WHERE id=? AND status='queued'",(now(),row["id"])).rowcount
  if changed!=1: return None
 return get_job(row["id"])
def update_job(jid,*,status=None,progress=None,stage=None,message=None,output_path=None,error=None):
 fields=[]; vals=[]
 for k,v in (("status",status),("progress",progress),("stage",stage),("message",message),("output_path",output_path),("error",error)):
  if v is not None: fields.append(k+"=?"); vals.append(v)
 if not fields:return
 fields.append("updated_at=?"); vals.extend([now(),jid])
 with connect() as db: db.execute("UPDATE jobs SET "+", ".join(fields)+" WHERE id=?",vals)
def recover_interrupted():
 initialize()
 with connect() as db:
  cur=db.execute("""UPDATE jobs SET status='queued',progress=0,stage='Retomando',message='O computador ou worker foi reiniciado; tarefa recolocada na fila.',updated_at=? WHERE status IN ('preparing','generating','assembling')""",(now(),))
  return cur.rowcount
def _serialize(r):
 refs=json.loads(r["references_json"])
 return {"job_id":r["id"],"prompt":r["prompt"],"duration_seconds":r["duration_seconds"],"aspect_ratio":r["aspect_ratio"],"references":refs,"reference_images":[x for x in refs if isinstance(x,dict) and x.get("kind")=="image"],"reference_videos":[x for x in refs if isinstance(x,dict) and x.get("kind")=="video"],"status":r["status"],"progress":r["progress"],"stage":r["stage"],"message":r["message"],"output_path":r["output_path"],"error":r["error"],"created_at":r["created_at"],"updated_at":r["updated_at"]}
