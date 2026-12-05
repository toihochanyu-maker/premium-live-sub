from pathlib import Path
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
assert "Text(primaryText)" in s
s=s.replace("import SwiftUI","import SwiftUI\nimport CoreText\nimport UIKit")
s=s.replace("Text(primaryText)",'''GeometryReader { geometry in
                        CaptionPages(text: primaryText, width: geometry.size.width,
                                     size: CGFloat(min(34, max(14, fontSize))),
                                     count: min(4, max(1, subtitleLines)))
                    }
                    .frame(height: CGFloat(min(4, max(1, subtitleLines))) * CGFloat(min(34, max(14, fontSize))) * 1.3)''')
s += '''
private struct CaptionPages: View {
    let text: String
    let width: CGFloat
    let size: CGFloat
    let count: Int
    @State private var pages: [String] = []
    @State private var index = 0
    @State private var displayedValue = ""
    @State private var pending: String? = nil
    private var layoutKey: String { "\\(width.rounded())|\\(size)|\\(count)" }
    private func load(_ value: String) {
        let font = UIFont.systemFont(ofSize: size, weight: .semibold)
        let source = value as NSString
        let attributed = NSAttributedString(string: value, attributes: [.font: font])
        let typesetter = CTTypesetterCreateWithAttributedString(attributed as CFAttributedString)
        var lines: [String] = []
        var offset = 0
        while offset < source.length {
            let n = CTTypesetterSuggestLineBreak(typesetter, offset, Double(max(1, width - 8)))
            guard n > 0 else { break }
            lines.append(source.substring(with: NSRange(location: offset, length: n)).trimmingCharacters(in: .whitespacesAndNewlines))
            offset += n
        }
        pages = stride(from: 0, to: lines.count, by: count).map {
            lines[$0..<min($0 + count, lines.count)].joined(separator: "\\n")
        }
        index = 0
        displayedValue = value
    }
    var body: some View {
        Text(verbatim: pages.indices.contains(index) ? pages[index] : "")
            .font(.system(size: size, weight: .semibold))
            .lineLimit(count)
            .frame(maxWidth: .infinity, alignment: .leading)
            .transaction { $0.animation = nil; $0.disablesAnimations = true }
            .onChange(of: text, initial: true) { _, value in
                if value.isEmpty || pages.isEmpty { pending = nil; load(value) }
                else { pending = value }
            }
            .task(id: layoutKey) {
                pending = nil
                load(text)
                while !Task.isCancelled {
                    do { try await Task.sleep(for: .milliseconds(1800)) } catch { return }
                    if let next = pending {
                        pending = nil
                        if next != displayedValue { load(next) }
                        else if index + 1 < pages.count { index += 1 }
                    }
                    else if index + 1 < pages.count { index += 1 }
                }
            }
    }
}
'''
p.write_text(s)
