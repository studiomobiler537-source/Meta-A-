"""SQLite-backed durable job queue shared by API and standalone worker."""
from __future__ import annotations
import json, sqlite3, uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from .config import DB_PATH

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

@contextmanager
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH, timeout=30)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA foreign_keys=ON")
    try:
        yield db
    finally:
        db.close()

def initialize() -> None:
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS jobs (
          id TEXT PRIMARY KEY, prompt TEXT NOT NULL, duration_seconds INTEGER NOT NULL,
          aspect_ratio TEXT NOT NULL, references_json TEXT NOT NULL,
          status TEXT NOT NULL, progress REAL NOT NULL DEFAULT 0,
          stage TEXT NOT NULL, message TEXT NOT NULL, output_path TEXT,
          error TEXT, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )""")
        db.execute("CREATE INDEX IF NOT EXISTS jobs_status_created ON jobs(status, created_at)")

def create_job(prompt: str, duration_seconds: int, aspect_ratio: str, references: list[str]) -> dict[str, Any]:
    initialize()
    job_id = uuid.uuid4().hex
    stamp = now()
    with connect() as db:
        db.execute("""INSERT INTO jobs
        (id,prompt,duration_seconds,aspect_ratio,references_json,status,progress,stage,message,created_at,updated_at)
        VALUES (?,?,?,?,?,'queued',0,'Aguardando','Na fila persistente do motor.',?,?)""",
        (job_id,prompt,duration_seconds,aspect_ratio,json.dumps(references),stamp,stamp))
    return get_job(job_id)

def get_job(job_id: str) -> dict[str, Any] | None:
    initialize()
    with connect() as db:
        row = db.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
    return _serialize(row) if row else None

def list_jobs(limit: int = 30) -> list[dict[str, Any]]:
    initialize()
    with connect() as db:
        rows = db.execute("SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [_serialize(row) for row in rows]

def claim_next() -> dict[str, Any] | None:
    initialize()
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT * FROM jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
        if not row:
            db.commit()
            return None
        stamp = now()
        db.execute("UPDATE jobs SET status='preparing',stage='Preparando',message='Worker iniciou a tarefa.',updated_at=? WHERE id=? AND status='queued'", (stamp,row["id"]))
        db.commit()
    return get_job(row["id"])

def update_job(job_id: str, *, status: str | None = None, progress: float | None = None,
               stage: str | None = None, message: str | None = None,
               output_path: str | None = None, error: str | None = None) -> None:
    fields, values = [], []
    for key, value in (("status",status),("progress",progress),("stage",stage),("message",message),("output_path",output_path),("error",error)):
        if value is not None:
            fields.append(f"{key}=?"); values.append(value)
    if not fields: return
    fields.append("updated_at=?"); values.extend([now(),job_id])
    with connect() as db:
        db.execute(f"UPDATE jobs SET {', '.join(fields)} WHERE id=?", values)

def recover_interrupted() -> int:
    """Requeue jobs left mid-run after a power loss/restart; completed jobs stay untouched."""
    initialize()
    with connect() as db:
        cursor = db.execute("""UPDATE jobs SET status='queued',progress=0,stage='Retomando',
          message='O motor foi reiniciado; tarefa recolocada na fila.',updated_at=?
          WHERE status IN ('preparing','generating','assembling')""", (now(),))
        return cursor.rowcount

def _serialize(row: sqlite3.Row) -> dict[str, Any]:
    return {"job_id":row["id"],"prompt":row["prompt"],"duration_seconds":row["duration_seconds"],
      "aspect_ratio":row["aspect_ratio"],"reference_images":json.loads(row["references_json"]),
      "status":row["status"],"progress":row["progress"],"stage":row["stage"],"message":row["message"],
      "output_path":row["output_path"],"error":row["error"],"created_at":row["created_at"],"updated_at":row["updated_at"]}
