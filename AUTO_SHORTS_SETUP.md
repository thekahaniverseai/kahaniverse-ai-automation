# KahaniVerse AI — 3 Shorts/day cloud workflow

Runs on GitHub-hosted Ubuntu; your laptop can be off.

## Output
- Daily scheduled run at 09:00 India time; manual run from Actions is also available.
- Three 9:16 MP4 Shorts per run, English narration, timed centered captions.
- Gemini API creates JSON stories when a free-tier API key works; otherwise built-in fallback stories are used.
- Edge TTS creates narration; FFmpeg renders and muxes video/audio.
- Drive destination is a YYYY-MM-DD folder containing three MP4 files.

## GitHub configuration
Repository → Settings → Secrets and variables → Actions.

Add Repository secrets:
- GEMINI_API_KEY — optional Google AI Studio API key; no billing/card required by this workflow.
- GOOGLE_DRIVE_FOLDER_ID — parent folder ID.
- GOOGLE_SERVICE_ACCOUNT_JSON — entire service-account JSON key contents; use only with a Shared Drive.
- GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN — existing OAuth credentials, as fallback for personal My Drive.

Optional Actions variable:
- GEMINI_MODEL — model currently available to your AI Studio free tier. Code default is gemini-3.5-flash-lite; model availability/quotas can change.

Never commit keys, tokens, private JSON credentials or secrets.

## Google Drive service-account warning
A service account has no personal Drive storage quota and cannot own files in a consumer My Drive. For service-account upload, use a Google Shared Drive and add the JSON's client_email as a member with upload permission; set that Shared Drive folder ID as GOOGLE_DRIVE_FOLDER_ID. If you use a normal personal Gmail My Drive folder, use the already configured OAuth secrets instead. The uploader supports both and prefers the service-account secret if present.

## Gemini free-tier setup
1. Open https://aistudio.google.com/apikey.
2. Create an API key only if the project shows Free Tier access.
3. Add it as GEMINI_API_KEY.
4. Do not enable billing or add a payment card.
5. Check AI Studio's current model availability and rate limits. Free quota varies by model, project, account and region. Three daily calls are not guaranteed if quota is zero/exhausted. On API failure, the script logs the error and uses a fallback story.

## Add actual animated fantasy clips
Put your own or properly licensed vertical MP4 clips in backgrounds/ (1080x1920, H.264, 30fps, 5–20 seconds, no audio). The workflow randomly loops a clip behind each Short. You can add arena, castle, magic portal, forest or battle ambience clips. Do not upload copyrighted game footage unless you have rights.
If no MP4 is present, it uses a JPG/PNG still with slow camera motion. If no still exists, it creates a procedural fantasy graphic. Neither fallback is genuine Roblox character animation; this pipeline does not run a free text-to-video model.

## Free-tier catches
- Standard GitHub-hosted runners are free for public repos. GitHub Free private repos have a monthly included Actions allowance; rendering three videos may consume it. Check Settings → Billing and plans → Actions. Official details: https://docs.github.com/en/billing/concepts/product-billing/github-actions
- Gemini free quotas are model/project/account-specific and can change. An API key does not guarantee free access or 3 calls/day. If AI Studio asks for billing, do not enable it; fallback stories remain available.
- Edge TTS is a community client to Microsoft's online speech service, not an unlimited/contractually guaranteed free API. Throttling or service changes can stop voice generation.
- FFmpeg/Pillow are open source, but cannot generate 3D characters.
- GitHub cron can be delayed; provider quotas, Actions limits and Drive permissions can cause failures.
- Drive storage uses your account/shared-drive quota.

## First test
1. Add Drive folder ID and either service-account or OAuth secrets.
2. Add Gemini API key if free tier is available.
3. Actions → KahaniVerse AI - Automated Shorts (3 per day) → Run workflow → count 1.
4. Confirm the job and check Drive. Then run count 3.
