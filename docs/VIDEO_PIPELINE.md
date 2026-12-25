# FRAME STUDIO video pipeline

## Implemented
1. Browser PWA saves the project bible and storyboard locally.
2. The user configures the local API address and private token.
3. FastAPI validates prompt length, duration, aspect ratio, upload types and file-size limits.
4. Reference files are stored on the local computer; the job is written to SQLite WAL.
5. The independent worker claims one job at a time and survives browser closure.
6. The ComfyUI adapter submits an API-format workflow to the local ComfyUI server, streams model progress over its WebSocket when available, and retrieves an MP4 from the history/output endpoint.
7. The API serves the validated MP4 to the authenticated PWA.
8. FFmpeg can normalize and concatenate generated scene clips using a JSON manifest.

## What is needed on the render computer
- Python 3.11+ and the dependencies in requirements.txt.
- ComfyUI running locally.
- An open video model compatible with the computer's actual GPU/VRAM and its matching PyTorch/CUDA setup.
- A ComfyUI workflow exported with **Save (API Format)**.
- Prompt node ID and input name configured in the private .env file.
- Optional image/video input node IDs for reference media.
- FFmpeg for the separate multi-clip assembly utility.

## Current scope and limitations
The integrated API currently submits one prompt as one generation job. It does not yet automatically send every storyboard scene as a separate model call and join them into a complete episode. The first configured image reference is mapped to one configured image node; the first video reference can be mapped to a configured LoadVideo node. Additional references are safely stored locally but require matching workflow inputs to influence generation.

The adapter does not ship model weights or guess the user's GPU configuration. A ComfyUI server being reachable does not guarantee that the selected model is loaded or that VRAM is sufficient. A workflow can still fail if nodes, custom nodes, models or filenames do not match.

## Progress and persistence
The worker reports queue, execution and model progress when ComfyUI emits WebSocket progress events. 100% is only reported after an MP4 output is received and validated. If the WebSocket is unavailable, progress may remain at coarse queue/stage values while history is polled.

The browser may close while the worker and API remain active. The computer must stay powered and awake. SQLite retains queued tasks; interrupted tasks are returned to the queue when the worker starts again. A model render itself is not checkpointed by this queue, so a render interrupted mid-inference may need to start again.

## Future work
- Convert story bible into structured per-shot prompts.
- Generate scene clips in order and feed prior-scene final frames into the next scene.
- Use multiple reference images with a model/workflow that supports them.
- Assemble all generated scenes automatically with FFmpeg.
- Add retry controls, storage cleanup, and detailed diagnostics.
