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
