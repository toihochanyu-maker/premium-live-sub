from pathlib import Path
overlay = Path("LiveSub/PiP/SubtitleOverlayView.swift")
settings = Path("LiveSub/Views/ContentView.swift")
for p in (overlay, settings):
    s = p.read_text()
    old = '@AppStorage("fontSize") private var fontSize: Double = '
    assert old in s
    import re
    s, n = re.subn(re.escape(old) + r'\d+\.\d+', old + '22.0', s)
    assert n == 1
    if p == overlay:
        s = s.replace('CGFloat(fontSize)', 'CGFloat(min(34, max(14, fontSize)))')
        s = s.replace('max(10, fontSize - 5)', 'max(10, min(34, fontSize) - 5)')
    p.write_text(s)
p = Path("project.yml")
s = p.read_text()
assert "1.3.0" in s
s = s.replace("1.3.0", "1.4.0").replace('CURRENT_PROJECT_VERSION: "4"', 'CURRENT_PROJECT_VERSION: "5"').replace('CFBundleVersion: "4"', 'CFBundleVersion: "5"')
p.write_text(s)
