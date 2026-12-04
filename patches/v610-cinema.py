from pathlib import Path
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
assert 'if compactSubtitle {' in s
s=s.replace('if compactSubtitle {','if compactSubtitle {',1)
s=s.replace('Color.black.opacity(backgroundOpacity)','Color.black.opacity(backgroundOpacity)',1)
anchor='.minimumScaleFactor(0.85)'
assert anchor in s
s=s.replace(anchor,anchor+'\n                        .shadow(color: compactSubtitle ? .black : .clear, radius: 2, x: 0, y: 1)',1)
p.write_text(s)
p=Path("LiveSub/PiP/PiPManager.swift")
s=p.read_text()
assert 'pip.startPictureInPicture()' in s
s=s.replace('pip.startPictureInPicture()','''let compact = UserDefaults.standard.bool(forKey: "compactSubtitle")
            pipViewController?.preferredContentSize = CGSize(width: 360, height: compact ? 100 : 140)
            pip.startPictureInPicture()''',1)
p.write_text(s)
