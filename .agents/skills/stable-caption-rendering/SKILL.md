---
name: stable-caption-rendering
description: Stabilize live caption presentation without changing audio or translation engines.
---
Baseline: V6.20 user reported uninterrupted 24-minute YouTube playback. Preserve it.
References:
- https://github.com/ufal/whisper_streaming : LocalAgreement confirms common prefixes across successive updates.
- https://github.com/ufal/SimulStreaming : separate confirmed text from revisable text; final segment resets context.
Adaptation: do not import Python/Torch or assume translated strings have monotonic prefixes. Use bounded presentation state; commit only confirmed complete cues; allow live tail corrections; reset on language change, seek or session reset. Avoid horizontal animation and dynamic font scaling. Test punctuation-free text, repeated phrases, corrections, long Vietnamese lines, Japanese, clearing, and original/both modes. Measure delay and dropped text. V6.21 must be tested on device before changing the stable baseline. A successful build alone is not acceptance.
