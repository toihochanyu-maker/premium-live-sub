from pathlib import Path
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
anchor="    private var primaryText: String {"
assert anchor in s
s=s.replace(anchor,'''    private func visibleTail(_ text: String) -> String {
        let limit = max(48, min(240, subtitleLines * 55))
        guard text.count > limit else { return text }
        return "…" + String(text.suffix(limit))
    }

'''+anchor,1)
assert "Text(primaryText)" in s
s=s.replace("Text(primaryText)","Text(verbatim: visibleTail(primaryText))",1)
assert "Text(speechRecognizer.transcript)" in s
s=s.replace("Text(speechRecognizer.transcript)","Text(verbatim: visibleTail(speechRecognizer.transcript))",1)
p.write_text(s)
