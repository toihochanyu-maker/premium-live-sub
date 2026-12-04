from pathlib import Path
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
old="    public var body: some View {"
assert old in s
s=s.replace(old,'''    // Presentation only: keep completed sentences separate from the live tail.
    private var captionWindow: String {
        let text = primaryText
        var cues: [String] = []
        var current = ""
        for character in text {
            current.append(character)
            if ".!?。！？\\n".contains(character) {
                let cue = current.trimmingCharacters(in: .whitespacesAndNewlines)
                if !cue.isEmpty { cues.append(cue) }
                current = ""
            }
        }
        let tail = current.trimmingCharacters(in: .whitespacesAndNewlines)
        if !tail.isEmpty { cues.append(tail) }
        return cues.suffix(subtitleLines > 1 ? 2 : 1).joined(separator: "\\n")
    }

    public var body: some View {''')
assert "Text(primaryText)" in s
s=s.replace("Text(primaryText)", "Text(verbatim: captionWindow)")
s=s.replace(".truncationMode(.head)", ".truncationMode(.tail)")
s=s.replace(".minimumScaleFactor(0.85)", ".minimumScaleFactor(1)")
s=s.replace(".multilineTextAlignment(subtitleCentered ? .center : .leading)", ".multilineTextAlignment(.leading)")
s=s.replace("alignment: subtitleCentered ? .center : .leading", "alignment: .leading")
s=s.replace(".transaction { $0.animation = nil }", ".contentTransition(.identity)\n                        .transaction { $0.animation = nil; $0.disablesAnimations = true }")
p.write_text(s)
