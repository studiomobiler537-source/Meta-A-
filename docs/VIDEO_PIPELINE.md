# Video generation pipeline

## What exists now

- Static PWA for planning projects.
- Local browser storage for project drafts.
- A FastAPI backend contract with duration validation (1–24 minutes).
- A provider interface that refuses to claim generation when no provider is configured.

## What is required for real video output

1. **Prompt understanding** — convert the full user brief into a structured story bible: characters, wardrobe, locations, visual style, dialogue, continuity rules and exclusions.
2. **Scene planning** — divide the target duration into shots with start/end times, shot descriptions, dialogue, camera direction and reference assets.
3. **Provider adapter** — submit individual shots to a real video model and poll job status.
4. **Continuity management** — reuse character reference images and stable descriptions across shots. This improves consistency but cannot guarantee perfect identity.
5. **Storage** — save source references and generated clips in object storage. Browser localStorage is not suitable for large video files.
6. **Assembly** — concatenate and mix clips with a media pipeline (for example FFmpeg on a server or user device), then provide a downloadable MP4.
7. **Safety and reliability** — validate uploads, enforce size limits, handle provider failures, retries, timeouts, content rules and deletion requests.

## Why this cannot be unlimited and free by default

Video generation consumes substantial GPU time and storage. GitHub Pages only serves static files; it does not run a persistent GPU inference server. A public frontend must not expose provider secrets. Free external services can impose quotas, rate limits, queue delays, watermarks or terms that change over time.

A genuinely free path is possible only when the compute is supplied by the user’s own compatible hardware or a third party that explicitly offers a free allowance. That is not the same as unlimited cloud generation.

## Provider integration contract

Implement `VideoProvider` in `server/providers/` and select it server-side using environment configuration. The provider must return a real job identifier and later a real output URL. Never return a fabricated success response.

## Suggested development order

- Add editable scene cards and exportable JSON storyboard.
- Add project backup/import so drafts can move between devices.
- Add provider status and job queue.
- Integrate one provider after checking its current API, pricing, free allowance and terms.
- Add clip review and timeline assembly.
- Add optional public gallery only after upload moderation, storage, privacy and deletion controls exist.
