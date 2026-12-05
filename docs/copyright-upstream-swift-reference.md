# Bản sao đối chiếu mã Swift kế thừa

Nguồn https://github.com/martinfou/live-sub/tree/a0a1af0b124e852150c4e39864d8770e632b2e1d; README tuyên bố MIT, thông báo bản quyền còn cần xác minh. Không phải mã hợp nhất, không yêu cầu bảo hộ phần kế thừa. Lưu nội bộ.

## ios/LiveSub/App/BackgroundKeepAlive.swift
Blob: 74a5fcbca8f7a02b1f6c368dd76a46f7363873b2

````swift
//
//  BackgroundKeepAlive.swift
//  LiveSub
//
//  iOS suspends background apps that are not actively playing/recording audio.
//  While suspended, the loopback socket server stops accepting data from the
//  ReplayKit broadcast extension. Playing inaudible silence (mixed with other
//  audio, so YouTube is never interrupted) keeps the app running.
//
import Foundation
import AVFoundation
import UIKit

public final class BackgroundKeepAlive {
    public static let shared = BackgroundKeepAlive()

    private var player: AVAudioPlayer?
    private var observersInstalled = false

    private init() {}

    public func start() {
        configureSession()
        installObservers()

        if player == nil {
            player = try? AVAudioPlayer(data: Self.silentWAV())
            player?.numberOfLoops = -1
            player?.volume = 0.0
            player?.prepareToPlay()
        }
        if player?.isPlaying != true {
            player?.play()
        }
    }

    /// Call after anything changes the audio session category (e.g. leaving mic mode).
    public func ensureRunning() {
        start()
    }

    private func configureSession() {
        do {
            let session = AVAudioSession.sharedInstance()
            try session.setCategory(.playback, mode: .default, options: [.mixWithOthers])
            try session.setActive(true)
        } catch {
            print("[KeepAlive] Session error: \(error)")
        }
    }

    private func installObservers() {
        guard !observersInstalled else { return }
        observersInstalled = true
        NotificationCenter.default.addObserver(
            forName: AVAudioSession.interruptionNotification,
            object: nil, queue: .main
        ) { [weak self] note in
            guard let raw = note.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
                  AVAudioSession.InterruptionType(rawValue: raw) == .ended else { return }
            self?.start()
        }
        NotificationCenter.default.addObserver(
            forName: UIApplication.didEnterBackgroundNotification,
            object: nil, queue: .main
        ) { [weak self] _ in
            self?.start()
        }
    }

    /// One second of 16-bit mono 8 kHz silence as an in-memory WAV file.
    private static func silentWAV() -> Data {
        let sampleRate: UInt32 = 8000
        let dataSize = UInt32(sampleRate * 2)
        var d = Data()
        func u32(_ v: UInt32) { var x = v.littleEndian; d.append(Data(bytes: &x, count: 4)) }
        func u16(_ v: UInt16) { var x = v.littleEndian; d.append(Data(bytes: &x, count: 2)) }
        d.append("RIFF".data(using: .ascii)!); u32(36 + dataSize)
        d.append("WAVE".data(using: .ascii)!)
        d.append("fmt ".data(using: .ascii)!); u32(16)
        u16(1); u16(1); u32(sampleRate); u32(sampleRate * 2); u16(2); u16(16)
        d.append("data".data(using: .ascii)!); u32(dataSize)
        d.append(Data(count: Int(dataSize)))
        return d
    }
}

````

## ios/LiveSub/App/LiveSubApp.swift
Blob: 0a9d28a2eaf1212755a895aae4fee9055c49189d

````swift
//
//  LiveSubApp.swift
//  LiveSub
//
import SwiftUI
import AVFoundation
import CoreMedia

@main
struct LiveSubApp: App {
    @StateObject private var speechRecognizer = SpeechRecognizer()

    init() {
        // Keeps the app (and the broadcast socket server) running while the user
        // is in YouTube/Safari/etc. Mixes with other audio, so nothing is interrupted.
        BackgroundKeepAlive.shared.start()
    }

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(speechRecognizer)
                .onAppear {
                    IPCController.shared.startIfNeeded(speechRecognizer: speechRecognizer)
                    PiPManager.shared.configure(with: speechRecognizer)
                }
        }
    }
}

/// Owns the loopback socket server for the whole process lifetime (started exactly once).
final class IPCController {
    static let shared = IPCController()

    private let socketServer = AudioSocketServer()
    private var coordinator: SocketCoordinator?
    private var started = false

    @MainActor
    func startIfNeeded(speechRecognizer: SpeechRecognizer) {
        guard !started else { return }
        started = true
        let coord = SocketCoordinator(speechRecognizer: speechRecognizer)
        coordinator = coord
        socketServer.delegate = coord
        socketServer.start()
        print("[LiveSubApp] IPC TCP SocketServer started on localhost.")
    }
}

final class SocketCoordinator: AudioSocketServerDelegate {
    private let speechRecognizer: SpeechRecognizer

    init(speechRecognizer: SpeechRecognizer) {
        self.speechRecognizer = speechRecognizer
    }

    func audioSocketServer(_ server: AudioSocketServer, didReceivePCMData data: Data, asbd: AudioStreamBasicDescription) {
        Task { @MainActor in
            speechRecognizer.appendPCMData(data, asbd: asbd)
        }
    }

    func audioSocketServer(_ server: AudioSocketServer, didReceiveDebug text: String) {
        Task { @MainActor in
            speechRecognizer.debugInfo = text
        }
    }

    func audioSocketServerDidConnectClient(_ server: AudioSocketServer) {
        Task { @MainActor in
            speechRecognizer.isConnectedToBroadcast = true
            speechRecognizer.statusMessage = "Broadcast connected"
            speechRecognizer.startStreaming()
        }
    }

    func audioSocketServerDidDisconnectClient(_ server: AudioSocketServer) {
        Task { @MainActor in
            speechRecognizer.isConnectedToBroadcast = false
            speechRecognizer.statusMessage = "Broadcast ended"
            if !speechRecognizer.isMicMode {
                speechRecognizer.stopStreaming()
            }
        }
    }
}

````

## ios/LiveSub/IPC/AudioSocketServer.swift
Blob: 7d225496c530b667ba6f6a5054cd26131a9820f3

````swift
//
//  AudioSocketServer.swift
//  LiveSub
//
import Foundation
import os.log
import CoreMedia

public protocol AudioSocketServerDelegate: AnyObject {
    func audioSocketServer(_ server: AudioSocketServer, didReceivePCMData data: Data, asbd: AudioStreamBasicDescription)
    func audioSocketServer(_ server: AudioSocketServer, didReceiveDebug text: String)
    func audioSocketServerDidConnectClient(_ server: AudioSocketServer)
    func audioSocketServerDidDisconnectClient(_ server: AudioSocketServer)
}

public final class AudioSocketServer {
    public weak var delegate: AudioSocketServerDelegate?
    private var serverFD: Int32 = -1
    private var clientFD: Int32 = -1
    private var isRunning = false
    private let queue = DispatchQueue(label: "com.livesub.tcpServer", qos: .userInitiated)
    private let logger = Logger(subsystem: "com.livesub.app", category: "AudioSocketServer")

    public init() {}

    public func start() {
        queue.async { [weak self] in
            self?.setupAndListen()
        }
    }

    private func setupAndListen() {
        stop()

        serverFD = socket(AF_INET, SOCK_STREAM, 0)
        guard serverFD >= 0 else {
            logger.error("Failed to create TCP socket")
            return
        }

        var opt: Int32 = 1
        setsockopt(serverFD, SOL_SOCKET, SO_REUSEADDR, &opt, socklen_t(MemoryLayout<Int32>.size))
        #if canImport(Darwin)
        setsockopt(serverFD, SOL_SOCKET, SO_NOSIGPIPE, &opt, socklen_t(MemoryLayout<Int32>.size))
        #endif

        var addr = sockaddr_in()
        addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
        addr.sin_family = sa_family_t(AF_INET)
        addr.sin_port = AudioSocketConstants.tcpPort.bigEndian
        addr.sin_addr.s_addr = inet_addr("127.0.0.1")

        let len = socklen_t(MemoryLayout<sockaddr_in>.size)
        let bindResult = withUnsafePointer(to: &addr) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                Darwin.bind(serverFD, $0, len)
            }
        }

        guard bindResult == 0 else {
            logger.error("Failed to bind TCP socket on port \(AudioSocketConstants.tcpPort)")
            stop()
            return
        }

        guard Darwin.listen(serverFD, 5) == 0 else {
            logger.error("Failed to listen on TCP socket")
            stop()
            return
        }

        isRunning = true
        logger.info("AudioSocketServer listening on 127.0.0.1:\(AudioSocketConstants.tcpPort)")

        while isRunning {
            var clientAddr = sockaddr_in()
            var clientLen = socklen_t(MemoryLayout<sockaddr_in>.size)
            let fd = withUnsafeMutablePointer(to: &clientAddr) {
                $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                    Darwin.accept(serverFD, $0, &clientLen)
                }
            }

            guard fd >= 0 else { continue }
            clientFD = fd
            var optVal: Int32 = 1
            #if canImport(Darwin)
            setsockopt(fd, SOL_SOCKET, SO_NOSIGPIPE, &optVal, socklen_t(MemoryLayout<Int32>.size))
            #endif

            logger.info("Broadcast extension connected via TCP loopback!")
            DispatchQueue.main.async { [weak self] in
                guard let self = self else { return }
                self.delegate?.audioSocketServerDidConnectClient(self)
            }

            readLoop(fd: fd)
        }
    }

    private func readLoop(fd: Int32) {
        let asbdSize = MemoryLayout<AudioStreamBasicDescription>.size

        while isRunning {
            // Read 4-byte payload size
            var payloadSizeBE: UInt32 = 0
            let headerBytes = Darwin.recv(fd, &payloadSizeBE, 4, MSG_WAITALL)
            guard headerBytes == 4 else { break }

            let totalPayloadSize = Int(UInt32(bigEndian: payloadSizeBE))
            guard totalPayloadSize > asbdSize, totalPayloadSize < 1_000_000 else { break }

            // Read ASBD
            var asbd = AudioStreamBasicDescription()
            let asbdBytes = Darwin.recv(fd, &asbd, asbdSize, MSG_WAITALL)
            guard asbdBytes == asbdSize else { break }

            // Read raw PCM data
            let audioDataSize = totalPayloadSize - asbdSize
            var buffer = Data(count: audioDataSize)
            let bytesRead = buffer.withUnsafeMutableBytes { ptr in
                Darwin.recv(fd, ptr.baseAddress, audioDataSize, MSG_WAITALL)
            }

            guard bytesRead == audioDataSize else { break }

            if asbd.mSampleRate < 0 {
                let text = String(data: buffer, encoding: .utf8) ?? "?"
                DispatchQueue.main.async { [weak self] in
                    guard let self = self else { return }
                    self.delegate?.audioSocketServer(self, didReceiveDebug: text)
                }
                continue
            }

            DispatchQueue.main.async { [weak self] in
                guard let self = self else { return }
                self.delegate?.audioSocketServer(self, didReceivePCMData: buffer, asbd: asbd)
            }
        }

        Darwin.close(fd)
        if clientFD == fd { clientFD = -1 }
        logger.info("Broadcast extension disconnected")
        DispatchQueue.main.async { [weak self] in
            guard let self = self else { return }
            self.delegate?.audioSocketServerDidDisconnectClient(self)
        }
    }

    public func stop() {
        isRunning = false
        if clientFD >= 0 { Darwin.close(clientFD); clientFD = -1 }
        if serverFD >= 0 { Darwin.close(serverFD); serverFD = -1 }
    }

    deinit {
        stop()
    }
}

````

## ios/LiveSub/PiP/PiPManager.swift
Blob: 8f750b2c29a3fc0197d8d9c8df401ac9a6925e57

````swift
//
//  PiPManager.swift
//  LiveSub
//
import AVKit
import SwiftUI
import Combine

public final class PiPManager: NSObject, ObservableObject, AVPictureInPictureControllerDelegate {
    public static let shared = PiPManager()

    @Published public var isPiPActive = false
    @Published public var isPiPSupported = false

    public let sourceView = UIView()
    private var pipController: AVPictureInPictureController?
    private var pipViewController: AVPictureInPictureVideoCallViewController?
    private var hostingController: UIHostingController<SubtitleOverlayView>?

    public func configure(with speechRecognizer: SpeechRecognizer) {
        guard AVPictureInPictureController.isPictureInPictureSupported() else {
            isPiPSupported = false
            return
        }
        isPiPSupported = true

        let overlay = SubtitleOverlayView(speechRecognizer: speechRecognizer)
        let host = UIHostingController(rootView: overlay)
        host.view.backgroundColor = .clear
        self.hostingController = host

        let callVC = AVPictureInPictureVideoCallViewController()
        callVC.preferredContentSize = CGSize(width: 360, height: 90)
        callVC.view.backgroundColor = .clear
        callVC.view.addSubview(host.view)

        host.view.translatesAutoresizingMaskIntoConstraints = false
        NSLayoutConstraint.activate([
            host.view.topAnchor.constraint(equalTo: callVC.view.topAnchor),
            host.view.bottomAnchor.constraint(equalTo: callVC.view.bottomAnchor),
            host.view.leadingAnchor.constraint(equalTo: callVC.view.leadingAnchor),
            host.view.trailingAnchor.constraint(equalTo: callVC.view.trailingAnchor)
        ])

        self.pipViewController = callVC

        let contentSource = AVPictureInPictureController.ContentSource(
            activeVideoCallSourceView: sourceView,
            contentViewController: callVC
        )

        pipController = AVPictureInPictureController(contentSource: contentSource)
        pipController?.delegate = self
        pipController?.canStartPictureInPictureAutomaticallyFromInline = true
    }

    public func togglePiP() {
        guard let pip = pipController else { return }
        if pip.isPictureInPictureActive {
            pip.stopPictureInPicture()
        } else {
            pip.startPictureInPicture()
        }
    }

    // MARK: - AVPictureInPictureControllerDelegate
    public func pictureInPictureControllerWillStartPictureInPicture(_ pictureInPictureController: AVPictureInPictureController) {
        DispatchQueue.main.async { self.isPiPActive = true }
    }

    public func pictureInPictureControllerDidStopPictureInPicture(_ pictureInPictureController: AVPictureInPictureController) {
        DispatchQueue.main.async { self.isPiPActive = false }
    }
}

public struct PiPSourceViewRepresentable: UIViewRepresentable {
    let view: UIView

    public init(view: UIView) {
        self.view = view
    }

    public func makeUIView(context: Context) -> UIView {
        view.backgroundColor = .clear
        view.isUserInteractionEnabled = false
        return view
    }

    public func updateUIView(_ uiView: UIView, context: Context) {}
}

````

## ios/LiveSub/PiP/SubtitleOverlayView.swift
Blob: 0409bbab83c41d87305db7cd446f5097e06a046d

````swift
//
//  SubtitleOverlayView.swift
//  LiveSub
//
import SwiftUI

public struct SubtitleOverlayView: View {
    @ObservedObject public var speechRecognizer: SpeechRecognizer
    @ObservedObject private var translationManager = TranslationManager.shared
    @AppStorage("fontSize") private var fontSize: Double = 16.0
    @AppStorage("backgroundOpacity") private var backgroundOpacity: Double = 0.85

    public init(speechRecognizer: SpeechRecognizer) {
        self.speechRecognizer = speechRecognizer
    }

    private var primaryText: String {
        if translationManager.isActiveTranslation && !translationManager.translatedText.isEmpty {
            return translationManager.translatedText
        }
        return speechRecognizer.transcript.isEmpty ? "Listening…" : speechRecognizer.transcript
    }

    private var showOriginalText: Bool {
        translationManager.isTranslationEnabled &&
        translationManager.showOriginalInPiP &&
        !translationManager.translatedText.isEmpty &&
        !speechRecognizer.transcript.isEmpty &&
        translationManager.sourceLanguage.langCode != translationManager.targetLanguage.langCode
    }

    public var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 18, style: .continuous)
                .fill(.ultraThinMaterial)
                .background(
                    RoundedRectangle(cornerRadius: 18, style: .continuous)
                        .fill(Color.black.opacity(backgroundOpacity))
                )
                .overlay(
                    RoundedRectangle(cornerRadius: 18, style: .continuous)
                        .strokeBorder(Color.white.opacity(0.18), lineWidth: 0.8)
                )
                .shadow(color: .black.opacity(0.5), radius: 10, x: 0, y: 5)

            HStack(alignment: .top, spacing: 10) {
                // Live Indicator Dot
                Circle()
                    .fill(speechRecognizer.isRecognizing ? Color.green : Color.orange)
                    .frame(width: 8, height: 8)
                    .padding(.top, 6)

                VStack(alignment: .leading, spacing: 3) {
                    // Header language tag
                    if translationManager.isTranslationEnabled {
                        HStack(spacing: 4) {
                            Text("\(translationManager.sourceLanguage.flag) \(translationManager.sourceLanguage.langCode.uppercased())")
                                .font(.system(size: 10, weight: .bold))
                                .foregroundColor(.cyan)
                            Image(systemName: "arrow.right")
                                .font(.system(size: 8, weight: .bold))
                                .foregroundColor(.gray)
                            Text("\(translationManager.targetLanguage.flag) \(translationManager.targetLanguage.langCode.uppercased())")
                                .font(.system(size: 10, weight: .bold))
                                .foregroundColor(.green)
                        }
                    }

                    // Primary Translated Subtitle
                    Text(primaryText)
                        .font(.system(size: CGFloat(fontSize), weight: .semibold, design: .rounded))
                        .foregroundColor(.white)
                        .lineLimit(2)
                        .minimumScaleFactor(0.85)
                        .multilineTextAlignment(.leading)
                        .animation(.spring(response: 0.25, dampingFraction: 0.85), value: primaryText)

                    // Secondary Original Text (Optional)
                    if showOriginalText {
                        Text(speechRecognizer.transcript)
                            .font(.system(size: CGFloat(max(10, fontSize - 5)), weight: .medium, design: .rounded))
                            .foregroundColor(.gray)
                            .lineLimit(1)
                            .truncationMode(.tail)
                    }
                }

                Spacer(minLength: 0)
            }
            .padding(.horizontal, 14)
            .padding(.vertical, 8)
        }
        .padding(6)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color.clear)
    }
}

````

## ios/LiveSub/Speech/SpeechRecognizer.swift
Blob: 22b27142f837b65f717253defdb179937f714b89

````swift
//
//  SpeechRecognizer.swift
//  LiveSub
//
import Foundation
import Speech
import AVFoundation

@MainActor
public final class SpeechRecognizer: ObservableObject {
    @Published public var transcript: String = ""
    @Published public var recentLines: [String] = []
    @Published public var isAuthorized: Bool = false
    @Published public var isRecognizing: Bool = false
    @Published public var isConnectedToBroadcast: Bool = false
    @Published public var audioPacketsReceived: Int = 0
    @Published public var currentLocale: Locale
    @Published public var statusMessage: String = "Ready"
    @Published public var isMicMode: Bool = false
    /// Live diagnostics (extension audio level/format, recognition errors) shown in the UI.
    @Published public var debugInfo: String = ""
    private var packetsSinceLastLog = 0

    private var speechRecognizer: SFSpeechRecognizer?
    private var recognitionRequest: SFSpeechAudioBufferRecognitionRequest?
    private var recognitionTask: SFSpeechRecognitionTask?
    private var restartTimer: Timer?
    private var preferOfflineRecognition = true
    private var audioEngine: AVAudioEngine?
    private var shouldKeepRecognizing = false

    public init() {
        let initialCode = TranslationManager.shared.sourceLanguage.code
        let locale = Locale(identifier: initialCode)
        self.currentLocale = locale
        self.speechRecognizer = SFSpeechRecognizer(locale: locale)
        requestPermissions()
    }

    public func updateLocale(_ locale: Locale) {
        currentLocale = locale
        speechRecognizer = SFSpeechRecognizer(locale: locale)
        print("[SpeechRecognizer] Updated speech recognizer to locale: \(locale.identifier)")
        if isRecognizing {
            restartStream()
        }
    }

    public func requestPermissions() {
        SFSpeechRecognizer.requestAuthorization { [weak self] status in
            DispatchQueue.main.async {
                self?.isAuthorized = (status == .authorized)
                if status == .authorized {
                    self?.statusMessage = "Speech engine ready"
                } else {
                    self?.statusMessage = "Speech auth needed"
                }
            }
        }

        AVAudioSession.sharedInstance().requestRecordPermission { _ in }
    }

    public func startStreaming() {
        guard !isRecognizing else { return }
        stopStreaming()

        shouldKeepRecognizing = true

        guard let recognizer = speechRecognizer, recognizer.isAvailable else {
            print("[SpeechRecognizer] Recognizer is NOT available for locale \(currentLocale)")
            statusMessage = "Recognizer unavailable for \(currentLocale.identifier)"
            return
        }

        print("[SpeechRecognizer] Starting stream with locale: \(recognizer.locale.identifier)")
        let request = SFSpeechAudioBufferRecognitionRequest()
        request.shouldReportPartialResults = true

        if preferOfflineRecognition && recognizer.supportsOnDeviceRecognition {
            request.requiresOnDeviceRecognition = true
            statusMessage = "Listening on-device (\(recognizer.locale.identifier))"
        } else {
            request.requiresOnDeviceRecognition = false
            statusMessage = "Listening (\(recognizer.locale.identifier))"
        }

        self.recognitionRequest = request
        self.isRecognizing = true

        self.recognitionTask = recognizer.recognitionTask(with: request) { [weak self] result, error in
            guard let self = self else { return }

            if let result = result {
                let text = result.bestTranscription.formattedString
                let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
                if !trimmed.isEmpty {
                    self.transcript = trimmed
                    self.updateRecentLines(trimmed)
                    // Feed actual recognized speech to TranslationManager
                    TranslationManager.shared.translate(sourceText: trimmed)
                }
            }

            if let error = error {
                print("[SpeechRecognizer] Recognition task error: \(error.localizedDescription)")
                self.debugInfo = "ASR: \(error.localizedDescription)"
                if self.preferOfflineRecognition {
                    self.preferOfflineRecognition = false
                }
            }

            // Only restart if we still intend to be streaming
            if (error != nil || (result?.isFinal ?? false)) && self.shouldKeepRecognizing {
                self.restartStream()
            }
        }
    }

    public func appendPCMData(_ data: Data, asbd: AudioStreamBasicDescription) {
        audioPacketsReceived += 1

        if !isRecognizing {
            startStreaming()
        }

        guard isRecognizing, let request = recognitionRequest else { return }

        if let buffer = AudioPCMUtils.monoPCMBuffer(from: data, asbd: asbd) {
            request.append(buffer)
        }
    }

    private func updateRecentLines(_ text: String) {
        let words = text.split(separator: " ")
        if words.count > 16 {
            let tail = words.suffix(14).joined(separator: " ")
            self.transcript = tail
        }
    }

    public func stopStreaming() {
        shouldKeepRecognizing = false
        isRecognizing = false
        restartTimer?.invalidate()
        restartTimer = nil
        recognitionRequest?.endAudio()
        recognitionRequest = nil
        recognitionTask?.cancel()
        recognitionTask = nil
    }

    private func restartStream() {
        guard shouldKeepRecognizing else { return }
        stopStreaming()
        shouldKeepRecognizing = true
        restartTimer?.invalidate()
        restartTimer = Timer.scheduledTimer(withTimeInterval: 0.3, repeats: false) { [weak self] _ in
            Task { @MainActor in
                self?.startStreaming()
            }
        }
    }

    public func toggleMicMode() {
        if isMicMode {
            stopMicMode()
        } else {
            startMicMode()
        }
    }

    public func startMicMode() {
        stopMicMode()

        do {
            let session = AVAudioSession.sharedInstance()
            try session.setCategory(.playAndRecord, mode: .spokenAudio, options: [.mixWithOthers, .defaultToSpeaker, .allowBluetooth])
            try session.setActive(true)
        } catch {
            print("[SpeechRecognizer] Failed to configure audio session for mic: \(error)")
        }

        let engine = AVAudioEngine()
        let inputNode = engine.inputNode
        let recordingFormat = inputNode.outputFormat(forBus: 0)

        guard recordingFormat.sampleRate > 0 else { return }

        startStreaming()

        inputNode.installTap(onBus: 0, bufferSize: 1024, format: recordingFormat) { [weak self] buffer, _ in
            guard let self = self else { return }
            Task { @MainActor in
                self.audioPacketsReceived += 1
                self.recognitionRequest?.append(buffer)
            }
        }

        do {
            try engine.start()
            self.audioEngine = engine
            self.isMicMode = true
            self.statusMessage = "Microphone active (\(currentLocale.identifier))"
        } catch {
            print("[SpeechRecognizer] Failed to start audio engine: \(error)")
            self.statusMessage = "Mic error: \(error.localizedDescription)"
        }
    }

    public func stopMicMode() {
        isMicMode = false

        if let engine = audioEngine {
            engine.inputNode.removeTap(onBus: 0)
            engine.stop()
            self.audioEngine = nil
        }

        BackgroundKeepAlive.shared.ensureRunning()

        stopStreaming()
        self.statusMessage = "Microphone stopped (Ready)"
    }

    public func clear() {
        transcript = ""
        recentLines.removeAll()
        audioPacketsReceived = 0
        TranslationManager.shared.translatedText = ""
    }
}

````

## ios/LiveSub/Translation/TranslationManager.swift
Blob: 7cab6156b723cc689bafc407bc464d5cc55c1eb1

````swift
//
//  TranslationManager.swift
//  LiveSub
//
import Foundation
import SwiftUI
import Combine

#if canImport(Translation)
import Translation
#endif

public struct AppLanguage: Identifiable, Hashable {
    public let id: String
    public let code: String          // speech locale, e.g. "en-US"
    public let langCode: String      // translation language, e.g. "en"
    public let name: String
    public let flag: String

    public init(code: String, langCode: String, name: String, flag: String) {
        self.id = code
        self.code = code
        self.langCode = langCode
        self.name = name
        self.flag = flag
    }

    /// Language code understood by the online fallback translator.
    var onlineCode: String { langCode == "zh-Hans" ? "zh-CN" : langCode }
}

@MainActor
public final class TranslationManager: ObservableObject {
    public static let shared = TranslationManager()

    public static let supportedLanguages: [AppLanguage] = [
        AppLanguage(code: "en-US", langCode: "en", name: "English", flag: "🇺🇸"),
        AppLanguage(code: "es-ES", langCode: "es", name: "Español", flag: "🇪🇸"),
        AppLanguage(code: "fr-FR", langCode: "fr", name: "Français", flag: "🇫🇷"),
        AppLanguage(code: "de-DE", langCode: "de", name: "Deutsch", flag: "🇩🇪"),
        AppLanguage(code: "ja-JP", langCode: "ja", name: "日本語", flag: "🇯🇵"),
        AppLanguage(code: "zh-CN", langCode: "zh-Hans", name: "中文", flag: "🇨🇳"),
        AppLanguage(code: "it-IT", langCode: "it", name: "Italiano", flag: "🇮🇹"),
        AppLanguage(code: "pt-BR", langCode: "pt", name: "Português", flag: "🇧🇷"),
        AppLanguage(code: "ko-KR", langCode: "ko", name: "한국어", flag: "🇰🇷"),
        AppLanguage(code: "ru-RU", langCode: "ru", name: "Русский", flag: "🇷🇺"),
        AppLanguage(code: "ar-SA", langCode: "ar", name: "العربية", flag: "🇸🇦"),
        AppLanguage(code: "nl-NL", langCode: "nl", name: "Nederlands", flag: "🇳🇱")
    ]

    // MARK: Persisted settings (published so SwiftUI updates immediately)

    @Published public var isTranslationEnabled: Bool {
        didSet {
            UserDefaults.standard.set(isTranslationEnabled, forKey: "isTranslationEnabled")
            resetPending()
        }
    }
    @Published public var showOriginalInPiP: Bool {
        didSet { UserDefaults.standard.set(showOriginalInPiP, forKey: "showOriginalInPiP") }
    }
    @Published public private(set) var sourceLanguage: AppLanguage
    @Published public private(set) var targetLanguage: AppLanguage

    // MARK: Output & Display Pacing (Dwell Buffer)

    @Published public var translatedText: String = ""
    @Published public var isTranslating: Bool = false
    /// Human readable engine state, e.g. "On-device" / "Online" / "Offline – showing original".
    @Published public var engineStatus: String = ""

    /// Subtitle linger / dwell buffer time in seconds (Default 3.0s, configurable in Settings)
    @Published public var dwellSeconds: Double {
        didSet { UserDefaults.standard.set(dwellSeconds, forKey: "subtitleDwellSeconds") }
    }

    public var sourceCode: String { sourceLanguage.code }
    public var targetCode: String { targetLanguage.code }

    public var isActiveTranslation: Bool {
        isTranslationEnabled && sourceLanguage.langCode != targetLanguage.langCode
    }

    // MARK: Internals

    private var generation = 0
    private var lastRequested = ""
    private var lastTranscript = ""

    private var appleContinuation: AsyncStream<String>.Continuation?
    private var appleReady = false
    private var appleFailures = 0

    private var onlineTask: Task<Void, Never>?
    private var pendingOnline: String?
    private var lastOnlineTime = Date.distantPast

    public init() {
        let defaults = UserDefaults.standard
        let src = defaults.string(forKey: "sourceLanguageCode") ?? "en-US"
        let tgt = defaults.string(forKey: "targetLanguageCode") ?? "fr-FR"
        self.sourceLanguage = Self.supportedLanguages.first { $0.code == src } ?? Self.supportedLanguages[0]
        self.targetLanguage = Self.supportedLanguages.first { $0.code == tgt } ?? Self.supportedLanguages[2]
        self.isTranslationEnabled = defaults.object(forKey: "isTranslationEnabled") as? Bool ?? true
        self.showOriginalInPiP = defaults.object(forKey: "showOriginalInPiP") as? Bool ?? false
        let savedDwell = defaults.double(forKey: "subtitleDwellSeconds")
        self.dwellSeconds = savedDwell > 0 ? savedDwell : 3.0
    }

    // MARK: Language selection

    public func setSource(_ lang: AppLanguage) {
        sourceLanguage = lang
        UserDefaults.standard.set(lang.code, forKey: "sourceLanguageCode")
        resetPending()
    }

    public func setTarget(_ lang: AppLanguage) {
        targetLanguage = lang
        UserDefaults.standard.set(lang.code, forKey: "targetLanguageCode")
        resetPending()
    }

    public func swapLanguages() {
        let s = sourceLanguage, t = targetLanguage
        setSource(t)
        setTarget(s)
    }

    public func resetFailures() {
        appleFailures = 0
    }

    /// Language changed: discard stale work and the old translation.
    private func resetPending() {
        generation += 1
        clearDwellTask?.cancel()
        clearDwellTask = nil
        lastRequested = ""
        pendingOnline = nil
        translatedText = ""
        appleFailures = 0
        appleReady = false
        appleContinuation?.finish()
        appleContinuation = nil
        onlineTask?.cancel()
        onlineTask = nil
    }

    private var clearDwellTask: Task<Void, Never>?

    /// Updates the single translated subtitle text and resets the dwell pause timer
    private func updateTranslationOutput(_ newText: String) {
        let clean = newText.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !clean.isEmpty else { return }

        clearDwellTask?.cancel()
        self.translatedText = clean

        // After speech stops, hold this subtitle for `dwellSeconds` before clearing it
        let linger = dwellSeconds
        let capturedGen = generation
        clearDwellTask = Task { @MainActor [weak self] in
            try? await Task.sleep(nanoseconds: UInt64(linger * 1_000_000_000))
            guard let self = self, self.generation == capturedGen else { return }
            withAnimation(.easeOut(duration: 0.4)) {
                self.translatedText = ""
            }
        }
    }

    // MARK: Translation entry point

    public func translate(sourceText: String) {
        let text = sourceText.trimmingCharacters(in: .whitespacesAndNewlines)
        lastTranscript = text

        guard !text.isEmpty else { return }
        guard isActiveTranslation else { translatedText = ""; return }
        guard text != lastRequested else { return }
        lastRequested = text
        isTranslating = true

        if appleReady && appleFailures < 2 {
            appleContinuation?.yield(text)          // newest-only buffer: never queues up
        } else {
            scheduleOnline(text)
        }
    }

    // MARK: Apple on-device engine (runs inside the system translationTask closure)

    #if canImport(Translation)
    @available(iOS 18.0, *)
    public func runSession(_ session: TranslationSession, source: String, target: String) async {
        guard source == sourceLanguage.langCode && target == targetLanguage.langCode else { return }

        var cont: AsyncStream<String>.Continuation!
        let stream = AsyncStream<String>(bufferingPolicy: .bufferingNewest(1)) { cont = $0 }
        appleContinuation?.finish()
        appleContinuation = cont
        appleReady = true
        appleFailures = 0
        defer {
            appleReady = false
            cont.finish()
        }

        if !lastTranscript.isEmpty && isActiveTranslation {
            lastRequested = lastTranscript
            cont.yield(lastTranscript)
        }

        for await text in stream {
            let gen = generation
            do {
                let response = try await session.translate(text)
                guard gen == generation else { continue }
                updateTranslationOutput(response.targetText)
                engineStatus = "On-device"
                isTranslating = false
                appleFailures = 0
            } catch {
                if Task.isCancelled { break }
                appleFailures += 1
                print("[Translation] On-device failed (\(appleFailures)): \(error)")
                lastRequested = ""
                scheduleOnline(text)
            }
        }
    }
    #endif

    // MARK: Online fallback (throttled, keeps last good translation on failure)

    private func scheduleOnline(_ text: String) {
        pendingOnline = text
        guard onlineTask == nil else { return }

        onlineTask = Task { @MainActor [weak self] in
            guard let self else { return }
            while self.pendingOnline != nil {
                let wait = 0.3 - Date().timeIntervalSince(self.lastOnlineTime)
                if wait > 0 { try? await Task.sleep(nanoseconds: UInt64(wait * 1_000_000_000)) }

                guard let text = self.pendingOnline else { break }
                self.pendingOnline = nil
                self.lastOnlineTime = Date()
                let gen = self.generation

                let result = await Self.fetchOnline(
                    text: text,
                    from: self.sourceLanguage.onlineCode,
                    to: self.targetLanguage.onlineCode
                )
                guard gen == self.generation else { continue }

                if let result {
                    self.updateTranslationOutput(result)
                    self.engineStatus = "Online"
                    self.isTranslating = false
                } else {
                    // Keep whatever translation we already have; allow a retry on the next update.
                    self.engineStatus = "Offline – retrying"
                    self.lastRequested = ""
                    self.isTranslating = false
                }
            }
            self.onlineTask = nil
        }
    }

    private nonisolated static func fetchOnline(text: String, from: String, to: String) async -> String? {
        if let googleResult = await fetchGoogle(text: text, from: from, to: to) {
            return googleResult
        }
        return await fetchMyMemory(text: text, from: from, to: to)
    }

    private nonisolated static func fetchGoogle(text: String, from: String, to: String) async -> String? {
        var comps = URLComponents(string: "https://translate.googleapis.com/translate_a/single")!
        comps.queryItems = [
            URLQueryItem(name: "client", value: "dict-chrome-ex"),
            URLQueryItem(name: "sl", value: from),
            URLQueryItem(name: "tl", value: to),
            URLQueryItem(name: "dt", value: "t"),
            URLQueryItem(name: "q", value: text)
        ]
        guard let url = comps.url else { return nil }
        var request = URLRequest(url: url)
        request.setValue("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)", forHTTPHeaderField: "User-Agent")
        request.timeoutInterval = 4

        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            guard (response as? HTTPURLResponse)?.statusCode == 200,
                  let json = try JSONSerialization.jsonObject(with: data) as? [Any],
                  let sentences = json.first as? [[Any]] else { return nil }
            let translated = sentences.compactMap { $0.first as? String }.joined()
            return translated.isEmpty ? nil : translated
        } catch {
            return nil
        }
    }

    private nonisolated static func fetchMyMemory(text: String, from: String, to: String) async -> String? {
        var comps = URLComponents(string: "https://api.mymemory.translated.net/get")!
        comps.queryItems = [
            URLQueryItem(name: "q", value: text),
            URLQueryItem(name: "langpair", value: "\(from)|\(to)")
        ]
        guard let url = comps.url else { return nil }
        var request = URLRequest(url: url)
        request.timeoutInterval = 4

        do {
            let (data, response) = try await URLSession.shared.data(for: request)
            guard (response as? HTTPURLResponse)?.statusCode == 200,
                  let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let respData = json["responseData"] as? [String: Any],
                  let translated = respData["translatedText"] as? String else { return nil }
            let clean = translated.trimmingCharacters(in: .whitespacesAndNewlines)
            return clean.isEmpty ? nil : clean
        } catch {
            return nil
        }
    }
}

````

## ios/LiveSub/Views/BroadcastPickerRepresentable.swift
Blob: 01d54ae4b6d9e5006797391186ae18fd41b11a19

````swift
//
//  BroadcastPickerRepresentable.swift
//  LiveSub
//
import SwiftUI
import ReplayKit

/// Hosts the system broadcast picker invisibly so any SwiftUI button can open it
/// by incrementing `trigger`.
public struct BroadcastPickerRepresentable: UIViewRepresentable {
    @Binding var trigger: Int

    public init(trigger: Binding<Int>) {
        self._trigger = trigger
    }

    public final class Coordinator {
        var lastTrigger = 0
    }

    public func makeCoordinator() -> Coordinator { Coordinator() }

    public func makeUIView(context: Context) -> RPSystemBroadcastPickerView {
        let picker = RPSystemBroadcastPickerView(frame: CGRect(x: 0, y: 0, width: 44, height: 44))
        picker.preferredExtension = "com.martinfournier.livesub.LiveSubBroadcast"
        picker.showsMicrophoneButton = false
        picker.alpha = 0.02
        return picker
    }

    public func updateUIView(_ uiView: RPSystemBroadcastPickerView, context: Context) {
        guard context.coordinator.lastTrigger != trigger else { return }
        context.coordinator.lastTrigger = trigger
        for subview in uiView.subviews {
            if let button = subview as? UIButton {
                button.sendActions(for: .allTouchEvents)
            }
        }
    }
}

````

## ios/LiveSub/Views/ContentView.swift
Blob: 1a7b848888d0023cc4c779980b5c9832ec0b036b

````swift
//
//  ContentView.swift
//  LiveSub
//
import SwiftUI

#if canImport(Translation)
import Translation
#endif

public struct ContentView: View {
    @EnvironmentObject var speechRecognizer: SpeechRecognizer
    @ObservedObject var pipManager = PiPManager.shared
    @ObservedObject var translationManager = TranslationManager.shared
    @AppStorage("fontSize") private var fontSize: Double = 22.0

    @State private var downloadTrigger = 0
    @State private var pickerTrigger = 0
    @State private var showSettings = false
    @State private var downloadMessage: String?
    @State private var showDownloadPrompt = false
    @State private var packInstalled: Bool?

    /// Checks whether the on-device pack for the selected pair is installed; optionally suggests downloading it.
    private func checkPack(prompt: Bool) {
        #if canImport(Translation)
        guard #available(iOS 18.0, *) else { return }
        let src = Locale.Language(identifier: translationManager.sourceLanguage.langCode)
        let tgt = Locale.Language(identifier: translationManager.targetLanguage.langCode)
        guard translationManager.isActiveTranslation else { packInstalled = nil; return }
        Task { @MainActor in
            let status = await LanguageAvailability().status(from: src, to: tgt)
            switch status {
            case .installed:
                packInstalled = true
            case .supported:
                packInstalled = false
                if prompt { showDownloadPrompt = true }
            @unknown default:
                packInstalled = nil
            }
        }
        #endif
    }

    private var isLive: Bool { speechRecognizer.isConnectedToBroadcast }

    public var body: some View {
        NavigationView {
            List {
                statusSection
                languageSection
                subtitleSection
                actionsSection
            }
            .listStyle(.insetGrouped)
            .background(hiddenHosts)
            .downloadHost(trigger: downloadTrigger, message: $downloadMessage)
            .alert(downloadMessage ?? "", isPresented: Binding(get: { downloadMessage != nil }, set: { if !$0 { downloadMessage = nil } })) {
                Button("OK", role: .cancel) {}
            }
            .navigationTitle("LiveSub")
            .navigationBarTitleDisplayMode(.large)
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button { showSettings = true } label: {
                        Image(systemName: "gearshape")
                    }
                    .accessibilityLabel("Settings")
                }
            }
            .sheet(isPresented: $showSettings) { settingsSheet }
            .onAppear { checkPack(prompt: false) }
            .onReceive(NotificationCenter.default.publisher(for: .packChanged)) { _ in
                checkPack(prompt: false)
                translationManager.resetFailures()
                translationManager.translate(sourceText: speechRecognizer.transcript)
            }
            .alert("Download language pack?", isPresented: $showDownloadPrompt) {
                Button("Download") { downloadTrigger += 1 }
                Button("Not now", role: .cancel) {}
            } message: {
                Text("\(translationManager.sourceLanguage.name) → \(translationManager.targetLanguage.name) isn't on this iPad yet. Download it for fast, private, offline translation.")
            }
            .onChange(of: speechRecognizer.transcript) { text in
                translationManager.translate(sourceText: text)
            }
            .onChange(of: translationManager.sourceLanguage) { lang in
                checkPack(prompt: true)
                speechRecognizer.updateLocale(Locale(identifier: lang.code))
                translationManager.translate(sourceText: speechRecognizer.transcript)
            }
            .onChange(of: translationManager.targetLanguage) { _ in
                checkPack(prompt: true)
                translationManager.translate(sourceText: speechRecognizer.transcript)
            }
            .onChange(of: translationManager.isTranslationEnabled) { _ in
                translationManager.translate(sourceText: speechRecognizer.transcript)
            }
        }
        .navigationViewStyle(.stack)
    }

    // MARK: Hidden hosts

    private var hiddenHosts: some View {
        ZStack {
            PiPSourceViewRepresentable(view: pipManager.sourceView)
                .frame(width: 1, height: 1)
                .opacity(0.01)

            BroadcastPickerRepresentable(trigger: $pickerTrigger)
                .frame(width: 44, height: 44)
                .allowsHitTesting(false)

            #if canImport(Translation)
            if #available(iOS 18.0, *) {
                LiveTranslationHost(
                    source: translationManager.sourceLanguage.langCode,
                    target: translationManager.targetLanguage.langCode
                )
                .id("\(translationManager.sourceLanguage.langCode)->\(translationManager.targetLanguage.langCode)")
            }
            #endif
        }
        .frame(width: 1, height: 1)
        .opacity(0.02)
    }

    // MARK: Status

    private var statusText: String {
        if speechRecognizer.isMicMode { return "Listening to microphone" }
        if isLive { return translationManager.isActiveTranslation ? "Translating live" : "Captioning live" }
        return "Ready"
    }

    private func binding(get: @escaping () -> AppLanguage, set: @escaping (AppLanguage) -> Void) -> Binding<AppLanguage> {
        Binding(get: get, set: set)
    }

    private var statusSection: some View {
        Section {
            HStack {
                Label {
                    Text(statusText)
                } icon: {
                    Image(systemName: "circle.fill")
                        .font(.caption2)
                        .foregroundStyle(isLive || speechRecognizer.isMicMode ? Color.green : Color.secondary)
                }
                Spacer()
                if translationManager.isActiveTranslation, !translationManager.engineStatus.isEmpty {
                    Text(translationManager.engineStatus).foregroundStyle(.secondary)
                }
            }
        }
    }

    // MARK: Language section

    private var languageSection: some View {
        Section {
            Picker("I'm hearing", selection: binding(get: { translationManager.sourceLanguage }, set: { translationManager.setSource($0) })) {
                ForEach(TranslationManager.supportedLanguages) { Text("\($0.flag) \($0.name)").tag($0) }
            }
            Picker("Subtitles in", selection: binding(get: { translationManager.targetLanguage }, set: { translationManager.setTarget($0) })) {
                ForEach(TranslationManager.supportedLanguages) { Text("\($0.flag) \($0.name)").tag($0) }
            }
            Button {
                translationManager.swapLanguages()
            } label: {
                Label("Swap languages", systemImage: "arrow.up.arrow.down")
            }
            Toggle("Translate", isOn: $translationManager.isTranslationEnabled)
        } header: {
            Text("Languages")
        } footer: {
            if packInstalled == false {
                Button("Offline pack not installed – tap to download") { downloadTrigger += 1 }
                    .font(.footnote)
            } else if packInstalled == true {
                Text("Offline pack installed.")
            }
        }
    }

    // MARK: Subtitle section

    private var subtitleSection: some View {
        let hasTranslation = translationManager.isActiveTranslation && !translationManager.translatedText.isEmpty
        let transcript = speechRecognizer.transcript
        let shown = hasTranslation ? translationManager.translatedText : transcript
        let placeholder = (isLive || speechRecognizer.isMicMode)
            ? "Listening for \(translationManager.sourceLanguage.name)…"
            : "Subtitles will appear here"

        return Section {
            VStack(alignment: .leading, spacing: 6) {
                Text(shown.isEmpty ? placeholder : shown)
                    .font(.system(size: CGFloat(fontSize), weight: .semibold, design: .default))
                    .foregroundStyle(shown.isEmpty ? .tertiary : .primary)
                    .frame(maxWidth: .infinity, minHeight: 65, alignment: .topLeading)

                if hasTranslation, translationManager.showOriginalInPiP, !transcript.isEmpty {
                    Text(transcript)
                        .font(.footnote)
                        .foregroundStyle(.tertiary)
                        .lineLimit(1)
                }
            }
            .padding(.vertical, 4)
            if !speechRecognizer.transcript.isEmpty {
                Button("Clear", role: .destructive) { speechRecognizer.clear() }
            }
        } header: {
            HStack {
                Text("Live Subtitles")
                if translationManager.isTranslating { ProgressView().controlSize(.mini) }
            }
        }
    }

    // MARK: Actions

    private var actionsSection: some View {
        Section {
            Button { pickerTrigger += 1 } label: {
                Label(isLive ? "Stop Broadcast" : "Start Live Subtitles",
                      systemImage: isLive ? "stop.circle.fill" : "play.circle.fill")
                    .font(.headline)
                    .frame(maxWidth: .infinity, minHeight: 28)
            }
            .buttonStyle(.borderedProminent)
            .tint(isLive ? .red : .accentColor)
            .listRowInsets(EdgeInsets())
            .listRowBackground(Color.clear)

            Button { pipManager.togglePiP() } label: {
                Label(pipManager.isPiPActive ? "Close Floating Window" : "Floating Window",
                      systemImage: pipManager.isPiPActive ? "pip.exit" : "pip.enter")
            }
            Button { speechRecognizer.toggleMicMode() } label: {
                Label(speechRecognizer.isMicMode ? "Stop Microphone" : "Test with Microphone",
                      systemImage: speechRecognizer.isMicMode ? "stop.fill" : "mic.fill")
            }
        } footer: {
            Text("Tap Start, choose “LiveSub Broadcast”, then open YouTube or any video.")
        }
    }


    // MARK: Settings sheet

    private var settingsSheet: some View {
        NavigationView {
            Form {
                Section("Subtitles Appearance") {
                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            Text("Text size")
                            Spacer()
                            Text("\(Int(fontSize)) pt").foregroundStyle(.secondary)
                        }
                        Slider(value: $fontSize, in: 14...34, step: 1)
                    }

                    VStack(alignment: .leading, spacing: 6) {
                        HStack {
                            Text("Reading dwell buffer")
                            Spacer()
                            Text(String(format: "%.1f s", translationManager.dwellSeconds)).foregroundStyle(.secondary)
                        }
                        Slider(value: $translationManager.dwellSeconds, in: 1.0...6.0, step: 0.5)
                        Text("Holds the previous subtitle on screen so fast-spoken sentences don't vanish before you finish reading.")
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                    }

                    Toggle("Show original in floating window", isOn: $translationManager.showOriginalInPiP)
                }

                Section(header: Text("Offline translation"),
                        footer: Text("Download \(translationManager.sourceLanguage.name) → \(translationManager.targetLanguage.name) so translation works without internet.")) {
                    Button {
                        showSettings = false
                        DispatchQueue.main.asyncAfter(deadline: .now() + 0.6) { downloadTrigger += 1 }
                    } label: {
                        Label("Download language pack", systemImage: "arrow.down.circle")
                    }
                    Button {
                        if let url = URL(string: UIApplication.openSettingsURLString) {
                            UIApplication.shared.open(url)
                        }
                    } label: {
                        Label("Open iOS Settings", systemImage: "gear")
                    }
                }

                Section("Diagnostics") {
                    row("Speech access", speechRecognizer.isAuthorized ? "Allowed" : "Needed")
                    row("Status", speechRecognizer.statusMessage)
                    row("Audio buffers", "\(speechRecognizer.audioPacketsReceived)")
                    if !speechRecognizer.debugInfo.isEmpty {
                        Text(speechRecognizer.debugInfo)
                            .font(.system(size: 11, design: .monospaced))
                            .foregroundColor(.secondary)
                    }
                }
            }
            .navigationTitle("Settings")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") { showSettings = false }
                }
            }
        }
        .navigationViewStyle(.stack)
    }

    private func row(_ title: String, _ value: String) -> some View {
        HStack {
            Text(title)
            Spacer()
            Text(value).foregroundColor(.secondary).multilineTextAlignment(.trailing)
        }
    }
}

private extension View {
    func cardStyle() -> some View {
        self.padding(16)
            .background(
                RoundedRectangle(cornerRadius: 20, style: .continuous)
                    .fill(Color.white.opacity(0.06))
                    .overlay(RoundedRectangle(cornerRadius: 20, style: .continuous)
                        .stroke(Color.white.opacity(0.1), lineWidth: 1))
            )
    }
}

#if canImport(Translation)
@available(iOS 18.0, *)
private struct LiveTranslationHost: View {
    let source: String
    let target: String

    var body: some View {
        Color.clear
            .frame(width: 1, height: 1)
            .translationTask(
                source: Locale.Language(identifier: source),
                target: Locale.Language(identifier: target)
            ) { session in
                await TranslationManager.shared.runSession(session, source: source, target: target)
            }
    }
}

@available(iOS 18.0, *)
private struct DownloadModifier: ViewModifier {
    let trigger: Int
    @Binding var message: String?
    @State private var configuration: TranslationSession.Configuration?

    func body(content: Content) -> some View {
        content
            .translationTask(configuration) { session in
                do {
                    try await session.prepareTranslation()
                    message = "Language pack is ready for offline use."
                    NotificationCenter.default.post(name: .packChanged, object: nil)
                } catch {
                    message = "Couldn't download the language pack: \(error.localizedDescription)"
                }
            }
            .onChange(of: trigger) { _ in
                let tm = TranslationManager.shared
                if configuration == nil {
                    configuration = TranslationSession.Configuration(
                        source: Locale.Language(identifier: tm.sourceLanguage.langCode),
                        target: Locale.Language(identifier: tm.targetLanguage.langCode))
                } else {
                    configuration?.source = Locale.Language(identifier: tm.sourceLanguage.langCode)
                    configuration?.target = Locale.Language(identifier: tm.targetLanguage.langCode)
                    configuration?.invalidate()
                }
            }
    }
}
#endif

private extension View {
    @ViewBuilder
    func downloadHost(trigger: Int, message: Binding<String?>) -> some View {
        #if canImport(Translation)
        if #available(iOS 18.0, *) {
            self.modifier(DownloadModifier(trigger: trigger, message: message))
        } else {
            self
        }
        #else
        self
        #endif
    }
}

extension Notification.Name { static let packChanged = Notification.Name("LiveSubPackChanged") }

````

## ios/LiveSubBroadcast/AudioSocketClient.swift
Blob: c09906a377bd4b8ffc2f0d7927da9bd409fb39ab

````swift
//
//  AudioSocketClient.swift
//  LiveSubBroadcast
//
import Foundation
import CoreMedia
import AVFoundation

public final class AudioSocketClient {
    private var socketFD: Int32 = -1
    private var lastDebugTime = Date.distantPast
    private var peak: Float = 0
    private var sentBuffers = 0
    private var lastFailure = ""

    public init() {}

    public func connect() -> Bool {
        disconnect()

        socketFD = socket(AF_INET, SOCK_STREAM, 0)
        guard socketFD >= 0 else { return false }

        var opt: Int32 = 1
        setsockopt(socketFD, SOL_SOCKET, SO_NOSIGPIPE, &opt, socklen_t(MemoryLayout<Int32>.size))

        var timeout = timeval(tv_sec: 1, tv_usec: 0)
        setsockopt(socketFD, SOL_SOCKET, SO_SNDTIMEO, &timeout, socklen_t(MemoryLayout<timeval>.size))

        var addr = sockaddr_in()
        addr.sin_len = UInt8(MemoryLayout<sockaddr_in>.size)
        addr.sin_family = sa_family_t(AF_INET)
        addr.sin_port = AudioSocketConstants.tcpPort.bigEndian
        addr.sin_addr.s_addr = inet_addr("127.0.0.1")

        let len = socklen_t(MemoryLayout<sockaddr_in>.size)
        let result = withUnsafePointer(to: &addr) {
            $0.withMemoryRebound(to: sockaddr.self, capacity: 1) {
                Darwin.connect(socketFD, $0, len)
            }
        }

        if result < 0 {
            disconnect()
            return false
        }
        sendDebug("extension connected")
        return true
    }

    /// Returns false if the connection is broken and the caller should reconnect.
    @discardableResult
    public func send(sampleBuffer: CMSampleBuffer) -> Bool {
        guard socketFD >= 0 else { return false }

        guard let formatDesc = CMSampleBufferGetFormatDescription(sampleBuffer),
              let asbdPtr = CMAudioFormatDescriptionGetStreamBasicDescription(formatDesc) else {
            lastFailure = "no format description"
            return maybeDebug()
        }
        var srcASBD = asbdPtr.pointee

        guard let mono = monoInt16(from: sampleBuffer, asbd: &srcASBD) else {
            return maybeDebug(srcASBD)
        }

        for s in mono { peak = max(peak, abs(Float(s)) / 32768.0) }
        sentBuffers += 1

        var outASBD = AudioStreamBasicDescription(
            mSampleRate: srcASBD.mSampleRate,
            mFormatID: kAudioFormatLinearPCM,
            mFormatFlags: kLinearPCMFormatFlagIsSignedInteger | kLinearPCMFormatFlagIsPacked,
            mBytesPerPacket: 2,
            mFramesPerPacket: 1,
            mBytesPerFrame: 2,
            mChannelsPerFrame: 1,
            mBitsPerChannel: 16,
            mReserved: 0
        )

        let ok = sendPacket(asbd: &outASBD, payload: mono.withUnsafeBytes { Data($0) })
        if !ok { return false }
        return maybeDebug(srcASBD)
    }

    // MARK: - Conversion

    private func monoInt16(from sampleBuffer: CMSampleBuffer, asbd: inout AudioStreamBasicDescription) -> [Int16]? {
        let frames = CMSampleBufferGetNumSamples(sampleBuffer)
        guard frames > 0 else { lastFailure = "0 frames"; return nil }
        let channels = max(1, Int(asbd.mChannelsPerFrame))
        let isBigEndian = (asbd.mFormatFlags & kAudioFormatFlagIsBigEndian) != 0

        // Preferred: let CoreMedia copy into an AVAudioPCMBuffer (handles interleaved/planar/float/int).
        // ReplayKit app audio is big-endian, which AVAudioPCMBuffer can't represent, so use the raw path there.
        if !isBigEndian,
           let format = AVAudioFormat(streamDescription: &asbd),
           let pcm = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(frames)) {
            pcm.frameLength = AVAudioFrameCount(frames)
            let status = CMSampleBufferCopyPCMDataIntoAudioBufferList(
                sampleBuffer, at: 0, frameCount: Int32(frames), into: pcm.mutableAudioBufferList
            )
            if status == noErr {
                let stride = pcm.stride
                var mono = [Int16](repeating: 0, count: frames)
                if let f = pcm.floatChannelData {
                    for i in 0..<frames {
                        var sum: Float = 0
                        for c in 0..<channels { sum += f[c][i * stride] }
                        mono[i] = Int16(max(-1, min(1, sum / Float(channels))) * 32767)
                    }
                    return mono
                } else if let s = pcm.int16ChannelData {
                    for i in 0..<frames {
                        var sum: Int32 = 0
                        for c in 0..<channels { sum += Int32(s[c][i * stride]) }
                        mono[i] = Int16(clamping: sum / Int32(channels))
                    }
                    return mono
                } else {
                    lastFailure = "unsupported sample type"
                }
            } else {
                lastFailure = "CopyPCMData status \(status)"
            }
        } else {
            lastFailure = "AVAudioFormat init failed"
        }

        // Fallback: raw interleaved bytes straight from the block buffer.
        guard let block = CMSampleBufferGetDataBuffer(sampleBuffer) else { return nil }
        var length = 0
        var ptr: UnsafeMutablePointer<Int8>?
        guard CMBlockBufferGetDataPointer(block, atOffset: 0, lengthAtOffsetOut: nil,
                                          totalLengthOut: &length, dataPointerOut: &ptr) == kCMBlockBufferNoErr,
              let base = ptr else { return nil }
        var mono = [Int16](repeating: 0, count: frames)
        if asbd.mBitsPerChannel == 16 {
            let p = UnsafeRawPointer(base).assumingMemoryBound(to: Int16.self)
            let n = min(frames, length / (2 * channels))
            for i in 0..<n {
                var sum: Int32 = 0
                for c in 0..<channels {
                    let raw = p[i * channels + c]
                    sum += Int32(isBigEndian ? Int16(bigEndian: raw) : raw)
                }
                mono[i] = Int16(clamping: sum / Int32(channels))
            }
            return mono
        } else if asbd.mBitsPerChannel == 32 {
            let p = UnsafeRawPointer(base).assumingMemoryBound(to: UInt32.self)
            let n = min(frames, length / (4 * channels))
            for i in 0..<n {
                var sum: Float = 0
                for c in 0..<channels {
                    let bits = isBigEndian ? UInt32(bigEndian: p[i * channels + c]) : p[i * channels + c]
                    sum += Float(bitPattern: bits)
                }
                mono[i] = Int16(max(-1, min(1, sum / Float(channels))) * 32767)
            }
            return mono
        }
        return nil
    }

    // MARK: - Diagnostics

    /// Every ~2s tells the app what the extension is seeing (format, loudness, failures).
    private func maybeDebug(_ asbd: AudioStreamBasicDescription? = nil) -> Bool {
        guard Date().timeIntervalSince(lastDebugTime) > 2 else { return true }
        lastDebugTime = Date()
        var text = "ext sent \(sentBuffers) bufs, peak \(String(format: "%.2f", peak))"
        if let a = asbd {
            text += ", \(Int(a.mSampleRate))Hz ch\(a.mChannelsPerFrame) \(a.mBitsPerChannel)bit flags \(a.mFormatFlags)"
        }
        if !lastFailure.isEmpty { text += ", note: \(lastFailure)" }
        peak = 0
        return sendDebug(text)
    }

    @discardableResult
    private func sendDebug(_ text: String) -> Bool {
        var marker = AudioStreamBasicDescription()
        marker.mSampleRate = -1
        return sendPacket(asbd: &marker, payload: Data(text.utf8))
    }

    // MARK: - Transport

    private func sendPacket(asbd: inout AudioStreamBasicDescription, payload: Data) -> Bool {
        let asbdSize = MemoryLayout<AudioStreamBasicDescription>.size
        var packet = Data()
        var lengthBE = UInt32(asbdSize + payload.count).bigEndian
        packet.append(Data(bytes: &lengthBE, count: 4))
        packet.append(Data(bytes: &asbd, count: asbdSize))
        packet.append(payload)
        return sendAll(packet)
    }

    private func sendAll(_ data: Data) -> Bool {
        guard socketFD >= 0 else { return false }
        var offset = 0
        let total = data.count
        return data.withUnsafeBytes { (raw: UnsafeRawBufferPointer) -> Bool in
            guard let base = raw.baseAddress else { return false }
            while offset < total {
                let n = Darwin.send(socketFD, base + offset, total - offset, 0)
                if n <= 0 {
                    disconnect()
                    return false
                }
                offset += n
            }
            return true
        }
    }

    public func disconnect() {
        if socketFD >= 0 {
            Darwin.close(socketFD)
            socketFD = -1
        }
    }

    deinit {
        disconnect()
    }
}

````

## ios/LiveSubBroadcast/SampleHandler.swift
Blob: ab65ce962d262ac8965e951e7224cf7861b6b420

````swift
//
//  SampleHandler.swift
//  LiveSubBroadcast
//
import ReplayKit
import os.log

public final class SampleHandler: RPBroadcastSampleHandler {
    private let client = AudioSocketClient()
    private let logger = Logger(subsystem: "com.livesub.broadcast", category: "SampleHandler")
    private var isConnected = false

    public override func broadcastStarted(withSetupInfo setupInfo: [String : NSObject]?) {
        logger.info("LiveSub ReplayKit broadcast started")
        isConnected = client.connect()
        if !isConnected {
            logger.warning("Could not connect to Main App socket immediately; will retry on first buffer.")
        }
    }

    public override func broadcastPaused() {
        logger.info("Broadcast paused")
    }

    public override func broadcastResumed() {
        logger.info("Broadcast resumed")
        if !isConnected {
            isConnected = client.connect()
        }
    }

    public override func broadcastFinished() {
        logger.info("LiveSub ReplayKit broadcast finished")
        client.disconnect()
        isConnected = false
    }

    public override func processSampleBuffer(_ sampleBuffer: CMSampleBuffer, with sampleBufferType: RPSampleBufferType) {
        switch sampleBufferType {
        case .audioApp:
            // This is internal media/game/system audio from other apps
            if !isConnected {
                isConnected = client.connect()
            }
            if isConnected {
                if !client.send(sampleBuffer: sampleBuffer) {
                    isConnected = false
                }
            }
        case .audioMic:
            // Optionally capture ambient microphone if the user toggled it
            break
        case .video:
            // Ignored to stay well under the 50MB Jetsam memory ceiling
            break
        @unknown default:
            break
        }
    }
}

````

## ios/Shared/AudioPCMUtils.swift
Blob: 69209fa84454e90b416dceac10eda8877065f093

````swift
//
//  AudioPCMUtils.swift
//  LiveSub
//
import Foundation
import AVFoundation

public final class AudioPCMUtils {
    /// Converts mono/stereo interleaved 16-bit or 32-bit float PCM bytes into a mono
    /// Float32 buffer, which is the format SFSpeechRecognizer handles most reliably.
    public static func monoPCMBuffer(from data: Data, asbd: AudioStreamBasicDescription) -> AVAudioPCMBuffer? {
        let sampleRate = asbd.mSampleRate > 0 ? asbd.mSampleRate : 44100.0
        let channels = Int(asbd.mChannelsPerFrame)
        let bits = asbd.mBitsPerChannel
        guard channels > 0, bits == 16 || bits == 32 else { return nil }

        let bytesPerSample = Int(bits / 8)
        let frameCount = data.count / (bytesPerSample * channels)
        guard frameCount > 0,
              let format = AVAudioFormat(commonFormat: .pcmFormatFloat32,
                                         sampleRate: sampleRate,
                                         channels: 1,
                                         interleaved: false),
              let buffer = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(frameCount)),
              let out = buffer.floatChannelData?[0] else { return nil }
        buffer.frameLength = AVAudioFrameCount(frameCount)

        data.withUnsafeBytes { (raw: UnsafeRawBufferPointer) in
            guard let base = raw.baseAddress else { return }
            if bits == 16 {
                let p = base.assumingMemoryBound(to: Int16.self)
                for i in 0..<frameCount {
                    var sum: Float = 0
                    for c in 0..<channels { sum += Float(p[i * channels + c]) / 32768.0 }
                    out[i] = sum / Float(channels)
                }
            } else {
                let p = base.assumingMemoryBound(to: Float32.self)
                for i in 0..<frameCount {
                    var sum: Float = 0
                    for c in 0..<channels { sum += p[i * channels + c] }
                    out[i] = sum / Float(channels)
                }
            }
        }
        return buffer
    }
}

````

## ios/Shared/AudioSocketConstants.swift
Blob: 8bba0a78099322121e93cc7bd4596c1f079a0cd3

````swift
//
//  AudioSocketConstants.swift
//  LiveSub
//
import Foundation

public struct AudioSocketConstants {
    /// TCP localhost port for inter-process communication between LiveSub and LiveSubBroadcast
    public static let tcpPort: UInt16 = 19834
    
    // Default fallback sample rate
    public static let defaultSampleRate: Double = 44100.0
}

````
