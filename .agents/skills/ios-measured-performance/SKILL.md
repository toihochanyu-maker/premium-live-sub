---
name: ios-measured-performance
description: Diagnose sustained audio stalls and heat with measured evidence.
---
References: https://github.com/wei18/apple-dev-skills/blob/main/apple-dev-skills/skills/ios-performance-engineering/SKILL.md and https://developer.apple.com/documentation/audiotoolbox/analyzing-audio-performance-with-instruments
Use Audio System Trace, Time Profiler, Allocations and energy profiling on a signed physical device when available. Record ingress, ASR and translation progress independently; count dropped buffers and reconnects. Use signposts without recording speech contents. Compare baseline and candidate on same media, brightness and charging conditions. CI compilation is not a device performance test. Reject builds that freeze at 3–4 minutes; require 60-minute acceptance. No paid tooling or engine migration without compatibility evidence.


## Streaming caption scheduling reference
- Study https://github.com/apple/swift-async-algorithms and its Throttle and Debounce guides. Prefer immediate first caption and bounded latest revision scheduling; never coalesce distinct finalized utterances without measuring loss. Avoid trailing-only debounce on continuous speech. Use a monotonic clock and test continuous speech, silence, seek/reset, and cancellation. The throttle API is underscored in some releases; do not import it or add dependencies blindly. Compare against the 900 ms trial on device before changing production scheduling.
