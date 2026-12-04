# Seek recovery benchmark

ReplayKit can deliver continuous silent buffers. Arrival-gap detection alone is insufficient. Do not assume browser playback position is available.

Test on iOS 18: forward 30 minutes, backward 20 minutes, repeated scrubbing, silence with continuous packets, continuous speech without seek. Repeat each 10 times. Measure elapsed time from first audible new speech to first correct translated caption; report median and worst case, stale caption count and false resets. Target 1–3 seconds, not verified.

Next implementation candidate: bounded audio queue and explicit translation generation invalidation; investigate silence-to-speech detection with false-reset tests before adoption.

References: https://github.com/dpearson2699/swift-ios-skills/tree/main/skills/speech-recognition ; https://github.com/voiceping-ai/ios-mac-offline-transcribe . Reference only; no third-party code imported. Preserve iOS 18 compatibility.
