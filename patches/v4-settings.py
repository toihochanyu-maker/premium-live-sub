from pathlib import Path
def edit(path, pairs):
    p=Path(path)
    s=p.read_text()
    for a,b in pairs:
        assert a in s, (path,a)
        s=s.replace(a,b,1)
    p.write_text(s)
overlay="LiveSub/PiP/SubtitleOverlayView.swift"
settings="LiveSub/Views/ContentView.swift"
props='''    @AppStorage("subtitleMode") private var subtitleMode: String = "translation"
    @AppStorage("subtitleColor") private var subtitleColor: String = "teal"
    @AppStorage("originalColor") private var originalColor: String = "gray"
    @AppStorage("subtitleLines") private var subtitleLines: Int = 3
    @AppStorage("subtitleCentered") private var subtitleCentered: Bool = false
'''
edit(overlay, [
    ('    public init(speechRecognizer:', props+'''    private func captionColor(_ name: String) -> Color {
        switch name {
        case "white": return .white
        case "yellow": return .yellow
        case "gray": return .gray
        default: return Color(red: 0.37, green: 0.92, blue: 0.83)
        }
    }

    public init(speechRecognizer:'''),
    ('if translationManager.isActiveTranslation &&', 'if subtitleMode != "original" && translationManager.isActiveTranslation &&'),
    ('translationManager.showOriginalInPiP &&', 'subtitleMode == "both" &&'),
    ('.foregroundColor(Color(red: 0.37, green: 0.92, blue: 0.83))', '.foregroundColor(captionColor(subtitleMode == "original" ? originalColor : subtitleColor))'),
    ('.lineLimit(3)', '.lineLimit(min(4, max(1, subtitleLines)))'),
    ('.multilineTextAlignment(.leading)', '.multilineTextAlignment(subtitleCentered ? .center : .leading)\n                        .frame(maxWidth: .infinity, alignment: subtitleCentered ? .center : .leading)'),
    ('.foregroundColor(.gray)\n                            .lineLimit(1)', '.foregroundColor(captionColor(originalColor))\n                            .lineLimit(2)'),
    ('if translationManager.isTranslationEnabled {', 'if translationManager.isTranslationEnabled && subtitleMode != "original" {')
])
edit(settings, [
    ('    @State private var downloadTrigger', props+'''    @AppStorage("subtitleAutoClear") private var subtitleAutoClear: Bool = true
    @State private var downloadTrigger'''),
    ('in: 1.0...6.0', 'in: 3.0...15.0'),
    ('Toggle("Show original in floating window", isOn: $translationManager.showOriginalInPiP)', '''Picker("Display", selection: $subtitleMode) {
                        Text("Translation").tag("translation")
                        Text("Original").tag("original")
                        Text("Both").tag("both")
                    }
                    Picker("Translation color", selection: $subtitleColor) {
                        ForEach(["teal", "white", "yellow", "gray"], id: \\.self) { Text($0.capitalized).tag($0) }
                    }
                    Picker("Original color", selection: $originalColor) {
                        ForEach(["teal", "white", "yellow", "gray"], id: \\.self) { Text($0.capitalized).tag($0) }
                    }
                    Stepper("Lines: \\(subtitleLines)", value: $subtitleLines, in: 1...4)
                    Toggle("Center subtitles", isOn: $subtitleCentered)
                    Toggle("Auto clear translation", isOn: $subtitleAutoClear)
                    SubtitleOverlayView(speechRecognizer: speechRecognizer)
                        .frame(height: 140)'''),
    ('let shown = hasTranslation ?', 'let shown = hasTranslation && subtitleMode != "original" ?'),
    ('if hasTranslation, translationManager.showOriginalInPiP,', 'if hasTranslation, subtitleMode == "both",')
])
edit("LiveSub/Translation/TranslationManager.swift", [
    ('let linger = min(15, max(3, dwellSeconds))', 'guard UserDefaults.standard.object(forKey: "subtitleAutoClear") as? Bool ?? true else { return }\n        let linger = min(15, max(3, dwellSeconds))'),
    ('guard !Task.isCancelled, let self = self, self.generation == capturedGen else { return }', 'guard !Task.isCancelled, let self = self, self.generation == capturedGen, UserDefaults.standard.object(forKey: "subtitleAutoClear") as? Bool ?? true else { return }'),
    ('withAnimation(.easeOut(duration: 0.4)) {\n                self.translatedText = ""\n            }', 'self.translatedText = ""'),
    ('lastRequested = text\n        isTranslating = true', 'lastRequested = text\n        clearDwellTask?.cancel()\n        isTranslating = true'),
    ('guard gen == generation else { continue }', 'guard !Task.isCancelled, gen == generation, text == lastRequested else { continue }'),
    ('if Task.isCancelled { break }\n                appleFailures', 'if Task.isCancelled { break }\n                guard gen == generation, text == lastRequested else { continue }\n                appleFailures'),
    ('guard !Task.isCancelled, gen == self.generation else { return }', 'guard !Task.isCancelled, gen == self.generation else { return }\n                guard text == self.lastRequested else { continue }')
])
edit("project.yml", [('1.2.0','1.3.0'),('CURRENT_PROJECT_VERSION: "3"','CURRENT_PROJECT_VERSION: "4"'),('CFBundleShortVersionString: "1.2.0"','CFBundleShortVersionString: "1.3.0"'),('CFBundleShortVersionString: "1.2.0"','CFBundleShortVersionString: "1.3.0"'),('CFBundleVersion: "3"','CFBundleVersion: "4"'),('CFBundleVersion: "3"','CFBundleVersion: "4"')])
