from pathlib import Path
p=Path("LiveSub/App/BackgroundKeepAlive.swift")
s=p.read_text()
s=s.replace("import UIKit","import UIKit\nimport os")
s=s.replace("    private var player: AVAudioPlayer?","    private let logger = Logger(subsystem: \"PremiumLiveSub\", category: \"AudioLifecycle\")\n    private var player: AVAudioPlayer?")
s=s.replace('print("[KeepAlive] Session error: \(error)")','logger.error("Audio session configuration failed")')
old='                  AVAudioSession.InterruptionType(rawValue: raw) == .ended else { return }'
assert old in s
s=s.replace(old,'                  let type = AVAudioSession.InterruptionType(rawValue: raw) else { return }\n            self?.logger.notice("Audio interruption: \\(raw)")\n            guard type == .ended else { return }')
old='        observersInstalled = true'
assert old in s
s=s.replace(old,old+'''
        NotificationCenter.default.addObserver(
            forName: UIApplication.didBecomeActiveNotification,
            object: nil, queue: .main
        ) { [weak self] _ in
            self?.logger.notice("Foreground entered")
        }
        NotificationCenter.default.addObserver(
            forName: AVAudioSession.mediaServicesWereResetNotification,
            object: nil, queue: .main
        ) { [weak self] _ in
            self?.logger.notice("Audio media services reset")
        }
''')
p.write_text(s)
