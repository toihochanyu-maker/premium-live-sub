from pathlib import Path

# Presentation only. Applied after all approved baseline patches.
p = Path("LiveSub/PiP/SubtitleOverlayView.swift")
s = p.read_text()
def replace(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new, 1)

replace('    private func captionColor', '''    @State private var currentCaption = ""
    @State private var previousCaption = ""
    @Environment(\\.accessibilityReduceMotion) private var reduceMotion

    private var captionContext: String {
        subtitleMode + "|" + translationManager.sourceLanguage.langCode + "|" + translationManager.targetLanguage.langCode
    }

    private func resetCaptions() {
        previousCaption = ""
        currentCaption = primaryText
    }

    private func updateCaption(_ next: String) {
        guard next != currentCaption else { return }
        if next.isEmpty || next == "Listening…" || !speechRecognizer.isRecognizing {
            previousCaption = ""
            currentCaption = next
            return
        }
        let old = currentCaption
        let a = old.trimmingCharacters(in: .whitespacesAndNewlines)
        let b = next.trimmingCharacters(in: .whitespacesAndNewlines)
        // Partial revisions stay in place; only distinct phrases roll.
        let common = zip(a, b).prefix(while: { $0.0 == $0.1 }).count
        let revision = a.hasPrefix(b) || b.hasPrefix(a) || common >= max(3, min(a.count, b.count) / 2)
        if !a.isEmpty && a != "Listening…" && !revision && subtitleLines >= 2 && subtitleMode != "both" {
            withAnimation(reduceMotion ? nil : .easeOut(duration: 0.18)) {
                previousCaption = old
                currentCaption = next
            }
        } else {
            currentCaption = next
        }
    }

    private func captionColor''')
replace('                    Text(primaryText)', '''                    if !previousCaption.isEmpty && subtitleLines >= 2 && subtitleMode != "both" {
                        Text(previousCaption)
                            .font(.system(size: CGFloat(min(34, max(14, fontSize))), weight: .medium, design: .rounded))
                            .foregroundColor(captionColor(subtitleMode == "original" ? originalColor : subtitleColor).opacity(0.55))
                            .lineLimit(1)
                            .truncationMode(.head)
                            .frame(maxWidth: .infinity, alignment: subtitleCentered ? .center : .leading)
                            .transition(.move(edge: .bottom).combined(with: .opacity))
                            .accessibilityHidden(true)
                    }
                    Text(currentCaption.isEmpty ? primaryText : currentCaption)''')
replace('.lineLimit(min(4, max(1, subtitleLines)))', '.lineLimit(min(4, max(1, subtitleLines - ((!previousCaption.isEmpty && subtitleMode != "both") ? 1 : 0))))')
replace('        .background(Color.clear)', '''        .background(Color.clear)
        .clipped()
        .onAppear { resetCaptions() }
        .onChange(of: primaryText) { _, next in updateCaption(next) }
        .onChange(of: captionContext) { _, _ in resetCaptions() }
        .onChange(of: speechRecognizer.isRecognizing) { _, active in
            if !active { resetCaptions() }
        }''')
p.write_text(s)
