---
name: smart-seek-recovery
description: Recover live captions after browser video seeks and audio discontinuities.
---
Use monotonic arrival gaps and explicit stream lifecycle events; ReplayKit timestamps are capture timestamps, not browser media positions. Never infer a seek from a timestamp alone. Reset recognition and invalidate pending translations on confirmed interruption; retain current audio packet. Avoid resets during continuous speech. Test forward/backward 30-minute seeks, repeated scrubbing, continuous audio, silence and app switching. Measure first correct translated caption after new speech; target 1–3 seconds, not a guarantee. Reference https://github.com/twilio/video-quickstart-ios for sample-buffer timing patterns, not direct seek detection. Preserve V6.1 rollback.
