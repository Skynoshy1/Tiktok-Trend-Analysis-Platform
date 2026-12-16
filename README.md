# TikPulse AI

TikPulse AI analyzes a TikTok channel's content DNA, finds niche-relevant trends, scores trend fit, and produces evidence-backed video ideas. MVP supports Technology & AI, Education & Skills, and Lifestyle & Review using public audio, text, and metadata.

## Main working folder

The user's main working copy is `C:\Uni\TikPulse AI\Development`, on branch `main`. Do project work here; `Implementation` is an older working folder.

## Run locally (Docker Desktop)

Requirements: Docker Desktop with Compose, Git, and internet access.

1. From the repository root, create the backend environment file from the safe template only if it does not already exist:

   ```powershell
   if (Test-Path backend/.env) { Write-Host "backend/.env already exists; keep it and edit it without overwriting." } else { Copy-Item .env.example backend/.env }
   notepad backend/.env
   ```

2. Replace the Supabase placeholders with project values. `SUPABASE_URL` and `SUPABASE_SECRET_KEY` are required by the backend. `GEMINI_API_KEY` is optional; without it, idea generation uses the configured fallback. Do not put secrets in frontend variables, source files, screenshots, or Git.

3. Start the local stack:

   ```powershell
   docker compose up --build
   ```

4. Open <http://localhost:5173>. The frontend uses a same-origin `/api` path; Nginx forwards it to the backend service. The blank `VITE_API_BASE_URL` is intentional.

Stop with `Ctrl+C`, then `docker compose down`. Avoid `docker compose down -v` if you want to keep the model cache volume.

## Configuration

Copy `.env.example` only as a template. It contains placeholders, not working credentials. Local Compose reads `backend/.env`. `EMBEDDING_BATCH_SIZE` defaults to `4`; lowering it reduces peak memory use, while increasing it may raise peak load. The production Compose template also reads `DOCKER_USERNAME`, `IMAGE_TAG`, and `FRONTEND_PORT` from its `.env` file.

## Analysis behavior and current limits

- TikPulse reuses completed or valid no-speech transcripts by video ID. Missing, failed, or untrusted transcripts are processed again. Temporary audio files are removed after processing.
- Embeddings are reused when the model and fingerprint of the fused transcript, caption, and hashtags match. New or changed content is recomputed.
- Only one heavy analysis runs at a time in the backend process. Later jobs show a queued status and proceed in order.
- TikTok avatar and follower metadata may be unavailable or change; reports should not treat missing values as zero or authoritative. Profile screenshots are hidden until capture and file serving are implemented.
- Server deployment is not enabled by default. GitHub Actions tests and builds images on pushes to `main`; the deploy job remains gated by the repository variable `ENABLE_DEPLOY == true`. Do not enable that variable for routine code updates.

## Tests and builds

Backend tests (PowerShell, from repository root):

```powershell
Set-Location backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest tests --ignore=tests/test_supabase_integration.py -q
```

The backend test process loads `backend/.env`; use valid local Supabase settings or CI dummy values. The integration test is excluded because it writes to the connected Supabase project.

Frontend production build:

```powershell
Set-Location frontend
npm ci
npm run build
```

## Push changes to GitHub

From the repository root, check status first and preserve any unrelated edits. Then update and push `main`:

```powershell
git status --short --branch
git add <files-you-intend-to-commit>
git commit -m "Describe the change"
git fetch origin main
git pull --ff-only origin main
git push origin main
```

If `git pull --ff-only` refuses because history diverged, stop and reconcile the branch; do not use `reset --hard` or force-push. A push starts GitHub Actions. It runs tests and, if they pass, builds the images. Check the Actions run and wait for packaging to finish. It does not deploy the server unless `ENABLE_DEPLOY` is explicitly set to `true`.
