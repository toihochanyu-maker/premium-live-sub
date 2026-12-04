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
