# FRAME STUDIO — Stages 5 and 6

## Stage 5: local open-model adapter
The engine now has an optional ComfyUI adapter. ComfyUI runs locally and loads an open video model installed by the owner. FRAME STUDIO submits prompts to its local HTTP API; it does not call a paid hosted video-generation service.

Before enabling it:
1. Install ComfyUI and a compatible open video model on the target PC.
2. Build and test a video workflow inside ComfyUI.
3. Export it with Save (API Format).
4. Place the JSON at the configured workflow path.
5. Set the prompt node ID and input name in the engine environment file.
6. Ensure the workflow has an MP4 video output node.

The adapter deliberately does not download a model or guess a CUDA/PyTorch build. Model choice, precision, resolution and memory settings must match the real GPU. No workflow/model is bundled in Git.

## Stage 6: clip assembly
Run: python -m video_engine.assemble scenes.json final.mp4 --fps 24 --width 1280 --height 720

Example manifest:
~~~json
{
  "clips": [
    {"path": "data/scenes/scene_001.mp4"},
    {"path": "data/scenes/scene_002.mp4"}
  ],
  "audio": "data/audio/final_mix.wav"
}
~~~

FFmpeg normalizes each clip to the same frame rate and canvas, joins them in order, optionally adds a soundtrack, and writes an H.264 MP4. Scene clips must already exist. The current queue still generates one job per prompt until storyboard-to-scene orchestration is connected.

## Honest current status
- Adapter and assembly code are present.
- A real video is only generated after a compatible local ComfyUI workflow and model are installed and configured.
- The browser can close while the independent worker and local ComfyUI remain running.
- Computer sleep, shutdown, power loss, or stopping the worker interrupts generation. The persistent queue can recover interrupted jobs after restart.
- The app UI is not yet wired to submit the story bible as individual scenes. That is the next integration task.
