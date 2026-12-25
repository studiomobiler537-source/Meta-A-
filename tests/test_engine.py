from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import video_engine.engine as engine

def test_queue_persists_and_claims_one_job(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "DB_PATH", tmp_path / "queue.sqlite3")
    created = engine.create_job("A tiny test film with a clear beginning and end.", 5, "16:9", [])
    assert created["status"] == "queued"
    claimed = engine.claim_next()
    assert claimed["job_id"] == created["job_id"]
    assert claimed["status"] == "preparing"
    assert engine.claim_next() is None

def test_interrupted_job_is_requeued(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "DB_PATH", tmp_path / "queue.sqlite3")
    job = engine.create_job("A second test film with a clear beginning and end.", 5, "16:9", [])
    engine.claim_next()
    recovered = engine.recover_interrupted()
    assert recovered == 1
    restored = engine.get_job(job["job_id"])
    assert restored["status"] == "queued"
    assert restored["progress"] == 0

def test_completed_job_is_not_requeued(tmp_path, monkeypatch):
    monkeypatch.setattr(engine, "DB_PATH", tmp_path / "queue.sqlite3")
    job = engine.create_job("A third test film with a clear beginning and end.", 5, "16:9", [])
    engine.claim_next()
    engine.update_job(job["job_id"], status="completed", progress=100, output_path="/tmp/final.mp4")
    assert engine.recover_interrupted() == 0
    assert engine.get_job(job["job_id"])["status"] == "completed"

def test_local_api_schema_loads():
    from server.main import app
    schema = app.openapi()
    assert "/api/jobs/upload" in schema["paths"]
    assert "/api/engine/health" in schema["paths"]
