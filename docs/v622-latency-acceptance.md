# V6.22 latency acceptance

Compare baseline 9f373e5 (1800 ms) with trial d3a7b72 (900 ms) on the same iPhone, same video, language, network and settings. Use at least 30 utterances, including long sentences and rapid dialogue. Record video and subtitle together; mark speech end and first corresponding translated caption. Report median and p95 delay, missing captions, flicker and unreadable page transitions. Repeat after 20 minutes of playback and after seeking. Do not claim end-to-end improvement from timer change alone.

For future instrumentation use Swift ContinuousClock within each process to measure ASR result, translation completion and caption presentation intervals; do not compare unrelated process-local timestamps. Reference: https://github.com/swiftlang/swift/blob/main/stdlib/public/Concurrency/Clock.swift

Provisional acceptance: lower median delay without worse p95, missing captions or readability; no regression in recovery or thermal behavior. Preserve baseline IPA. Device results pending.
