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


# Opacity-only experiment: preserve existing text sizing and layout.
s = overlay.read_text()
old = '''.fill(.ultraThinMaterial)
                .background(
                    RoundedRectangle(cornerRadius: 18, style: .continuous)
                        .fill(Color.black.opacity(backgroundOpacity))
                )'''
assert s.count(old) == 1
s = s.replace(old, '.fill(Color.black.opacity(min(1, max(0, backgroundOpacity))))', 1)
s = s.replace('.shadow(color: .black.opacity(0.5), radius: 10, x: 0, y: 5)', '.shadow(color: .clear, radius: 0)', 1)
overlay.write_text(s)
for p in (overlay, settings):
    s = p.read_text()
    import re
    s = re.sub(r'(@AppStorage\("backgroundOpacity"\) private var backgroundOpacity: Double = )\d+\.\d+', r'\g<1>0.20', s)
    p.write_text(s)
