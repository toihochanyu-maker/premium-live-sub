from pathlib import Path
p = Path("LiveSub/PiP/PiPManager.swift")
s = p.read_text()
old = "        callVC.view.addSubview(host.view)"
assert old in s
s = s.replace(old, "        callVC.addChild(host)\n        callVC.view.addSubview(host.view)\n        host.didMove(toParent: callVC)")
s = s.replace("import Combine", "import Combine\nimport os")
s = s.replace("    public static let shared = PiPManager()", "    public static let shared = PiPManager()\n    private let logger = Logger(subsystem: \"PremiumLiveSub\", category: \"PiP\")")
s = s.replace("    // MARK: - AVPictureInPictureControllerDelegate", """    public func pictureInPictureController(_ pictureInPictureController: AVPictureInPictureController, failedToStartPictureInPictureWithError error: Error) {
        logger.error("PiP failed: \\(error.localizedDescription, privacy: .public)")
        DispatchQueue.main.async { self.isPiPActive = false }
    }

    // MARK: - AVPictureInPictureControllerDelegate""")
p.write_text(s)
