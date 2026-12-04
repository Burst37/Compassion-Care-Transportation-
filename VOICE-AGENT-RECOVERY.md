# Voice-agent recovery checkpoint — November 7, 2026 (America/Chicago)

Library source identity: libfile_f5860f1308848191be207b9cbf7e5cb9
Previous archive version: 12.
Vercel project: prj_Ab2xEguYmvULY1XKKLsgkJJKF2nG
Vercel team: team_b7Ju9bt8GNoiLnMor6ieC8J7
Review deployment: dpl_GAdFerqs5Un4zLsH2cVWMHmqxsbw
Review URL: https://compassion-care-transport-5zimjso5h.vercel.app/
Existing credential variable ID: 6KXa1pal5t2YySpy
Credential name: ELEVENLABS_API_KEY (no value included here).

The account credential works for voice reads and TTS. Agent creation returned:
HTTP 401; status missing_permissions; missing permission convai_write.
This is an account-permission blocker, not a missing-key or model-latency issue.

Enable Agents Write on the existing key, then resume at README step 1.
No production promotion has been made. Do not report the agent as functional until live agent creation, session start, microphone and real responses are verified.

The browser sample is a genuine ElevenLabs Pamela J. synthesis, not browser speech synthesis.
The backend creates only a specifically named dedicated Compassion Care agent; the existing Brooks Insurance agent was not modified or reused.

The previous public production site was still using device speech plus scripted answers. A prior unpromoted attempt expected GEMINI_API_KEY, which was not configured. This implementation removes that separate key dependency by using ElevenLabs-hosted conversation orchestration.

The user has already authorized fixing the agent, using the saved ElevenLabs credential, and deploying the completed site. No need to ask those questions again.
