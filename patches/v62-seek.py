from pathlib import Path
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old="""        if gap > 2, isRecognizing, let task = recognitionTask,
           task.state == .completed || task.state == .canceling || task.state == .finishing {
            stopStreaming()
            lastAudioAt = now
        }"""
assert old in s
s=s.replace(old,"""        if gap > 1.0, isRecognizing, !isMicMode {
            stopStreaming()
            clear()
            lastAudioAt = now
        }""",1)
p.write_text(s)
