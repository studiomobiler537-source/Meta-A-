# FRAME STUDIO — Local Video Engine

This folder is the standalone, persistent render engine. It is designed to run on the user's own Windows/Linux computer, separately from the PWA and API.

## Important truth
- This is an engine foundation: durable queue, hardware diagnostics, worker lifecycle, storage layout and adapter contract.
- It does **not** contain a video model yet. It will report `model_not_configured` instead of inventing a finished video.
- A script cannot create or emulate an RTX 4090. Hardware is detected from the real machine. CUDA acceleration requires a compatible NVIDIA GPU, driver and matching PyTorch build.
- Closing the FRAME STUDIO website/app does not stop this worker if it is installed and running as an OS service. Shutting down/restarting the computer, stopping the service or losing power does stop rendering; queued jobs are persisted and can resume after restart.
- Do not expose this local API to the public internet. Use a private network or authenticated tunnel only after adding authentication.

## Folder layout
- `engine.py`: SQLite durable queue and job state.
- `hardware.py`: CPU/RAM/GPU/CUDA/VRAM/FFmpeg diagnostics.
- `worker.py`: independent background worker process.
- `providers/base.py`: model adapter contract.
- `providers/unconfigured.py`: safe placeholder until a real model is installed.
- `config.py`: paths and environment configuration.
- `install_windows.ps1` / `run_windows.bat`: Windows setup and start.
- `run_linux.sh`: Linux setup and start.

## Quick start (Windows)
1. Install Python 3.11 or newer and a current NVIDIA driver if using NVIDIA GPU.
2. Open PowerShell in this folder and run `Set-ExecutionPolicy -Scope Process Bypass` if Windows blocks the script.
3. Run `./install_windows.ps1`.
4. Run `run_windows.bat` to start the worker. Keep its terminal open for now.
5. Start the API separately from the repository root: `python -m uvicorn server.main:app --host 127.0.0.1 --port 8001`.

The installer creates a virtual environment and installs the base dependencies. It does not install a huge AI model or CUDA/PyTorch automatically; those must be selected to match the actual GPU and model.

## Persistent background operation
For unattended rendering, install the worker as a Windows Scheduled Task (run at user logon) or a Linux systemd user service. The worker is independent of the browser. The included scripts start it manually; the docs explain how to register it as a service. Keep the computer powered and prevent sleep during renders.

## Model integration
Implement `VideoProvider.generate(job, progress_callback)` in `providers/`, then set `FRAME_VIDEO_PROVIDER` to its registered name. Only a provider that writes a real MP4 may mark a job completed. Never put model credentials in the PWA or public GitHub repository.
