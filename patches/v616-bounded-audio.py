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
