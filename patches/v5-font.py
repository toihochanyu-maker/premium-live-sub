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

# Independent subtitle readability preferences; no translation or timing changes.
props = '''    @AppStorage("subtitleFit") private var subtitleFit = true
    @AppStorage("subtitleSpacing") private var subtitleSpacing: Double = 2
'''
for p in (overlay, settings):
    s = p.read_text()
    anchor = '    @AppStorage("subtitleMode")'
    assert s.count(anchor) == 1
    s = s.replace(anchor, props + anchor, 1)
    if p == overlay:
        anchor = '.lineLimit(min(4, max(1, subtitleLines)))'
        assert s.count(anchor) == 1
        s = s.replace(anchor, anchor + '\n                        .minimumScaleFactor(subtitleFit ? 0.75 : 1.0)\n                        .lineSpacing(CGFloat(min(6, max(0, subtitleSpacing))))', 1)
        anchor = '.foregroundColor(captionColor(originalColor))'
        assert s.count(anchor) == 1
        s = s.replace(anchor, anchor + '\n                            .minimumScaleFactor(subtitleFit ? 0.75 : 1.0)\n                            .lineSpacing(CGFloat(min(6, max(0, subtitleSpacing))))', 1)
    else:
        anchor = 'Toggle("Center subtitles", isOn: $subtitleCentered)'
        assert s.count(anchor) == 1
        s = s.replace(anchor, anchor + '\n                    Toggle("Tự co chữ vừa khung", isOn: $subtitleFit)\n                    Slider(value: $subtitleSpacing, in: 0...6, step: 1) { Text("Khoảng cách dòng") }\n                    Button("Khôi phục bố cục mặc định") { subtitleFit = true; subtitleSpacing = 2; subtitleLines = 3; subtitleCentered = false }', 1)
    p.write_text(s)
