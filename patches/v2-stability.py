from pathlib import Path
p = Path("LiveSub/Translation/TranslationManager.swift")
s = p.read_text()
def replace(old, new):
    global s
    assert old in s, old
    s = s.replace(old, new, 1)
replace("self.dwellSeconds = savedDwell > 0 ? savedDwell : 3.0", "self.dwellSeconds = savedDwell > 0 ? min(15, max(3, savedDwell)) : 8.0")
replace("let linger = dwellSeconds", "let linger = min(15, max(3, dwellSeconds))")
replace("try? await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000))", "do { try await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000)) } catch { return }")
replace("guard let self = self, self.generation == capturedGen else { return }", "guard !Task.isCancelled, let self = self, self.generation == capturedGen else { return }")
replace("while self.pendingOnline != nil {", "while !Task.isCancelled && self.pendingOnline != nil {")
replace("guard gen == self.generation else { continue }", "guard !Task.isCancelled, gen == self.generation else { return }")
replace("self.onlineTask = nil\n        }", "if !Task.isCancelled { self.onlineTask = nil }\n        }")
p.write_text(s)
