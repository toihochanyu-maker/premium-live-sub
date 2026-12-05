# Phụ lục chứng cứ mã phát triển V6.20

Bản chụp nguyên văn 15 script theo thứ tự workflow, commit 6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4. Không phải toàn bộ mã Swift sau biến đổi, không phải tuyên bố quyền sở hữu toàn bộ mã. Nguồn kế thừa martinfou/live-sub tại a0a1af0b124e852150c4e39864d8770e632b2e1d; README ghi MIT, thông báo bản quyền cần xác minh. Tài liệu nội bộ, cần rà soát trước khi nộp.

## v2-stability.py

Git blob: 2e28aeb53e3c0f9432249cb3129a2f7232f9c805

````python
from pathlib import Path
p = Path("LiveSub/Translation/TranslationManager.swift")
s = p.read_text()
def replace(old, new):
    global s
    assert old in s, old
    s = s.replace(old, new, 1)
replace("self.dwellSeconds = savedDwell > 0 ? savedDwell : 3.0", "self.dwellSeconds = savedDwell > 0 ? min(15, max(3, savedDwell)) : 8.0")
replace("let linger = dwellSeconds", "let linger = min(15, max(3, dwellSeconds))")
replace("try? await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000))", "do { try await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000)) } catch { return }")
replace("guard let self = self, self.generation == capturedGen else { return }", "guard !Task.isCancelled, let self = self, self.generation == capturedGen else { return }")
replace("while self.pendingOnline != nil {", "while !Task.isCancelled && self.pendingOnline != nil {")
replace("guard gen == self.generation else { continue }", "guard !Task.isCancelled, gen == self.generation else { return }")
replace("self.onlineTask = nil\n        }", "if !Task.isCancelled { self.onlineTask = nil }\n        }")
p.write_text(s)

````

## v3-display.py

Git blob: ab8779bb47379d9466295d46a017be98c5fdaadf

````python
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

````

## v4-settings.py

Git blob: 9e42f95dd56e84e862930ab4680bae1b7c74297c

````python
from pathlib import Path
def edit(path, pairs):
    p=Path(path)
    s=p.read_text()
    for a,b in pairs:
        assert a in s, (path,a)
        s=s.replace(a,b,1)
    p.write_text(s)
overlay="LiveSub/PiP/SubtitleOverlayView.swift"
settings="LiveSub/Views/ContentView.swift"
props='''    @AppStorage("subtitleMode") private var subtitleMode: String = "translation"
    @AppStorage("subtitleColor") private var subtitleColor: String = "teal"
    @AppStorage("originalColor") private var originalColor: String = "gray"
    @AppStorage("subtitleLines") private var subtitleLines: Int = 3
    @AppStorage("subtitleCentered") private var subtitleCentered: Bool = false
'''
edit(overlay, [
    ('    public init(speechRecognizer:', props+'''    private func captionColor(_ name: String) -> Color {
        switch name {
        case "white": return .white
        case "yellow": return .yellow
        case "gray": return .gray
        default: return Color(red: 0.37, green: 0.92, blue: 0.83)
        }
    }

    public init(speechRecognizer:'''),
    ('if translationManager.isActiveTranslation &&', 'if subtitleMode != "original" && translationManager.isActiveTranslation &&'),
    ('translationManager.showOriginalInPiP &&', 'subtitleMode == "both" &&'),
    ('.foregroundColor(Color(red: 0.37, green: 0.92, blue: 0.83))', '.foregroundColor(captionColor(subtitleMode == "original" ? originalColor : subtitleColor))'),
    ('.lineLimit(3)', '.lineLimit(min(4, max(1, subtitleLines)))'),
    ('.multilineTextAlignment(.leading)', '.multilineTextAlignment(subtitleCentered ? .center : .leading)\n                        .frame(maxWidth: .infinity, alignment: subtitleCentered ? .center : .leading)'),
    ('.foregroundColor(.gray)\n                            .lineLimit(1)', '.foregroundColor(captionColor(originalColor))\n                            .lineLimit(2)'),
    ('if translationManager.isTranslationEnabled {', 'if translationManager.isTranslationEnabled && subtitleMode != "original" {')
])
edit(settings, [
    ('    @State private var downloadTrigger', props+'''    @AppStorage("subtitleAutoClear") private var subtitleAutoClear: Bool = true
    @State private var downloadTrigger'''),
    ('in: 1.0...6.0', 'in: 3.0...15.0'),
    ('Toggle("Show original in floating window", isOn: $translationManager.showOriginalInPiP)', '''Picker("Display", selection: $subtitleMode) {
                        Text("Translation").tag("translation")
                        Text("Original").tag("original")
                        Text("Both").tag("both")
                    }
                    Picker("Translation color", selection: $subtitleColor) {
                        ForEach(["teal", "white", "yellow", "gray"], id: \\.self) { Text($0.capitalized).tag($0) }
                    }
                    Picker("Original color", selection: $originalColor) {
                        ForEach(["teal", "white", "yellow", "gray"], id: \\.self) { Text($0.capitalized).tag($0) }
                    }
                    Stepper("Lines: \\(subtitleLines)", value: $subtitleLines, in: 1...4)
                    Toggle("Center subtitles", isOn: $subtitleCentered)
                    Toggle("Auto clear translation", isOn: $subtitleAutoClear)
                    SubtitleOverlayView(speechRecognizer: speechRecognizer)
                        .frame(height: 140)'''),
    ('let shown = hasTranslation ?', 'let shown = hasTranslation && subtitleMode != "original" ?'),
    ('if hasTranslation, translationManager.showOriginalInPiP,', 'if hasTranslation, subtitleMode == "both",')
])
edit("LiveSub/Translation/TranslationManager.swift", [
    ('let linger = min(15, max(3, dwellSeconds))', 'guard UserDefaults.standard.object(forKey: "subtitleAutoClear") as? Bool ?? true else { return }\n        let linger = min(15, max(3, dwellSeconds))'),
    ('guard !Task.isCancelled, let self = self, self.generation == capturedGen else { return }', 'guard !Task.isCancelled, let self = self, self.generation == capturedGen, UserDefaults.standard.object(forKey: "subtitleAutoClear") as? Bool ?? true else { return }'),
    ('withAnimation(.easeOut(duration: 0.4)) {\n                self.translatedText = ""\n            }', 'self.translatedText = ""'),
    ('lastRequested = text\n        isTranslating = true', 'lastRequested = text\n        clearDwellTask?.cancel()\n        isTranslating = true'),
    ('guard gen == generation else { continue }', 'guard !Task.isCancelled, gen == generation, text == lastRequested else { continue }'),
    ('if Task.isCancelled { break }\n                appleFailures', 'if Task.isCancelled { break }\n                guard gen == generation, text == lastRequested else { continue }\n                appleFailures'),
    ('guard !Task.isCancelled, gen == self.generation else { return }', 'guard !Task.isCancelled, gen == self.generation else { return }\n                guard text == self.lastRequested else { continue }')
])
edit("project.yml", [('1.2.0','1.3.0'),('CURRENT_PROJECT_VERSION: "3"','CURRENT_PROJECT_VERSION: "4"'),('CFBundleShortVersionString: "1.2.0"','CFBundleShortVersionString: "1.3.0"'),('CFBundleShortVersionString: "1.2.0"','CFBundleShortVersionString: "1.3.0"'),('CFBundleVersion: "3"','CFBundleVersion: "4"'),('CFBundleVersion: "3"','CFBundleVersion: "4"')])

````

## v5-font.py

Git blob: 2711887e053c63892905a076a488f726ee06e019

````python
from pathlib import Path
overlay = Path("LiveSub/PiP/SubtitleOverlayView.swift")
settings = Path("LiveSub/Views/ContentView.swift")
for p in (overlay, settings):
    s = p.read_text()
    old = '@AppStorage("fontSize") private var fontSize: Double = '
    assert old in s
    import re
    s, n = re.subn(re.escape(old) + r'\d+\.\d+', old + '22.0', s)
    assert n == 1
    if p == overlay:
        s = s.replace('CGFloat(fontSize)', 'CGFloat(min(34, max(14, fontSize)))')
        s = s.replace('max(10, fontSize - 5)', 'max(10, min(34, fontSize) - 5)')
    p.write_text(s)
p = Path("project.yml")
s = p.read_text()
assert "1.3.0" in s
s = s.replace("1.3.0", "1.4.0").replace('CURRENT_PROJECT_VERSION: "4"', 'CURRENT_PROJECT_VERSION: "5"').replace('CFBundleVersion: "4"', 'CFBundleVersion: "5"')
p.write_text(s)

````

## v614-asr-rotation.py

Git blob: 80d7fbc67afd44874f041034d5a6dd5d9fce1ff5

````python
from pathlib import Path
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
s=s.replace("    private var shouldKeepRecognizing = false","    private var shouldKeepRecognizing = false\n    private var streamGeneration = 0\n    private var streamStarted = ProcessInfo.processInfo.systemUptime\n    private var lastCallback = ProcessInfo.processInfo.systemUptime\n    private var restartCount = 0\n    private var lastAttempt = -10.0")
s=s.replace("        shouldKeepRecognizing = true\n\n        guard let recognizer","        shouldKeepRecognizing = true\n        lastAttempt = ProcessInfo.processInfo.systemUptime\n\n        guard let recognizer",1)
s=s.replace("        self.recognitionTask = recognizer.recognitionTask","        streamStarted = ProcessInfo.processInfo.systemUptime\n        lastCallback = streamStarted\n        let generation = streamGeneration\n        self.recognitionTask = recognizer.recognitionTask",1)
s=s.replace("            guard let self = self else { return }\n\n            if let result", "            guard let self = self, self.streamGeneration == generation, self.shouldKeepRecognizing else { return }\n            self.lastCallback = ProcessInfo.processInfo.systemUptime\n\n            if let result",1)
s=s.replace("        if !isRecognizing {\n            startStreaming()\n        }",'''        let now = ProcessInfo.processInfo.systemUptime
        if isRecognizing && now - streamStarted >= 50 {
            restartCount += 1
            stopStreaming()
            startStreaming()
        } else if !isRecognizing && now - lastAttempt >= 1 {
            startStreaming()
        }
        if audioPacketsReceived % 100 == 0 {
            debugInfo = "Audio: \(audioPacketsReceived) | ASR age: \(Int(now - lastCallback))s | Restarts: \(restartCount)"
        }''',1)
s=s.replace("    public func stopStreaming() {\n        shouldKeepRecognizing", "    public func stopStreaming() {\n        streamGeneration += 1\n        shouldKeepRecognizing",1)
assert "streamGeneration == generation" in s and "now - streamStarted >= 50" in s
p.write_text(s)

````

## v615-transport.py

Git blob: d19a9568677119830393b427528bfc738e8e2322

````python
from pathlib import Path
p=Path("LiveSubBroadcast/SampleHandler.swift")
s=p.read_text()
s=s.replace("    private var isConnected = false","    private var isConnected = false\n    private var nextAttempt = Date.distantPast")
s=s.replace("            if !isConnected {\n                isConnected = client.connect()\n            }","            if !isConnected && Date() >= nextAttempt {\n                nextAttempt = Date().addingTimeInterval(1)\n                isConnected = client.connect()\n            }")
s=s.replace('        logger.info("Broadcast paused")','        logger.info("Broadcast paused")\n        client.disconnect()\n        isConnected = false')
p.write_text(s)
p=Path("LiveSubBroadcast/AudioSocketClient.swift")
s=p.read_text().replace("timeval(tv_sec: 1, tv_usec: 0)","timeval(tv_sec: 0, tv_usec: 150000)")
s=s.replace("        sendDebug(\"extension connected\")\n        return true","        return sendDebug(\"extension connected\")")
p.write_text(s)
p=Path("LiveSub/IPC/AudioSocketServer.swift")
s=p.read_text().replace("            clientFD = fd","            clientFD = fd\n            var receiveTimeout = timeval(tv_sec: 5, tv_usec: 0)\n            setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &receiveTimeout, socklen_t(MemoryLayout<timeval>.size))",1)
p.write_text(s)
assert "receiveTimeout" in s

````

## v616-bounded-audio.py

Git blob: 598d5a9c2624840dcde694df1e97f8b4ccdcdde9

````python
from pathlib import Path
p=Path("LiveSub/IPC/AudioSocketServer.swift")
s=p.read_text()
anchor="    private let logger = Logger"
assert anchor in s
s=s.replace(anchor,"    private let deliverySlots = DispatchSemaphore(value: 8)\n"+anchor,1)
old="""            DispatchQueue.main.async { [weak self] in
                guard let self = self else { return }
                self.delegate?.audioSocketServer(self, didReceivePCMData: buffer, asbd: asbd)
            }"""
assert old in s
s=s.replace(old,"""            // Bound outstanding audio work; never accumulate stale audio indefinitely.
            guard deliverySlots.wait(timeout: .now()) == .success else { continue }
            let slots = deliverySlots
            let format = asbd
            let pcm = buffer
            DispatchQueue.main.async { [weak self] in
                defer { slots.signal() }
                guard let self = self else { return }
                self.delegate?.audioSocketServer(self, didReceivePCMData: pcm, asbd: format)
            }""",1)
p.write_text(s)
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old='debugInfo = "Audio: \(audioPacketsReceived) | ASR age: \(Int(now - lastCallback))s | Restarts: \(restartCount)"'
assert old in s
s=s.replace(old,old[:-1]+r' | Thermal: \(ProcessInfo.processInfo.thermalState.rawValue)"')
p.write_text(s)

````

## v617-reduce-work.py

Git blob: 3710dcf61981ff1c7d982264bed9d049cd11e71e

````python
from pathlib import Path
p=Path("LiveSubBroadcast/AudioSocketClient.swift")
s=p.read_text()
old="        for s in mono { peak = max(peak, abs(Float(s)) / 32768.0) }"
assert old in s
s=s.replace(old,"        // Sample the diagnostic peak instead of scanning every sample.\n        for i in stride(from: 0, to: mono.count, by: 16) { peak = max(peak, abs(Float(mono[i])) / 32768.0) }")
p.write_text(s)
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old="                    self.transcript = trimmed\n                    self.updateRecentLines(trimmed)"
assert old in s
s=s.replace(old,"                    if self.transcript != trimmed {\n                        self.transcript = trimmed\n                        self.updateRecentLines(trimmed)\n                    }")
p.write_text(s)

````

## v618-pip-containment.py

Git blob: f50a87b8fc92e1dc23ed4eb463812182d8934fc5

````python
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

````

## v619-pip-state.py

Git blob: cbfdae95ef65bb1a5558ccee728e34d6f1e6694c

````python
from pathlib import Path
p=Path("LiveSub/PiP/PiPManager.swift")
s=p.read_text()
old="    public func pictureInPictureControllerWillStartPictureInPicture("
assert old in s
s=s.replace(old,"    public func pictureInPictureControllerDidStartPictureInPicture(")
p.write_text(s)

````

## v620-lifecycle-diagnostics.py

Git blob: e4179ea1f67011af48e8a6cd8fc0e6330b05a5c1

````python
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

````

## v622-stable-segments.py

Git blob: 88e1d5e8f103e07c45a983ef5f4b95d62964ed6f

````python
from pathlib import Path

# Preserve continuous partial updates; select only the latest speech phrase.
p = Path("LiveSub/Speech/SpeechRecognizer.swift")
s = p.read_text()
old = "let text = result.bestTranscription.formattedString"
assert s.count(old) == 1, "ASR callback anchor changed"
new = """let transcription = result.bestTranscription
                let segments = transcription.segments
                var start = 0
                if segments.count > 1 {
                    for i in 1..<segments.count {
                        let previous = segments[i - 1]
                        let next = segments[i]
                        if previous.duration > 0 && next.timestamp - (previous.timestamp + previous.duration) >= 0.7 {
                            start = i
                        }
                    }
                }
                let full = transcription.formattedString as NSString
                let offset = segments.isEmpty ? 0 : segments[start].substringRange.location
                let text = offset >= 0 && offset < full.length ? full.substring(from: offset) : transcription.formattedString"""
p.write_text(s.replace(old, new, 1))
print("Latest phrase extraction applied without waiting for ASR final.")

````

## v623-quota-core.py

Git blob: fde6d124d12bb3837b75a53264756095e0907131

````python
from pathlib import Path
p = Path("LiveSub/Views/UsageLedger.swift")
p.write_text(r'''import Foundation

struct UsageLedger: Codable {
    var period: String
    var usedSeconds: Double = 0
    var firstPeriod: String
    init(period: String) {
        self.period = period
        self.firstPeriod = period
    }
    mutating func rollover(to next: String) {
        guard next > period else { return }
        period = next
        usedSeconds = 0
    }
    func remaining(limitMinutes: Int) -> Double {
        max(0, Double(limitMinutes) * 60 - usedSeconds)
    }
    var freeMinutes: Int { period == firstPeriod ? 30 : 20 }
    mutating func consume(seconds: Double, limitMinutes: Int) -> Bool {
        guard seconds.isFinite, seconds > 0, seconds <= remaining(limitMinutes: limitMinutes) else { return false }
        usedSeconds += seconds
        return true
    }
}
struct UsageLedgerStorage {
    let url: URL
    func load(period: String) throws -> UsageLedger {
        guard FileManager.default.fileExists(atPath: url.path) else {
            return UsageLedger(period: period)
        }
        var ledger = try JSONDecoder().decode(UsageLedger.self, from: Data(contentsOf: url))
        guard ledger.usedSeconds.isFinite, ledger.usedSeconds >= 0 else {
            throw CocoaError(.fileReadCorruptFile)
        }
        ledger.rollover(to: period)
        return ledger
    }
    func save(_ ledger: UsageLedger) throws {
        let directory = url.deletingLastPathComponent()
        if !FileManager.default.fileExists(atPath: directory.path) {
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        }
        try JSONEncoder().encode(ledger).write(to: url, options: .atomic)
    }
}
enum SubscriptionAllowance {
    static func minutes(for productID: String) -> Int? {
        switch productID {
        case "com.premiumlivesub.basic.monthly", "com.premiumlivesub.basic.yearly": return 400
        case "com.premiumlivesub.pro.monthly", "com.premiumlivesub.pro.yearly": return 1200
        case "com.premiumlivesub.max.monthly", "com.premiumlivesub.max.yearly": return 3000
        default: return nil
        }
    }
    static func effectiveLimit(verifiedIDs: Set<String>, freeMinutes: Int) -> Int {
        verifiedIDs.compactMap { minutes(for: $0) }.max() ?? freeMinutes
    }
}
@MainActor
final class UsageMeter {
    private let storage: UsageLedgerStorage
    private var cachedLedger: UsageLedger?
    private var dirtySeconds = 0.0
    private func ledger(for period: String) throws -> UsageLedger {
        if let cached = cachedLedger, period <= cached.period { return cached }
        try flush()
        let loaded = try storage.load(period: period)
        cachedLedger = loaded
        return loaded
    }
    func flush() throws {
        guard dirtySeconds > 0, let cached = cachedLedger else { return }
        try storage.save(cached)
        dirtySeconds = 0
    }
    private let checkpointSeconds: Double
    init(storage: UsageLedgerStorage, checkpointSeconds: Double = 0) { self.storage = storage; self.checkpointSeconds = checkpointSeconds }
    static let shared = UsageMeter(storage: UsageLedgerStorage(url: FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("PremiumLiveSub/usage.json")), checkpointSeconds: 1)
    static func currentPeriod(now: Date = Date()) -> String {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(secondsFromGMT: 0)!
        let parts = calendar.dateComponents([.year, .month], from: now)
        return String(format: "%04d-%02d", parts.year!, parts.month!)
    }
    func remaining(period: String, verifiedIDs: Set<String>) throws -> Double {
        let ledger = try ledger(for: period)
        let limit = SubscriptionAllowance.effectiveLimit(verifiedIDs: verifiedIDs, freeMinutes: ledger.freeMinutes)
        return ledger.remaining(limitMinutes: limit)
    }
    func charge(seconds: Double, period: String, verifiedIDs: Set<String>) throws -> Bool {
        var ledger = try ledger(for: period)
        let limit = SubscriptionAllowance.effectiveLimit(verifiedIDs: verifiedIDs, freeMinutes: ledger.freeMinutes)
        guard ledger.consume(seconds: seconds, limitMinutes: limit) else { return false }
        let pending = dirtySeconds + seconds
        if pending >= checkpointSeconds || ledger.remaining(limitMinutes: limit) <= 0 {
            try storage.save(ledger)
            dirtySeconds = 0
        } else {
            dirtySeconds = pending
        }
        cachedLedger = ledger
        return true
    }
}
''')

````

## v621-storekit.py

Git blob: 4b7f4f91c1f985d1880b54efdda4ebf18ff4b36c

````python
from pathlib import Path
import json

views = Path("LiveSub/Views")
views.mkdir(parents=True, exist_ok=True)

store = r'''import Foundation
import Combine
import StoreKit

@MainActor
final class PremiumStore: ObservableObject {
    static let productIDs = [
        "com.premiumlivesub.basic.monthly",
        "com.premiumlivesub.basic.yearly",
        "com.premiumlivesub.pro.monthly",
        "com.premiumlivesub.pro.yearly",
        "com.premiumlivesub.max.monthly",
        "com.premiumlivesub.max.yearly"
    ]

    static let shared = PremiumStore()

    @Published private(set) var products: [Product] = []
    @Published private(set) var activeProductIDs: Set<String> = []
    @Published var message = "Đang tải gói…"
    @Published var isBusy = false
    private var updatesTask: Task<Void, Never>?

    init() {
        updatesTask = Task { [weak self] in
            for await result in Transaction.updates {
                guard let self else { return }
                await self.handle(result)
            }
        }
        Task {
            await updateEntitlements()
            for await result in Transaction.unfinished {
                await handle(result)
            }
            await refresh()
        }
    }

    deinit { updatesTask?.cancel() }

    func refresh() async {
        do {
            products = try await Product.products(for: Self.productIDs)
                .sorted { $0.id < $1.id }
            message = products.isEmpty
                ? "Chưa có giá từ App Store."
                : "Giá do App Store cung cấp."
        } catch {
            message = "Unable to load plans: \(error.localizedDescription)"
        }
        await updateEntitlements()
    }

    func purchase(_ product: Product) async {
        guard !isBusy else { return }
        isBusy = true
        defer { isBusy = false }
        do {
            switch try await product.purchase() {
            case .success(let result):
                await handle(result)
            case .pending:
                message = "Purchase is pending App Store approval."
            case .userCancelled:
                message = "Purchase cancelled."
            @unknown default:
                message = "Purchase could not be completed."
            }
        } catch {
            message = "Purchase failed: \(error.localizedDescription)"
        }
    }

    func restore() async {
        guard !isBusy else { return }
        isBusy = true
        defer { isBusy = false }
        do {
            try await AppStore.sync()
            await updateEntitlements()
            message = activeProductIDs.isEmpty ? "Không tìm thấy gói còn hiệu lực." : "Đã khôi phục gói Premium."
        } catch {
            message = "Restore failed: \(error.localizedDescription)"
        }
    }

    private func handle(_ result: VerificationResult<Transaction>) async {
        guard case .verified(let transaction) = result else {
            message = "The App Store could not verify this transaction."
            return
        }
        guard Self.productIDs.contains(transaction.productID) else { return }
        await updateEntitlements()
        // Acknowledge only verified, recognized transactions after refreshing access.
        await transaction.finish()
        message = activeProductIDs.contains(transaction.productID)
            ? "Đã xác minh gói Premium."
            : "Giao dịch đã cập nhật; gói không còn hiệu lực."
    }

    func updateEntitlements() async {
        var active = Set<String>()
        for await result in Transaction.currentEntitlements {
            guard case .verified(let transaction) = result,
                  Self.productIDs.contains(transaction.productID),
                  transaction.revocationDate == nil,
                  !transaction.isUpgraded
            // currentEntitlements includes subscribed and billing grace-period access.
            else { continue }
            active.insert(transaction.productID)
        }
        activeProductIDs = active
    }

    var hasPremium: Bool { !activeProductIDs.isEmpty }
    var remainingLabel: String {
        do {
            let seconds = try UsageMeter.shared.remaining(period: UsageMeter.currentPeriod(), verifiedIDs: activeProductIDs)
            return "Còn \(Int(seconds / 60)) phút"
        } catch {
            return "Không đọc được hạn mức"
        }
    }
    var allowanceLabel: String {
        if let minutes = activeProductIDs.compactMap({ SubscriptionAllowance.minutes(for: $0) }).max() {
            return "\(minutes) phút/tháng"
        }
        return "Gói miễn phí"
    }
}
'''
(views / "PremiumStore.swift").write_text(store)

view = r'''import SwiftUI
import StoreKit

struct PremiumPlansView: View {
    @ObservedObject private var store = PremiumStore.shared
    @Environment(\.scenePhase) private var scenePhase

    var body: some View {
        Form {
            Section {
                Text(store.allowanceLabel).font(.headline)
                Text(store.remainingLabel).font(.subheadline)
                Label(store.hasPremium ? "Premium đang hoạt động" : "Chọn gói",
                      systemImage: store.hasPremium ? "checkmark.seal.fill" : "crown.fill")
                    .font(.headline)
                Text("Gói tự động gia hạn theo tháng hoặc năm. Bạn có thể quản lý hoặc hủy trong tài khoản Apple. Giá và điều khoản thanh toán được Apple hiển thị trước khi xác nhận.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }

            ForEach(["Basic", "Pro", "Max"], id: \.self) { name in
                let planKey = name.lowercased()
                let products = store.products.filter { $0.id.contains("." + planKey + ".") }
                if products.isEmpty {
                    Section(name) {
                        Text(name == "Basic" ? "400 phút/tháng" : name == "Pro" ? "1.200 phút/tháng" : "3.000 phút/tháng")
                        Text(name == "Basic" ? "99.000 đ / tháng · 999.000 đ / năm" : name == "Pro" ? "249.000 đ / tháng · 2.490.000 đ / năm" : "499.000 đ / tháng · 4.990.000 đ / năm")
                        Text("Giá xem trước tại Việt Nam — chưa mở thanh toán").font(.caption).foregroundStyle(.secondary)
                    }
                } else {
                    Section(name) {
                    ForEach(products, id: \.id) { product in
                        HStack(spacing: 12) {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(product.displayName).font(.headline)
                                Text(name == "Basic" ? "400 phút/tháng" : name == "Pro" ? "1.200 phút/tháng" : "3.000 phút/tháng").font(.caption)
                                Text(product.description)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                Text(product.displayPrice + (product.id.hasSuffix(".yearly") ? " / năm" : " / tháng"))
                                    .font(.subheadline.weight(.semibold))
                            }
                            Spacer()
                            Button("Đăng ký") {
                                Task { await store.purchase(product) }
                            }
                            .buttonStyle(.borderedProminent)
                            .disabled(true)
                        }
                    }
                    }
                }
            }

            Section {
                Button("Khôi phục giao dịch") { Task { await store.restore() } }
                    .disabled(store.isBusy)
                Button("Làm mới gói") { Task { await store.refresh() } }
                    .disabled(store.isBusy)
                Link("Quản lý hoặc hủy thuê bao",
                     destination: URL(string: "https://apps.apple.com/account/subscriptions")!)
                Link("Điều khoản sử dụng của Apple", destination: URL(string: "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")!)
                Text("Đang xem trước gói; chưa mở thanh toán.")
                    .font(.footnote)
                Text(store.message)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Gói Premium")
        .task { await store.refresh() }
        .onChange(of: scenePhase) { phase in
            if phase == .active { Task { await store.updateEntitlements() } }
        }
    }
}
'''
import os
if os.environ.get("PREMIUM_QUOTA_QA") == "1":
    assert view.count(".disabled(true)") == 1
    view = view.replace(".disabled(true)", ".disabled(store.isBusy)", 1)
    view = view.replace("Đang xem trước gói; chưa mở thanh toán.", "Bản QA — chỉ kiểm thử với môi trường thanh toán giả lập.")
(views / "PremiumPlansView.swift").write_text(view)

p = Path("LiveSub/Views/ContentView.swift")
s = p.read_text()
marker = "                actionsSection"
assert marker in s
s = s.replace(marker, marker + '\n                NavigationLink("Gói Premium") { PremiumPlansView() }.task { await PremiumStore.shared.refresh() }', 1)
p.write_text(s)

# Independent text/photo tools; no live recognizer changes.
(views / "PremiumTextTools.swift").write_text("import SwiftUI\nimport Translation\nimport PhotosUI\nimport Vision\nimport UIKit\nimport AVFoundation\n\n@available(iOS 18.0, *)\nstruct PremiumTextTools: View {\n    var imageMode = false\n    @State private var previewImage: UIImage?\n    @State private var regions: [NormalizedRect] = []\n    @State private var regionTexts: [String] = []\n    @State private var translatedRegions: [String] = []\n    @State private var showTranslated = true\n    @State private var showRegions = true\n    @State private var input = \"\"\n    @State private var output = \"\"\n    @State private var status = \"\"\n    @State private var source = \"zh-Hans\"\n    @State private var target = \"vi\"\n    @State private var config: TranslationSession.Configuration?\n    @State private var photo: PhotosPickerItem?\n    @State private var camera = false\n    @State private var busy = false\n    @State private var speaker = AVSpeechSynthesizer()\n    private let languages = [\"zh-Hans\", \"vi\", \"en\", \"ja\", \"ko\", \"fr\", \"de\", \"es\"]\n    var body: some View {\n        Form {\n            Section(\"Ngôn ngữ\") {\n                Picker(\"Nguồn\", selection: $source) { ForEach(languages, id: \\.self) { Text(Locale.current.localizedString(forIdentifier: $0) ?? $0).tag($0) } }\n                Picker(\"Đích\", selection: $target) { ForEach(languages, id: \\.self) { Text(Locale.current.localizedString(forIdentifier: $0) ?? $0).tag($0) } }\n                Button(\"Đảo ngôn ngữ\") { let old = source; source = target; target = old; output = \"\"; translatedRegions = [] }\n            }.disabled(busy)\n            if let image = previewImage {\n                Section(\"Ảnh gốc\") {\n                    Image(uiImage: image)\n                        .resizable()\n                        .aspectRatio(contentMode: .fit)\n                        .overlay {\n                            if showRegions {\n                                GeometryReader { proxy in\n                                    ForEach(regions.indices, id: \\.self) { index in\n                                        let rect = regions[index].toImageCoordinates(proxy.size, origin: .upperLeft)\n                                        Group {\n                                            if showTranslated && translatedRegions.indices.contains(index) {\n                                                Text(translatedRegions[index])\n                                                    .font(.system(size: max(8, min(18, rect.height * 0.8))))\n                                                    .minimumScaleFactor(0.4)\n                                                    .foregroundStyle(Color.primary)\n                                                    .frame(width: max(1, rect.width), height: max(1, rect.height))\n                                                    .background(Color(uiColor: .systemBackground))\n                                            } else {\n                                                Rectangle().stroke(Color.teal, lineWidth: 2)\n                                                    .frame(width: rect.width, height: rect.height)\n                                            }\n                                        }.position(x: rect.midX, y: rect.midY)\n                                    }\n                                }.allowsHitTesting(false)\n                            }\n                        }\n                    Toggle(\"Hiện vùng chữ nhận diện\", isOn: $showRegions)\n                    if !translatedRegions.isEmpty { Toggle(\"Hiện bản dịch trên ảnh\", isOn: $showTranslated) }\n                }\n            }\n            Section(imageMode ? \"Ảnh cần dịch\" : \"Văn bản nguồn\") {\n                TextEditor(text: $input)\n                    .scrollContentBackground(.hidden)\n                    .frame(minHeight: 140)\n                    .padding(8)\n                    .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 16))\n                    .overlay(RoundedRectangle(cornerRadius: 16).stroke(Color.secondary.opacity(0.2)))\n                    .disabled(busy)\n                Button(\"Xóa văn bản\", systemImage: \"xmark.circle\") { input = \"\"; output = \"\"; status = \"\"; translatedRegions = []; regionTexts = []; regions = []; previewImage = nil }.disabled(busy || input.isEmpty)\n                PhotosPicker(selection: $photo, matching: .images) { Label(\"Chọn ảnh\", systemImage: \"photo\") }.disabled(busy)\n                Button { Task { if await AVCaptureDevice.requestAccess(for: .video) { camera = true } else { status = \"Hãy cấp quyền camera trong Cài đặt.\" } } } label: { Label(\"Chụp ảnh\", systemImage: \"camera\") }\n                    .disabled(busy || !UIImagePickerController.isSourceTypeAvailable(.camera))\n                Button(\"Dịch ngay\") {\n                    output = \"\"; status = \"Đang dịch…\"; busy = true\n                    let next = TranslationSession.Configuration(source: Locale.Language(identifier: source), target: Locale.Language(identifier: target))\n                    if config == next { config?.invalidate() } else { config = next }\n                }.buttonStyle(.borderedProminent)\n                    .tint(Color(red: 0.03, green: 0.50, blue: 0.45))\n                    .disabled(busy || input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || source == target)\n            }\n            Section(\"Bản dịch\") {\n                Text(output.isEmpty ? \"Bản dịch sẽ xuất hiện ở đây\" : output)\n                    .foregroundStyle(output.isEmpty ? Color.secondary : Color.primary)\n                    .textSelection(.enabled)\n                    .frame(maxWidth: .infinity, minHeight: 100, alignment: .topLeading)\n                    .padding(12)\n                    .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 16))\n                Button(\"Sao chép\") { UIPasteboard.general.string = output }.disabled(output.isEmpty)\n                Button(\"Phát âm\") {\n                    let utterance = AVSpeechUtterance(string: output)\n                    utterance.voice = AVSpeechSynthesisVoice(language: target)\n                    speaker.stopSpeaking(at: .immediate)\n                    speaker.speak(utterance)\n                }.disabled(output.isEmpty)\n                Text(status).font(.footnote)\n            }\n        }\n        .navigationTitle(imageMode ? \"Dịch ảnh\" : \"Dịch văn bản\")\n        .translationTask(config) { session in\n            do {\n                let availability = await LanguageAvailability().status(from: Locale.Language(identifier: source), to: Locale.Language(identifier: target))\n                guard availability != .unsupported else { status = \"Thiết bị chưa hỗ trợ cặp ngôn ngữ này.\"; busy = false; return }\n                translatedRegions = []\n                if imageMode && !regionTexts.isEmpty && input == regionTexts.joined(separator: \"\\n\") {\n                    let requests = regionTexts.map { TranslationSession.Request(sourceText: $0) }\n                    let responses = try await session.translations(from: requests)\n                    guard responses.count == regions.count else { status = \"Kết quả dịch ảnh chưa đầy đủ. Vui lòng thử lại.\"; busy = false; return }\n                    translatedRegions = responses.map { $0.targetText }\n                    output = translatedRegions.joined(separator: \"\\n\")\n                    showRegions = true\n                    showTranslated = true\n                } else {\n                    output = try await session.translate(input).targetText\n                }\n                status = \"\"\n            }\n            catch { status = \"Không dịch được. Kiểm tra cặp ngôn ngữ và tải mô hình.\"; output = \"\" }\n            busy = false\n        }\n        .onChange(of: photo) { _, item in\n            guard let item else { return }\n            busy = true\n            Task {\n                defer { busy = false; photo = nil }\n                do { if let data = try await item.loadTransferable(type: Data.self) { await recognize(data) } else { status = \"Không đọc được ảnh\" } }\n                catch { status = \"Không đọc được ảnh\" }\n            }\n        }\n        .sheet(isPresented: $camera) {\n            PremiumCamera { data in\n                camera = false\n                if let data { busy = true; Task { await recognize(data); busy = false } }\n            }\n        }\n    }\n    private func recognize(_ data: Data) async {\n        output = \"\"; input = \"\"; regions = []; regionTexts = []; translatedRegions = []; previewImage = UIImage(data: data); status = \"Đang nhận diện chữ…\"\n        do {\n            var request = RecognizeTextRequest()\n            request.recognitionLevel = .accurate\n            request.automaticallyDetectsLanguage = true\n            let lines = try await request.perform(on: data)\n            let recognized = lines.compactMap { line -> (NormalizedRect, String)? in\n                guard let text = line.topCandidates(1).first?.string else { return nil }\n                return (line.boundingBox, text)\n            }\n            regions = recognized.map { $0.0 }\n            regionTexts = recognized.map { $0.1 }\n            input = regionTexts.joined(separator: \"\\n\")\n            status = input.isEmpty ? \"Không tìm thấy chữ\" : \"Đã nhận diện. Chỉnh sửa rồi bấm Dịch ngay.\"\n        } catch { status = \"Không nhận diện được ảnh\" }\n    }\n}\n\nstruct PremiumCamera: UIViewControllerRepresentable {\n    let completion: (Data?) -> Void\n    func makeCoordinator() -> Coordinator { Coordinator(completion) }\n    func makeUIViewController(context: Context) -> UIImagePickerController {\n        let picker = UIImagePickerController()\n        picker.sourceType = .camera\n        picker.delegate = context.coordinator\n        return picker\n    }\n    func updateUIViewController(_ uiViewController: UIImagePickerController, context: Context) {}\n    final class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {\n        let completion: (Data?) -> Void\n        init(_ completion: @escaping (Data?) -> Void) { self.completion = completion }\n        func imagePickerControllerDidCancel(_ picker: UIImagePickerController) { completion(nil) }\n        func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {\n            completion((info[.originalImage] as? UIImage)?.jpegData(compressionQuality: 0.9))\n        }\n    }\n}\n")
s = p.read_text()
marker = '                NavigationLink("Gói Premium")'
assert marker in s
s = s.replace(marker, '                if #available(iOS 18.0, *) { NavigationLink("Dịch văn bản và ảnh") { PremiumTextTools() } }\n' + marker, 1)
p.write_text(s)

import plistlib
info = Path("LiveSub/Resources/Info.plist")
with info.open("rb") as f: data = plistlib.load(f)
data["NSCameraUsageDescription"] = "Premium Live Sub sử dụng camera để chụp ảnh và nhận diện chữ cần dịch."
with info.open("wb") as f: plistlib.dump(data, f)

# Navigation shell keeps the original live view mounted beneath tool pages.
s = p.read_text()
anchor = "    public var body: some View {"
assert s.count(anchor) == 1
s = s.replace(anchor, r'''    @State private var premiumTab = 0
    private let premiumTint = Color(red: 0.03, green: 0.50, blue: 0.45)

    public var body: some View {
        ZStack {
            premiumLiveBody
                .navigationViewStyle(.stack)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .opacity(premiumTab == 0 || premiumTab == 4 ? 1 : 0)
                .allowsHitTesting(premiumTab == 0 || premiumTab == 4)
                .accessibilityHidden(premiumTab != 0 && premiumTab != 4)
            ForEach([1, 2], id: \.self) { tab in
                NavigationView {
                    if #available(iOS 18.0, *) {
                        PremiumTextTools(imageMode: tab == 2)
                    } else {
                        Text("Cần iOS 18 trở lên")
                    }
                }.navigationViewStyle(.stack)
                    .opacity(premiumTab == tab ? 1 : 0)
                    .allowsHitTesting(premiumTab == tab)
                    .accessibilityHidden(premiumTab != tab)
            }
            if premiumTab == 3 {
                NavigationView { PremiumPlansView() }.navigationViewStyle(.stack)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color(uiColor: .systemGroupedBackground).ignoresSafeArea())
        .safeAreaInset(edge: .bottom, spacing: 0) {
            HStack(spacing: 0) {
                premiumTabButton(0, "Live Sub", "captions.bubble")
                premiumTabButton(1, "Văn bản", "character.bubble")
                premiumTabButton(2, "Dịch ảnh", "camera")
                premiumTabButton(3, "Premium", "crown")
                premiumTabButton(4, "Cài đặt", "gearshape")
            }
            .padding(.vertical, 4)
            .background(.regularMaterial)
        }
        .tint(premiumTint)
        .onChange(of: showSettings) { value in
            if !value && premiumTab == 4 { premiumTab = 0 }
        }
    }

    private func premiumTabButton(_ index: Int, _ title: String, _ symbol: String) -> some View {
        Button {
            premiumTab = index
            if index == 4 { showSettings = true }
        } label: {
            VStack(spacing: 4) {
                Image(systemName: symbol).font(.system(size: 21))
                Text(title).font(.caption.weight(premiumTab == index ? .semibold : .regular))
                    .lineLimit(1)
                    .minimumScaleFactor(0.8)
            }
            .foregroundStyle(premiumTab == index ? premiumTint : Color.secondary)
            .frame(maxWidth: .infinity, minHeight: 44)
            .contentShape(Rectangle())
            .accessibilityLabel(title)
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(premiumTab == index ? .isSelected : [])
    }

    private var premiumLiveBody: some View {''', 1)
s = s.replace('                if #available(iOS 18.0, *) { NavigationLink("Dịch văn bản và ảnh") { PremiumTextTools() } }\n', '', 1)
s = s.replace('                NavigationLink("Gói Premium") { PremiumPlansView() }.task { await PremiumStore.shared.refresh() }\n', '', 1)
p.write_text(s)

# Compact live navigation title; preserve original settings and live hosts.
s = p.read_text()
s = s.replace('.navigationBarTitleDisplayMode(.large)', '.navigationBarTitleDisplayMode(.inline)')
s = s.replace('.navigationTitle("Premium Live Sub")', '.navigationTitle("Premium Live Sub").navigationBarTitleDisplayMode(.inline)')
p.write_text(s)

# Vietnamese presentation labels only; never rewrite recognition or translation data.
s = p.read_text()
for old, new in [("I'm hearing", "Ngôn ngữ nguồn"), ("Subtitles in", "Ngôn ngữ dịch"), ("Swap languages", "Đảo ngôn ngữ"), ("Languages", "Ngôn ngữ"), ("LANGUAGES", "NGÔN NGỮ"), ("Ready", "Sẵn sàng")]:
    for prefix in ("Text(", "Label(", "Picker(", "Section(", "Button(", "Toggle("):
        s = s.replace(prefix + '"' + old + '"', prefix + '"' + new + '"')
p.write_text(s)

````

## v624-audio-meter.py

Git blob: 2fbc32d4efdee8612cc2a3887b7097a7063f788e

````python
from pathlib import Path
import os
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
anchor="    private var shouldKeepRecognizing = false"
assert anchor in s
s=s.replace(anchor,anchor+'''
    // Preview only: enable enforcement after physical-device acceptance.
    private let enforceUsageQuota = false
    private func admitAudio(_ buffer: AVAudioPCMBuffer) -> Bool {
        guard enforceUsageQuota else { return true }
        guard buffer.format.sampleRate.isFinite, buffer.format.sampleRate > 0, buffer.frameLength > 0 else { return false }
        let seconds = Double(buffer.frameLength) / buffer.format.sampleRate
        guard seconds.isFinite, seconds > 0 else { return false }
        do {
            let allowed = try UsageMeter.shared.charge(seconds: seconds, period: UsageMeter.currentPeriod(), verifiedIDs: PremiumStore.shared.activeProductIDs)
            if !allowed { statusMessage = "Đã hết phút sử dụng" }
            return allowed
        } catch {
            statusMessage = "Không đọc được hạn mức"
            return false
        }
    }
''',1)
old="            request.append(buffer)"
assert s.count(old)==1
s=s.replace(old,"            guard admitAudio(buffer) else { return }\n"+old,1)
old="                self.recognitionRequest?.append(buffer)"
assert s.count(old)==1
s=s.replace(old,"                guard let request = self.recognitionRequest, self.admitAudio(buffer) else { return }\n                request.append(buffer)",1)
anchor="    public func stopStreaming() {"
assert anchor in s
s=s.replace(anchor,anchor+'''
        if enforceUsageQuota {
            do { try UsageMeter.shared.flush() }
            catch { statusMessage = "Không lưu được thời lượng" }
        }
''',1)
if os.environ.get('PREMIUM_QUOTA_QA') == '1':
    s = s.replace('private let enforceUsageQuota = false', 'private let enforceUsageQuota = true', 1)
p.write_text(s)

````
