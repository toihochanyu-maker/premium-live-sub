from pathlib import Path
p=Path("LiveSub/PiP/SubtitleOverlayView.swift")
s=p.read_text()
old='Text(verbatim: visibleTail(translationManager.isActiveTranslation && !translationManager.rollingLines.isEmpty && !translationManager.translatedText.isEmpty ? translationManager.rollingLines.suffix(subtitleLines).joined(separator: "\n") : primaryText))'
# Match Swift escaped newline, including earlier patch variants.
import re
s,n=re.subn(r'Text\(verbatim: visibleTail\(translationManager\.isActiveTranslation.*? : primaryText\)\)', 'Text(verbatim: subtitleMode != "original" && translationManager.isActiveTranslation && !translationManager.translatedText.isEmpty ? translationManager.rollingLines.last ?? primaryText : primaryText)',s,count=1,flags=re.S)
assert n==1
s=s.replace('subtitleCentered ? .center : .leading','(compactSubtitle || subtitleCentered) ? .center : .leading')
s=s.replace('.truncationMode(.head)', '.truncationMode(.tail)')
p.write_text(s)
p=Path("LiveSub/PiP/PiPManager.swift")
s=p.read_text()
s=s.replace('import Combine','import Combine\nimport os')
s=s.replace('    public let sourceView', '    private let logger = Logger(subsystem: "PremiumLiveSub", category: "PiP")\n    private var startedAt: Date?\n    public let sourceView',1)
s=s.replace('        callVC.view.addSubview(host.view)','        callVC.addChild(host)\n        callVC.view.addSubview(host.view)\n        host.didMove(toParent: callVC)',1)
s=s.replace('DispatchQueue.main.async { self.isPiPActive = true }','DispatchQueue.main.async { self.isPiPActive = true; self.startedAt = Date(); self.logger.info("PiP starting") }')
s=s.replace('DispatchQueue.main.async { self.isPiPActive = false }','DispatchQueue.main.async { self.isPiPActive = false; self.logger.info("PiP stopped after \(Date().timeIntervalSince(self.startedAt ?? Date())) seconds"); self.startedAt = nil }')
anchor='    public func pictureInPictureControllerDidStopPictureInPicture'
assert anchor in s
s=s.replace(anchor,'''    public func pictureInPictureController(_ controller: AVPictureInPictureController, failedToStartPictureInPictureWithError error: Error) {
        DispatchQueue.main.async { self.isPiPActive = false; self.logger.error("PiP start failed: \(error.localizedDescription, privacy: .public)") }
    }

'''+anchor,1)
p.write_text(s)
