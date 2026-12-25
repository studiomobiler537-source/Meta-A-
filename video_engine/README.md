# FRAME STUDIO — local render engine

The canonical engine is this **video_engine/** folder (underscore). The similarly named legacy **video-engine/** folder is obsolete; do not run it.

## Components
- FastAPI local API: receives prompts and image/video reference uploads.
- SQLite WAL queue: durable jobs and restart recovery.
- Independent worker: runs while the browser/PWA is closed.
- Hardware inspector: CPU, RAM, NVIDIA GPU/VRAM, CUDA/PyTorch and FFmpeg.
- ComfyUI adapter: submits a local API-format workflow to an installed open video model.
- FFmpeg assembler: normalizes and joins rendered MP4 clips.

## Windows setup
1. Install Python 3.11+.
2. Run PowerShell as your normal user, in this repository: `Set-ExecutionPolicy -Scope Process Bypass`.
3. Run `./video_engine/install_windows.ps1`.
4. Copy the generated token from `video_engine/.env` into FRAME STUDIO's local engine settings.
5. Configure a tested ComfyUI API workflow and model, then set `FRAME_VIDEO_PROVIDER=comfyui`.
6. Start ComfyUI, then run `video_engine/run_windows.bat`.
7. In another terminal, start the API with `video_engine/.venv/Scripts/python.exe -m uvicorn server.main:app --host 127.0.0.1 --port 8001`.

The app must point to this API. For phone-to-PC access, use a private trusted network and a secure authenticated connection; do not expose port 8001 publicly.

## Real hardware and model
No script creates a virtual RTX 4090. The diagnostics read the actual PC. Model weights and PyTorch/CUDA must match the real GPU and memory. A ComfyUI workflow is model-specific; configure the prompt node and optional image/video nodes in .env. Uploaded references are saved locally; the workflow must have the matching input nodes to use them.

## Reliability
SQLite keeps jobs after closing the browser or restarting the computer. The worker must remain running and the PC must stay powered and awake. If a render is interrupted, the worker requeues the task after restart. A job is only completed after a real MP4 is returned and validated.
