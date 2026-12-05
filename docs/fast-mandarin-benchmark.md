# Fast Mandarin benchmark
Baseline: approved V6.20 quota-0, 6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4. Do not merge or alter baseline. No rolling subtitles.

Reference methods: https://github.com/ufal/SimulStreaming and https://github.com/ufal/whisper_streaming (stable prefix, compute-aware replay). Use as research, not bundled dependencies.

Replay identical authorized Mandarin audio at original speed and 1.25x; include continuous speech, pauses and numbers. Record monotonic timestamps for audio arrival, ASR partial/final, translation enqueue/start/end, and subtitle render; track queue depth, dropped segments and duplicates. Compare p50/p95 end-to-end latency and Mandarin character error rate; manually score Vietnamese meaning and omissions. No raw audio or text in production telemetry. Target lower p95 with no regression in omissions, accuracy or 24-minute stability. Keep Apple translation and existing display unchanged until evidence identifies bottleneck. Device acceptance on iPhone required; no claim of measured improvement until then.
