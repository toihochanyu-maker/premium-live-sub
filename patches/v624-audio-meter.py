from pathlib import Path
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
anchor="    private var shouldKeepRecognizing = false"
assert anchor in s
s=s.replace(anchor,anchor+'''
    // Preview only: enable enforcement after physical-device acceptance.
    private let enforceUsageQuota = false
    private var pendingUsageSeconds = 0.0
    private func admitAudio(_ buffer: AVAudioPCMBuffer) -> Bool {
        guard enforceUsageQuota else { return true }
        let seconds = Double(buffer.frameLength) / buffer.format.sampleRate
        guard seconds.isFinite, seconds > 0 else { return false }
        pendingUsageSeconds += seconds
        guard pendingUsageSeconds >= 1 else { return true }
        do {
            let allowed = try UsageMeter.shared.charge(seconds: pendingUsageSeconds, period: UsageMeter.currentPeriod(), verifiedIDs: PremiumStore.shared.activeProductIDs)
            pendingUsageSeconds = 0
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
p.write_text(s)
