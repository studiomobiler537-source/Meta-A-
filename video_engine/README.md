# FRAME STUDIO — Local Video Engine

This folder is the standalone render engine. It runs separately from the PWA and API.

## What is implemented
- SQLite durable queue and independent worker.
- Hardware diagnostics for the real computer.
- Optional local ComfyUI adapter for an open video model.
- FFmpeg scene-clip normalization and assembly utility.
- Windows/Linux launch scripts.

## Important truth
This is not an emulated RTX 4090. Hardware is detected from the real machine. The ComfyUI adapter requires a compatible local model and a workflow exported in API format. It does not download a model or guess CUDA/PyTorch versions. The browser can close while the worker and ComfyUI stay running; sleep/shutdown/power loss stops computation. Jobs are persisted for recovery after restart.

## Stage 5 — local model
1. Install ComfyUI and a compatible open video model on the target PC.
2. Export a tested workflow with Save (API Format).
3. Copy it to the path in FRAME_COMFY_WORKFLOW.
4. Configure FRAME_VIDEO_PROVIDER=comfyui, FRAME_COMFY_PROMPT_NODE and FRAME_COMFY_PROMPT_INPUT.
5. Ensure the workflow writes MP4 output.
6. Start ComfyUI, then start the FRAME worker.

Copy .env.example to the engine's environment configuration and adjust values. Keep ComfyUI bound to localhost; do not expose it publicly.

## Stage 6 — assemble scenes
Use:
python -m video_engine.assemble scenes.json final.mp4 --fps 24 --width 1280 --height 720

The manifest format and details are in docs/STAGE_5_6.md. This utility normalizes existing clips and joins them with FFmpeg. Storyboard-to-multiple-scene orchestration is not yet connected to the job queue.

## Windows
- Install Python 3.11+ and FFmpeg.
- Run install_windows.ps1.
- Configure the local model workflow.
- Run run_windows.bat.
- Run the API separately from repository root: python -m uvicorn server.main:app --host 127.0.0.1 --port 8001

For unattended rendering, register the worker as a Windows Scheduled Task or Linux systemd service. Keep the computer powered and prevent sleep during renders.
