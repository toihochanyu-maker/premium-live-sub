# Competitor-derived release acceptance

References (README claims, not independent device verification):
- https://github.com/duj12/LiveTransX : native speech/translation, no mandatory login, clear free/pro split, real device previews.
- https://github.com/mik3yyy/screen-translator : ReplayKit/PiP device testing, public privacy page, manual activation fallback.
- https://github.com/lujcmss/LiveSub : measured caption latency and network verification, macOS only.

Acceptance: preserve approved engine, logo and prices. Verify first-use flow, start/stop, caption replacement, 24-minute session, offline model availability and fallback disclosure on physical iPhone. Verify purchase, restore, expiry and quota on release candidate. Do not claim competitor approval guarantees ours. Do not copy assets or add features. Direct App Review; TestFlight optional. No paid services or publication without owner approval.

## Competitor evidence — 2026-12-05
- https://github.com/live-subtitles/live-subtitles : public product documentation, not open-source app code. Free initial minutes, no card, phone audio via broadcast, PiP. Use as benchmark for support instructions, not code reuse.
- https://github.com/duj12/LiveTransX : README describes no login, local processing, free microphone translation and paid PiP. Do not copy its privacy claims: our upstream has network fallback.
- https://github.com/wen-ethan/EchoAssist : MIT app source; README describes replayable onboarding and model download before starting. Adopt as acceptance criterion for existing instructions, not new engine or model dependency.
- https://github.com/lujcmss/LiveSub : reports stage-level latency p50/p95, but PolyForm Noncommercial license prohibits commercial use. Benchmark methodology only; do not copy source.
No competitor binary was tested. Keep existing pricing, logo and engine; validate actual iPhone capture and network fallback disclosure before release.
