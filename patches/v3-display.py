from pathlib import Path
def edit(path, pairs):
    p=Path(path)
    s=p.read_text()
    for a,b in pairs:
        assert a in s, (path,a)
        s=s.replace(a,b,1)
    p.write_text(s)
edit("LiveSub/PiP/SubtitleOverlayView.swift", [
    (".lineLimit(2)", ".lineLimit(3)\n                        .truncationMode(.head)"),
    (".foregroundColor(.white)\n                        .lineLimit(3)", ".foregroundColor(Color(red: 0.37, green: 0.92, blue: 0.83))\n                        .lineLimit(3)"),
    (".animation(.spring(response: 0.25, dampingFraction: 0.85), value: primaryText)", ".transaction { $0.animation = nil }"),
    (".truncationMode(.tail)", ".truncationMode(.head)")
])
edit("LiveSub/PiP/PiPManager.swift", [("width: 360, height: 90", "width: 360, height: 140")])
edit("project.yml", [("SWIFT_VERSION:", 'MARKETING_VERSION: "1.2.0"\n    CURRENT_PROJECT_VERSION: "3"\n    SWIFT_VERSION:'), ('CFBundleDisplayName: "LiveSub"', 'CFBundleDisplayName: "Premium Live Sub"\n        CFBundleShortVersionString: "1.2.0"\n        CFBundleVersion: "3"'), ('CFBundleDisplayName: "LiveSub Broadcast"', 'CFBundleDisplayName: "LiveSub Broadcast"\n        CFBundleShortVersionString: "1.2.0"\n        CFBundleVersion: "3"')])
