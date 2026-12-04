from pathlib import Path
p=Path("LiveSub/Translation/TranslationManager.swift")
s=p.read_text()
# Accept completed work in the current generation even if newer speech is pending.
# Each engine is serial; retain the newest-only buffer.
assert s.count("gen == generation, text == lastRequested") >= 2
s=s.replace("gen == generation, text == lastRequested","gen == generation")
assert "guard text == self.lastRequested else { continue }" in s
s=s.replace("                guard text == self.lastRequested else { continue }\n","")
# A failed Apple request should retry the newest transcript, not an obsolete one.
s=s.replace("scheduleOnline(text)\n            }\n        }","scheduleOnline(lastTranscript.isEmpty ? text : lastTranscript)\n            }\n        }",1)
p.write_text(s)
