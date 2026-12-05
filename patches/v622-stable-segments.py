from pathlib import Path

# Preserve continuous partial updates; select only the latest speech phrase.
p = Path("LiveSub/Speech/SpeechRecognizer.swift")
s = p.read_text()
old = "let text = result.bestTranscription.formattedString"
assert s.count(old) == 1, "ASR callback anchor changed"
new = """let transcription = result.bestTranscription
                let segments = transcription.segments
                var start = 0
                if segments.count > 1 {
                    for i in 1..<segments.count {
                        let previous = segments[i - 1]
                        let next = segments[i]
                        if previous.duration > 0 && next.timestamp - (previous.timestamp + previous.duration) >= 0.7 {
                            start = i
                        }
                    }
                }
                let full = transcription.formattedString as NSString
                let offset = segments.isEmpty ? 0 : segments[start].substringRange.location
                let text = offset >= 0 && offset < full.length ? full.substring(from: offset) : transcription.formattedString"""
p.write_text(s.replace(old, new, 1))
print("Latest phrase extraction applied without waiting for ASR final.")
