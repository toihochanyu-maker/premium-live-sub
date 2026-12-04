from pathlib import Path
p=Path("LiveSubBroadcast/AudioSocketClient.swift")
s=p.read_text()
old="        for s in mono { peak = max(peak, abs(Float(s)) / 32768.0) }"
assert old in s
s=s.replace(old,"        // Sample the diagnostic peak instead of scanning every sample.\n        for i in stride(from: 0, to: mono.count, by: 16) { peak = max(peak, abs(Float(mono[i])) / 32768.0) }")
p.write_text(s)
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old="                    self.transcript = trimmed\n                    self.updateRecentLines(trimmed)"
assert old in s
s=s.replace(old,"                    if self.transcript != trimmed {\n                        self.transcript = trimmed\n                        self.updateRecentLines(trimmed)\n                    }")
p.write_text(s)
