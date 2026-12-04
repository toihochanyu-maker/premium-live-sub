from pathlib import Path
p=Path("LiveSub/Translation/TranslationManager.swift")
s=p.read_text()
def edit(a,b):
    global s
    assert a in s,a
    s=s.replace(a,b,1)
edit("    private var appleContinuation: AsyncStream<String>.Continuation?", "    private var appleContinuation: AsyncStream<(Int, String)>.Continuation?")
edit("appleContinuation?.yield(text)", "appleContinuation?.yield((generation, text))")
edit("var cont: AsyncStream<String>.Continuation!", "var cont: AsyncStream<(Int, String)>.Continuation!")
edit("AsyncStream<String>(bufferingPolicy:", "AsyncStream<(Int, String)>(bufferingPolicy:")
edit("cont.yield(lastTranscript)", "cont.yield((generation, lastTranscript))")
edit("for await text in stream {\n            let gen = generation", "for await (gen, text) in stream {\n            guard gen == generation else { continue }")
edit("    private var clearDwellTask: Task<Void, Never>?", """    public func invalidateForAudioDiscontinuity() {
        generation += 1
        clearDwellTask?.cancel()
        clearDwellTask = nil
        lastRequested = ""
        lastTranscript = ""
        pendingOnline = nil
        onlineTask?.cancel()
        onlineTask = nil
        translatedText = ""
        isTranslating = false
    }

    private var clearDwellTask: Task<Void, Never>?""")
p.write_text(s)
p=Path("LiveSub/Speech/SpeechRecognizer.swift")
s=p.read_text()
old="            stopStreaming()\n            clear()\n            lastAudioAt = now"
assert old in s
p.write_text(s.replace(old,"            stopStreaming()\n            TranslationManager.shared.invalidateForAudioDiscontinuity()\n            clear()\n            lastAudioAt = now",1))
