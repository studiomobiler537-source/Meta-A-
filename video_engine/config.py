"""Central paths/configuration for the standalone FRAME STUDIO engine."""
from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT=Path(__file__).resolve().parent
# Load private local settings from video_engine/.env; never commit that file.
load_dotenv(ROOT / ".env")
DATA_DIR=Path(os.getenv("FRAME_ENGINE_DATA",ROOT/"data")).expanduser().resolve()
OUTPUT_DIR=Path(os.getenv("FRAME_ENGINE_OUTPUT",DATA_DIR/"outputs")).expanduser().resolve()
TEMP_DIR=Path(os.getenv("FRAME_ENGINE_TEMP",DATA_DIR/"temp")).expanduser().resolve()
DB_PATH=Path(os.getenv("FRAME_ENGINE_DB",DATA_DIR/"queue.sqlite3")).expanduser().resolve()
HEARTBEAT_PATH=DATA_DIR/"worker_heartbeat.json"
POLL_SECONDS=max(1,int(os.getenv("FRAME_ENGINE_POLL_SECONDS","3")))
MAX_PARALLEL_JOBS=1
for directory in (DATA_DIR,OUTPUT_DIR,TEMP_DIR):
    directory.mkdir(parents=True,exist_ok=True)
