from pathlib import Path
p=Path("LiveSub/Views/TextTranslateView.swift")
s=p.read_text()
assert "import Translation" in s
s=s.replace("import Translation","import Translation\nimport AVFoundation",1)
s=s.replace("    @State private var output", "    @State private var speaker = AVSpeechSynthesizer()\n    @State private var output",1)
old='                if !output.isEmpty { Button("Copy") { UIPasteboard.general.string = output } }'
assert old in s
s=s.replace(old,'''                if !output.isEmpty {
                    Button("Copy") { UIPasteboard.general.string = output }
                    Button("Read translation") {
                        speaker.stopSpeaking(at: .immediate)
                        let utterance = AVSpeechUtterance(string: output)
                        utterance.voice = AVSpeechSynthesisVoice(language: target)
                        if utterance.voice != nil { speaker.speak(utterance) }
                        else { error = "No speech voice available for this language" }
                    }
                    Button("Stop reading") { speaker.stopSpeaking(at: .immediate) }
                }''')
s=s.replace('        .navigationTitle("Text translation")','        .onDisappear { speaker.stopSpeaking(at: .immediate) }\n        .navigationTitle("Text translation")',1)
p.write_text(s)
