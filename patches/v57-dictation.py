from pathlib import Path
p=Path("LiveSub/Views/TextTranslateView.swift")
s=p.read_text()
s=s.replace("import Translation","import Translation\nimport Speech",1)
s=s.replace("    @State private var source", "    @EnvironmentObject private var speechRecognizer: SpeechRecognizer\n    @State private var ownsMic = false\n    @State private var source",1)
s=s.replace('            Section("Text") {','''            Section("Text") {
                Button(ownsMic ? "Stop dictation" : "Speak to translate") {
                    if ownsMic {
                        input = speechRecognizer.transcript
                        speechRecognizer.stopMicMode()
                        ownsMic = false
                    } else {
                        guard speechRecognizer.isAuthorized,
                              AVAudioSession.sharedInstance().recordPermission == .granted else {
                            speechRecognizer.requestPermissions()
                            error = "Allow microphone and speech recognition, then try again."
                            return
                        }
                        guard !speechRecognizer.isMicMode, !speechRecognizer.isConnectedToBroadcast else {
                            error = "Stop live subtitles before dictating."
                            return
                        }
                        speaker.stopSpeaking(at: .immediate)
                        speechRecognizer.updateLocale(Locale(identifier: source))
                        speechRecognizer.clear()
                        speechRecognizer.startMicMode()
                        ownsMic = speechRecognizer.isMicMode
                        if !ownsMic { error = speechRecognizer.statusMessage }
                    }
                }.disabled(busy || scanning)
                if ownsMic { Text("Microphone active").foregroundStyle(.red) }''',1)
s=s.replace('.disabled(busy || scanning || !loaded', '.disabled(busy || scanning || ownsMic || !loaded',1)
s=s.replace('            }.disabled(busy)', '            }.disabled(busy || ownsMic)',1)
s=s.replace('        .onDisappear { speaker.stopSpeaking(at: .immediate) }','''        .onChange(of: speechRecognizer.transcript) { _, value in
            if ownsMic { input = value }
        }
        .onDisappear {
            speaker.stopSpeaking(at: .immediate)
            if ownsMic { speechRecognizer.stopMicMode(); ownsMic = false }
        }''',1)
p.write_text(s)
