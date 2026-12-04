---
name: ios-measured-performance
description: Diagnose sustained audio stalls and heat with measured evidence.
---
References: https://github.com/wei18/apple-dev-skills/blob/main/apple-dev-skills/skills/ios-performance-engineering/SKILL.md and https://developer.apple.com/documentation/audiotoolbox/analyzing-audio-performance-with-instruments
Use Audio System Trace, Time Profiler, Allocations and energy profiling on a signed physical device when available. Record ingress, ASR and translation progress independently; count dropped buffers and reconnects. Use signposts without recording speech contents. Compare baseline and candidate on same media, brightness and charging conditions. CI compilation is not a device performance test. Reject builds that freeze at 3–4 minutes; require 60-minute acceptance. No paid tooling or engine migration without compatibility evidence.


## Streaming caption scheduling reference
- Study https://github.com/apple/swift-async-algorithms and its Throttle and Debounce guides. Prefer immediate first caption and bounded latest revision scheduling; never coalesce distinct finalized utterances without measuring loss. Avoid trailing-only debounce on continuous speech. Use a monotonic clock and test continuous speech, silence, seek/reset, and cancellation. The throttle API is underscored in some releases; do not import it or add dependencies blindly. Compare against the 900 ms trial on device before changing production scheduling.


## Video transition acceptance
User reports stale A captions after switching to B and delayed recovery after visiting app. Audit actual ASR/translation queues and lifecycle before changing code. Reference https://github.com/dpearson2699/swift-ios-skills/tree/main/skills/swift-concurrency and https://docs.swift.org/swift-book/LanguageGuide/Concurrency.html . Cancellation is cooperative: validate generation after await before publishing, discard stale callbacks on confirmed discontinuity, avoid resetting merely on foreground or silence. Test A to B, same-video resume, delayed callbacks and repeated switching on iOS 18.

## Approved commercial constraints
Preserve approved logo option 2 (black and neon teal); locate original artwork rather than redesign. Proposed Free 0 VND, Plus 19000 VND/month, AI Premium 49000 VND/month. App Store preparation and zero-budget marketing only; Android and main unchanged. Do not claim logo or payments integrated until verified.
