# Frame Studio

A mobile-first Progressive Web App (PWA) for planning stories, episodes and audiovisual projects.

## Current app

The current `index.html` provides a no-account project planner, reference-image selection, duration selection (up to 24 minutes), scene breakdown, and local project storage. The app is installable when served over HTTPS and supported by the browser.

## Run locally

From the repository root:

```bash
python -m http.server 8000
```

Open `http://localhost:8000`.

## Publish as a website / install as an app

In GitHub, open **Settings → Pages** and select **GitHub Actions** as the build/deployment source. The workflow in `.github/workflows/pages.yml` will publish the site after a push to `main`. Open the published HTTPS URL in Chrome on Android, then use the browser menu and choose **Install app** or **Add to Home screen** when available.

## Important: actual video generation

This repository does not currently contain a text-to-video model. The front end can plan a project, but it cannot render an MP4 merely by running on GitHub Pages. Real generation requires a model running on GPU hardware or a video-generation API, plus a secure backend to hold credentials, queue jobs, store clips and assemble the final video.

There is no honest way to guarantee unlimited, professional-quality 24-minute AI video generation at zero cost. Free tiers may have quotas, waiting queues, restrictions or disappear. This project must never claim a video was generated until a provider returns a real output.

## Backend starter

A secure API contract and disabled provider adapter are in `server/`. The API deliberately returns a clear unavailable response until a real provider is configured. Do not put API keys in frontend JavaScript, GitHub Pages files, or any public repository.

See `docs/VIDEO_PIPELINE.md` for the planned architecture.
