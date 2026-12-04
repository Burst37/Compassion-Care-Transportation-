> **Voice, current setup (Nov 29 2026):** Pamela runs on Gemini 3.8 Live, not ElevenLabs.
> `dist/api/live-token.js` mints a single-use token (needs `GEMINI_API_KEY` in Vercel); `dist/pamela-widget.js` runs the call
> and its tools; `dist/server/pamela-prompt.cjs` holds her instructions. The ElevenLabs notes below are history.

# Compassion Care Transport

Deploy dist/ as the Vercel project root. The current website design, service films, logo and selected typography are preserved.

## Voice assistant — implementation ready, account permission blocked

The replacement uses ElevenLabs real-time conversations, with Pamela J. (QYnD9uIhJYIZWxWq8uxt), a provider-described middle-aged, educated African American female voice. The speech model is eleven_flash_v2 (ElevenLabs rejects eleven_flash_v2_5 for English agents); the configured conversational model is gemini-3.8-flash through ElevenLabs. The conversational model and agent configuration cannot be validated live until the API permission below is enabled.

The existing ELEVENLABS_API_KEY is already configured in Vercel production and preview. It successfully listed voices and generated the included 16-second Pamela sample. ElevenLabs rejected creating the new agent with HTTP 401, status missing_permissions: the key lacks convai_write (Agents Write). No replacement key is required if the existing key can be edited.

Enable Agents Write on that same key in ElevenLabs. The session endpoint will then create the dedicated Compassion Care agent on the first connection. Agents Read and conversation-session authorization must remain enabled. Never put the API key into browser JavaScript or this archive.

The new integration is deployed only to this review preview:
https://compassion-care-transport-5zimjso5h.vercel.app/
Open Ride assistance > Hear Pamela for the working voice sample.
The main production domain has NOT been switched to the new integration.

Once permission is enabled:
1. Start the preview voice conversation; verify agent creation and signed session authorization.
2. Test microphone capture, streamed responses, natural interruption, follow-up memory, typed input, mute, close and reconnect on Android Chrome and iOS Safari.
3. Test multi-turn wheelchair and recurring-dialysis requests, unknown prices/insurance, emergency routing and refusal to invent a confirmed booking.
4. Confirm ride-draft tool prefills visitor-provided details. Review and send still require visitor action; no calendar or dispatch booking is connected.
5. Promote the tested deployment to production. Persist ELEVENLABS_AGENT_ID if the provisioning strategy is later changed to a fixed agent ID.

## Verified

Six automated integration tests pass: explicit unavailable-provider handling, typed multi-turn session reuse, cancellation of pending connections, microphone mute/end controls, ride-form draft behavior, and server method/origin/credential-permission handling. Provider calls and SDK session behavior are mocked in those tests.

Live verified: ElevenLabs credential authentication, account voices, real Pamela TTS audio generation; preview browser controls and sample playback; provider permission failure displayed safely in the UI. Live agent dialogue and its reasoning quality remain UNVERIFIED because creation is blocked.

## Rebuild the client

cd voice-agent
npm install
npm test
npm run build

Editable client: voice-agent/src/voice.js
Server session handler: dist/api/voice-session.js
Agent behavior, voice, tools and factual instructions: dist/server/agent-config.cjs

The assistant sends audio and text directly to ElevenLabs over an authenticated real-time connection. Session URLs are issued server-side; no API key is sent to the browser. Conversation state stays in page memory. Agent privacy configuration disables stored voice recording and requests deletion of transcripts/PII after one day. Review those settings with the business before broader rollout.

The assistant can explain all seven services and prepare a local ride-request draft. It cannot answer the business telephone, send email, access a manager calendar, check dispatch availability, quote unprovided prices or confirm a ride. The existing ride form prepares an email; the visitor must send it and the business must confirm the ride.

Confirmed contact: 214-566-3869, Compassioncaretransport@yahoo.com. No public physical address has been supplied.

build.py is the legacy page generator; the current dist/ files are authoritative. Do not regenerate the site without preserving the latest design and voice integration.
