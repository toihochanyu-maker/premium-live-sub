from pathlib import Path
def edit(path, pairs):
    p=Path(path)
    s=p.read_text()
    for a,b in pairs:
        assert a in s, (path,a)
        s=s.replace(a,b,1)
    p.write_text(s)
props='    @AppStorage("compactSubtitle") private var compactSubtitle = false\n'
edit("LiveSub/PiP/SubtitleOverlayView.swift",[
('    public init(speechRecognizer:',props+'    public init(speechRecognizer:'),
('            RoundedRectangle(cornerRadius: 18, style: .continuous)','            if compactSubtitle {\n                Color.black.opacity(backgroundOpacity)\n            } else {\n            RoundedRectangle(cornerRadius: 18, style: .continuous)'),
('            HStack(alignment: .top, spacing: 10) {','            }\n            HStack(alignment: .top, spacing: compactSubtitle ? 0 : 10) {'),
('                Circle()','                if !compactSubtitle {\n                Circle()'),
('                    .padding(.top, 6)','                    .padding(.top, 6)\n                }'),
('if translationManager.isTranslationEnabled && subtitleMode != "original" {','if !compactSubtitle && translationManager.isTranslationEnabled && subtitleMode != "original" {'),
('.padding(.horizontal, 14)','.padding(.horizontal, compactSubtitle ? 6 : 14)'),
('.padding(.vertical, 8)','.padding(.vertical, compactSubtitle ? 2 : 8)'),
('.padding(6)','.padding(compactSubtitle ? 0 : 6)')
])
edit("LiveSub/Views/ContentView.swift",[
('    @State private var downloadTrigger',props+'    @AppStorage("backgroundOpacity") private var backgroundOpacity: Double = 0.85\n    @State private var downloadTrigger'),
('Toggle("Center subtitles", isOn: $subtitleCentered)','Toggle("Center subtitles", isOn: $subtitleCentered)\n                    Toggle("Compact subtitles", isOn: $compactSubtitle)\n                    Slider(value: $backgroundOpacity, in: 0.15...1.0) { Text("Background opacity") }')
])
p=Path("project.yml")
s=p.read_text()
assert "1.4.0" in s
p.write_text(s.replace("1.4.0","1.4.1").replace('CURRENT_PROJECT_VERSION: "5"','CURRENT_PROJECT_VERSION: "6"').replace('CFBundleVersion: "5"','CFBundleVersion: "6"'))
