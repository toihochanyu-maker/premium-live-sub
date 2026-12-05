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
