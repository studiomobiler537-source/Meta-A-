# FRAME STUDIO

A mobile-first Progressive Web App for planning stories, with a separate local video-engine foundation.

## App
The PWA plans projects, stores story bibles and storyboards locally, and can be published through GitHub Pages. GitHub Pages serves the frontend only; it cannot run a persistent GPU process.

## Local API and persistent engine
- API: `server/main.py`
- Standalone worker and durable SQLite queue: `video_engine/`
- Setup guide: `docs/ENGINE_SETUP.md`
- Engine architecture: `docs/VIDEO_PIPELINE.md`

Install base dependencies with `python -m pip install -r requirements.txt`, then run the local API from the repository root:

```bash
python -m uvicorn server.main:app --host 127.0.0.1 --port 8001
```

Start the independent worker in another terminal:

```bash
python -m video_engine.worker
```

Closing the browser/PWA does not stop the worker. The computer must remain powered on, awake and the worker service running. SQLite keeps queued jobs across restarts.

## Hardware and actual generation
The engine detects real CPU/RAM/NVIDIA GPU/VRAM/CUDA/FFmpeg availability. It does not simulate an RTX 4090. A real video model adapter, compatible PyTorch/CUDA installation, model weights, FFmpeg assembly and storage integration are still required. Until then, jobs are safely retained and the worker reports that no model is configured; no fake MP4 or false completion is produced.

Never expose the local API publicly without authentication and upload protections. Never put secrets in frontend files or this repository.
