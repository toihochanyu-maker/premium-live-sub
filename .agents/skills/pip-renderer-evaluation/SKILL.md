---
name: pip-renderer-evaluation
description: Evaluate PiP rendering stalls without changing ASR or translation.
---
References: https://github.com/uakihir0/UIPiPDemo (archived MIT example); https://developer.apple.com/documentation/avkit/avpictureinpicturecontroller/contentsource-swift.class/init(samplebufferdisplaylayer:playbackdelegate:)
Compare native video-call hosting with sample-buffer presentation in an isolated prototype. Measure render latency, frame enqueue failures, thermal state and memory. Avoid JPEG round trips and unbounded frame queues. Respect renderer readiness and playback delegate contracts. Do not assume event-only frames maintain PiP playback; test cadence on physical iOS device. Keep existing engine and release branch intact. Do not promote without uninterrupted 24-minute and 60-minute tests and review of intended API usage. Record evidence rather than claiming a fix from compilation.
