from pathlib import Path
p=Path("LiveSub/Translation/TranslationManager.swift")
s=p.read_text()
anchor='    @Published public var translatedText: String = ""'
assert anchor in s
s=s.replace(anchor,anchor+'''
    @Published public private(set) var rollingLines: [String] = []
    private var lastOutputAt = Date.distantPast
    private var rollingSource = ""
    private var rollingCurrent = ""
    private var rollingCommitted: [String] = []
    private func resetRolling() {
        rollingLines = []
        rollingCommitted = []
        rollingCurrent = ""
        rollingSource = ""
    }
    private func appendRolling(_ text: String) {
        let source = lastRequested
        if !rollingCurrent.isEmpty && !source.hasPrefix(rollingSource) {
            rollingCommitted.append(rollingCurrent)
            rollingCommitted = Array(rollingCommitted.suffix(3))
        }
        rollingCurrent = text
        rollingSource = source
        rollingLines = rollingCommitted + [text]
        lastOutputAt = Date()
    }
''',1)
s=s.replace('self.translatedText = clean','self.translatedText = clean\n        appendRolling(clean)',1)
s=s.replace('generation += 1','generation += 1\n        resetRolling()')
p.write_text(s)
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
old="Text(verbatim: visibleTail(primaryText))"
assert old in s
s=s.replace(old,'''Text(verbatim: visibleTail(translationManager.isActiveTranslation && !translationManager.rollingLines.isEmpty && !translationManager.translatedText.isEmpty ? translationManager.rollingLines.suffix(subtitleLines).joined(separator: "\\n") : primaryText))''',1)
p.write_text(s)
