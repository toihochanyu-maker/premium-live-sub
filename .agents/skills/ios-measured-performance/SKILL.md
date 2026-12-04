---
name: ios-measured-performance
description: Diagnose sustained audio stalls and heat with measured evidence.
---
References: https://github.com/wei18/apple-dev-skills/blob/main/apple-dev-skills/skills/ios-performance-engineering/SKILL.md and https://developer.apple.com/documentation/audiotoolbox/analyzing-audio-performance-with-instruments
Use Audio System Trace, Time Profiler, Allocations and energy profiling on a signed physical device when available. Record ingress, ASR and translation progress independently; count dropped buffers and reconnects. Use signposts without recording speech contents. Compare baseline and candidate on same media, brightness and charging conditions. CI compilation is not a device performance test. Reject builds that freeze at 3–4 minutes; require 60-minute acceptance. No paid tooling or engine migration without compatibility evidence.
