from pathlib import Path
p=Path("LiveSub/Translation/TranslationManager.swift")
s=p.read_text()
old="        lastRequested = text\n        isTranslating = true"
assert old in s
s=s.replace(old,'''        lastRequested = text
        isTranslating = true
        if appleReady && appleFailures < 2 && Date().timeIntervalSince(lastOutputAt) > 8 {
            if recoveryStartedAt == nil { recoveryStartedAt = Date() }
            if let started = recoveryStartedAt, Date().timeIntervalSince(started) > 8 {
                appleFailures = 2
                scheduleOnline(text)
                return
            }
        } else {
            recoveryStartedAt = nil
        }''',1)
s=s.replace('private var lastOutputAt = Date.distantPast','private var lastOutputAt = Date.distantPast\n    private var recoveryStartedAt: Date?',1)
s=s.replace('lastOutputAt = Date()','lastOutputAt = Date()\n        recoveryStartedAt = nil',1)
s=s.replace('        rollingLines = []','        recoveryStartedAt = nil\n        rollingLines = []',1)
p.write_text(s)
