from pathlib import Path
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
def replace(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
replace("    private var restartTimer: Timer?", "    private var restartTimer: Timer?\n    private var streamGeneration = 0\n    private var lastAudioAt: TimeInterval?\n    private var lastStartAt: TimeInterval = -10")
replace("        self.recognitionRequest = request", "        lastStartAt = ProcessInfo.processInfo.systemUptime\n        let generation = streamGeneration\n        self.recognitionRequest = request")
replace("            guard let self = self else { return }", "            guard let self = self, self.streamGeneration == generation, self.shouldKeepRecognizing else { return }")
replace("        audioPacketsReceived += 1\n\n        if !isRecognizing {", """        audioPacketsReceived += 1
        let now = ProcessInfo.processInfo.systemUptime
        let gap = lastAudioAt.map { now - $0 } ?? 0
        lastAudioAt = now
        if gap > 2, isRecognizing, let task = recognitionTask,
           task.state == .completed || task.state == .canceling || task.state == .finishing {
            stopStreaming()
            lastAudioAt = now
        }

        if !isRecognizing {""")
replace("        shouldKeepRecognizing = false\n        isRecognizing = false", "        streamGeneration += 1\n        lastAudioAt = nil\n        shouldKeepRecognizing = false\n        isRecognizing = false")
replace("        restartTimer = Timer.scheduledTimer(withTimeInterval: 0.3", "        restartTimer = Timer.scheduledTimer(withTimeInterval: 0.15")
p.write_text(s)
