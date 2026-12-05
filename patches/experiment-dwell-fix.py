from pathlib import Path
p = Path("LiveSub/Translation/TranslationManager.swift")
s = p.read_text()
# Serial translation workers preserve completion order; generation guards remain.
old = "guard !Task.isCancelled, gen == generation, text == lastRequested else { continue }"
new = "guard !Task.isCancelled, gen == generation else { continue }"
assert s.count(old) == 1, "Inspect final Apple translation success guard"
s = s.replace(old, new, 1)
old = "guard text == self.lastRequested else { continue }"
assert s.count(old) == 1, "Inspect final online translation success guard"
s = s.replace(old, "// Allow completed serial translation to display while newer work is pending.", 1)
p.write_text(s)

# Keep existing pause segmentation; additionally split Mandarin at explicit sentence boundaries.
p = Path("LiveSub/Speech/SpeechRecognizer.swift")
s = p.read_text()
old = "let text = offset >= 0 && offset < full.length ? full.substring(from: offset) : transcription.formattedString"
new = """let phrase = offset >= 0 && offset < full.length ? full.substring(from: offset) : transcription.formattedString
                let parts = phrase.components(separatedBy: CharacterSet(charactersIn: "。！？"))
                    .map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
                    .filter { !$0.isEmpty }
                let text = parts.last ?? phrase"""
assert s.count(old) == 1
p.write_text(s.replace(old, new, 1))
