# FRAME STUDIO

FRAME STUDIO is a mobile-first PWA for story planning, connected to an optional local video-rendering computer.

## Architecture
- **PWA** — story editor, references, project bible, storyboard, queue progress, and MP4 playback.
- **Local FastAPI** — authenticated upload and job API.
- **SQLite WAL** — persistent queue and restart recovery.
- **Background worker** — independent from the browser; Windows scheduled tasks can keep it running after the PWA closes.
- **Hardware diagnostics** — reads the real CPU, RAM, NVIDIA GPU/VRAM, CUDA/PyTorch and FFmpeg.
- **ComfyUI adapter** — submits a locally installed, open video workflow and receives its MP4 output.
- **FFmpeg assembler** — normalizes and joins scene clips.

## Important requirements
GitHub Pages serves only the frontend. It does not execute GPU models. Real generation requires a Windows/Linux computer that stays powered on, Python, ComfyUI, a compatible video model and a workflow exported in API format. No software can emulate an RTX 4090 or create additional VRAM. Model weights and CUDA/PyTorch must match the actual hardware.

The current adapter can generate a single clip from one prompt. It can upload a configured image reference and can pass a configured video reference to a ComfyUI LoadVideo node. The full multi-scene episode pipeline and automatic use of all 35 reference images are not yet complete.

## Install the local engine (Windows)
1. Install Python 3.11+.
2. Run `video_engine/install_windows.ps1` from the repository root.
3. Copy the generated token from `video_engine/.env` into FRAME STUDIO → Conectar ao motor local.
4. Install and configure ComfyUI plus a compatible open video model.
5. Export a tested ComfyUI workflow using API format and configure the node IDs in `video_engine/.env`.
6. Start ComfyUI and run `video_engine/install_background_windows.ps1` to start the local API and worker as scheduled tasks.
7. Open the PWA on the same computer and connect to `http://127.0.0.1:8001`.

Setup details: [docs/ENGINE_SETUP.md](docs/ENGINE_SETUP.md).

## Reliability and security
Jobs and uploads are stored locally. Closing the browser does not stop the worker. Sleep, shutdown, power loss or stopping the worker interrupts computation; queued tasks can be requeued after restart. The API binds to loopback by default and requires a private token for job endpoints. Do not expose it to the public internet.

## Development checks
GitHub Actions runs Python bytecode compilation and SQLite queue tests on pushes.
