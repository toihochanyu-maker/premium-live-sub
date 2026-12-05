from pathlib import Path
p = Path("LiveSub/Translation/TranslationManager.swift")
s = p.read_text()
old = "try? await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000))"
new = "do { try await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000)) } catch { return }\n            guard !Task.isCancelled else { return }"
assert s.count(old) == 1, "Dwell timer differs from reference; inspect final source"
p.write_text(s.replace(old, new, 1))
