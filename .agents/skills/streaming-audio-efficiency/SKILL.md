---
name: streaming-audio-efficiency
description: Diagnose recurring iOS audio freezes and thermal load before release.
---
# References
- https://github.com/voiceping-ai/ios-mac-offline-transcribe : README describes ReplayKit shared ring buffer IPC, multiple ASR engines and SystemMetrics. Inspect exact implementation and license before reuse.
- https://github.com/FluidInference/FluidAudio : ANE inference, VAD, sliding windows. Japanese streaming support and iOS 18 device performance require verification.
- https://github.com/atacan/AudioRecorder : testable streaming and VAD examples.
# Required workflow
Verify installed build. Measure independent audio ingress, ASR callbacks, translation completion, thermal state and queue depth. Bound queues and stale work; avoid synchronous blocking in ReplayKit callbacks. Evaluate ring buffer IPC separately, including signing/App Group compatibility with KSign. Do not add heavyweight models before device benchmarks. Require sustained 60-minute device test, recovery after ads and comparison against baseline energy use. No claim of fix based solely on compilation. Preserve main and Android.
