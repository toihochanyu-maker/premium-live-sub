---
name: caption-performance-audit
description: Diagnose caption rendering stalls without regressing audio.
---
References: https://github.com/twostraws/SwiftUI-Agent-Skill/blob/main/swiftui-pro/references/performance.md
https://github.com/dpearson2699/swift-ios-skills/blob/main/skills/swiftui-performance/SKILL.md
https://developer.apple.com/documentation/xcode/understanding-and-improving-swiftui-performance
Audit V6.22: broad ObservedObject invalidations and GeometryReader are hypotheses, not measured causes. Check page layout only on changed text or width/font/count; avoid repeated full transcript replay; clear pending pages on session reset; bound latency and memory. Measure Release on physical device, compare V6.20 with candidate using identical video and line-count switches. Record CPU, thermal state, UI hitches, ASR and translation progress. Do not promote on Python patch checks alone.
