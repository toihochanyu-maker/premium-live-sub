from pathlib import Path

speech = Path("LiveSub/Speech/SpeechRecognizer.swift")
s = speech.read_text()
needle = '    @Published public var transcript: String = ""\n'
assert needle in s
s = s.replace(needle, needle + '    /// Last completed recognition segment; unlike transcript, this never contains a changing partial hypothesis.\n    @Published public var finalizedTranscript: String = ""\n', 1)
old = '''                    self.transcript = trimmed
                    self.updateRecentLines(trimmed)
                    // Feed actual recognized speech to TranslationManager
                    TranslationManager.shared.translate(sourceText: trimmed)
'''
new = '''                    // Keep the mutable ASR hypothesis separate from committed speech.
                    // UI may preview transcript, but translation only receives a final segment.
                    self.transcript = trimmed
                    if result.isFinal {
                        self.finalizedTranscript = trimmed
                        self.recentLines.append(trimmed)
                        if self.recentLines.count > 5 {
                            self.recentLines.removeFirst(self.recentLines.count - 5)
                        }
                    }
'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace('''        transcript = ""
        recentLines.removeAll()
        audioPacketsReceived = 0
        TranslationManager.shared.translatedText = ""
''','''        transcript = ""
        finalizedTranscript = ""
        recentLines.removeAll()
        audioPacketsReceived = 0
        TranslationManager.shared.translatedText = ""
''',1)
speech.write_text(s)

content = Path("LiveSub/Views/ContentView.swift")
c = content.read_text()
old = '.onChange(of: speechRecognizer.transcript) { text in\n                translationManager.translate(sourceText: text)\n            }'
new = '.onChange(of: speechRecognizer.finalizedTranscript) { text in\n                translationManager.translate(sourceText: text)\n            }'
assert old in c
c = c.replace(old, new, 1)
c = c.replace('translationManager.translate(sourceText: speechRecognizer.transcript)', 'translationManager.translate(sourceText: speechRecognizer.finalizedTranscript)')
content.write_text(c)

overlay = Path("LiveSub/PiP/SubtitleOverlayView.swift")
o = overlay.read_text()
o = o.replace('.animation(.spring(response: 0.25, dampingFraction: 0.85), value: primaryText)', '.transaction { $0.animation = nil }')
overlay.write_text(o)

print("Stable segment patch applied: partial ASR stays preview-only; translation receives finalized segments.")
