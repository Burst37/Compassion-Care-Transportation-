> **Voice, current setup (Nov 29 2026):** Pamela runs on Gemini 3.8 Live, not ElevenLabs.
> `dist/api/live-token.js` mints a single-use token (needs `GEMINI_API_KEY` in Vercel); `dist/pamela-widget.js` runs the call
> and its tools; `dist/server/pamela-prompt.cjs` holds her instructions. The ElevenLabs notes below are history.

# HANDOFF — Compassion Care Transport (for Claude Code)

Owner works from a phone, wants things DONE, not explained. Terse, execution-first. Do not make them do manual steps if a tool can do it. Never ask them to paste secrets in chat.

## Goal
DFW non-emergency medical transport site with a **real-time voice AI receptionist ("Pamela")** (like their other sites' agents), plus the upgrade list below.

## Where things are
- Site code (static, deploy root = `dist/`): `index.html`, `app.js`, `voice.js` (bundled), `knowledge.js`, `service-guide.js`, `services/*`, `assets/*`, `api/voice-session.js`, `server/agent-config.cjs`, `vercel.json`
- Voice client source: `voice-agent/src/voice.js`. Build: `cd voice-agent && npm i && npm run build` (esbuild → `dist/voice.js`). Tests: `npm test` (6 pass).
- Live site: https://compassion-care-transport.vercel.app
- Vercel project `prj_Ab2xEguYmvULY1XKKLsgkJJKF2nG`, team `team_b7Ju9bt8GNoiLnMor6ieC8J7` (chumablack314-3299's projects)
- ElevenLabs agent: `agent_3901m8a0nma4fx9ahk0cvb4kaj8v` ("Compassion Care Transport — Pamela"), LLM gemini-3.8-flash, TTS `eleven_flash_v2` (English agents REJECT `eleven_flash_v2_5`), voice `QYnD9uIhJYIZWxWq8uxt`, client tool `prepare_ride_request`, auth on (signed URLs), no audio retention.
- Env var on Vercel: `ELEVENLABS_API_KEY` (must be the secret `sk_...`, NOT the key ID — that caused `api_key_id_used_as_api_key`). Now correct; `/api/voice-session/` returns a signed URL.

## State right now
- Production = deployment `dpl_HNJq5PrLEnM4w3hiowgr9HDDnNq2` (live). Voice endpoint works. 4 ElevenLabs simulation tests passed (wheelchair intake, no price invented, no insurance claims, chest pain → 911). Suite: `suite_8501m8a1h8bmf6zs95mq7tks523e`.
- UI was simplified: `app.js` now (a) auto-starts the voice session when the launcher opens (b) injects CSS so the panel is only a big round mic + one text box. Typed text goes into the live voice session.
- **NOT verified: live mic audio on a real phone** (Android Chrome, iOS Safari). Test this first. Watch: `visibilitychange` in `voice-agent/src/voice.js` ends the session when the page is backgrounded; mic permission prompt on iOS.

## Known problems / to do (priority order)
1. **Videos 404 in production.** `assets/{hero,hero-download,ambulatory,dialysis,doctor,facility,hospital,rehabilitation,wheelchair}.mp4` exist in this folder but were never in the Vercel deployment. Only `company-explainer.mp4` serves. Cause: Vercel MCP can only upload small files. Fix with Vercel CLI (`vercel --prod` from `dist/` after `vercel link` to the IDs above) or a GitHub repo connected to the project.
2. Production "Redeploy" of old deployments fails (`No Output Directory named "dist"`). Deploy fresh from files/CLI instead. Don't use the dashboard Redeploy on Production.
3. Verify real-time voice end to end; fix anything that makes it feel like a text bot (latency, turn-taking in `agent-config.cjs`, interruption, mic mute handling).
4. Replace `mailto:` ride form (`app.js`) with a server endpoint that texts/emails the owner (Twilio/Resend). Owner email on site: Compassioncaretransport@yahoo.com, phone 214-566-3869.
5. Per-city SEO pages, Spanish version, facility referral page, analytics/call tracking, custom domain + business email.
6. Optional: GitHub repo for auto-deploys (owner GitHub: Burst37; ask before creating a repo).

## Rules
- Pamela must never invent prices, insurance/Medicaid acceptance, hours; emergencies → 911. Keep those tests passing (rerun suite after any prompt change).
- Never put API keys in code or chat. Keys live only in Vercel env / ElevenLabs.
- Deploy to production only after the preview works, unless the owner says go live.
- Owner's businesses: Space Age AI Solutions (DFW). This is a client-style site they built with ChatGPT + their design input; they want it upgraded and the voice agent to feel real-time.
