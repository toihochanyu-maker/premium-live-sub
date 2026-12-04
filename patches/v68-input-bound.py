from pathlib import Path
p=Path("LiveSub/Translation/TranslationManager.swift")
s=p.read_text()
old="let text = sourceText.trimmingCharacters(in: .whitespacesAndNewlines)"
assert s.count(old)==1
s=s.replace(old,'''let clean = sourceText.trimmingCharacters(in: .whitespacesAndNewlines)
        let text = String(clean.suffix(240)).trimmingCharacters(in: .whitespacesAndNewlines)''',1)
p.write_text(s)
