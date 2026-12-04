from pathlib import Path
p=Path("project.yml")
s=p.read_text()
assert "\ntargets:" in s and "      - target: LiveSubBroadcast" in s
s=s.replace("\ntargets:", "\npackages:\n  WhisperSDK:\n    url: https://github.com/argmaxinc/argmax-oss-swift.git\n    exactVersion: 1.1.1\n\ntargets:",1)
s=s.replace("      - target: LiveSubBroadcast","      - target: LiveSubBroadcast\n      - package: WhisperSDK\n        product: WhisperKit",1)
p.write_text(s)
p=Path("LiveSub/Views/TextTranslateView.swift")
s=p.read_text()
s=s.replace("import Translation","import Translation\nimport WhisperKit\nimport UniformTypeIdentifiers",1)
s=s.replace("    @State private var source","    @State private var importAudio = false\n    @State private var transcribing = false\n    @State private var source",1)
s=s.replace('            Section("Text") {','''            Section("Text") {
                Button("AI audio file transcription (model download required)") {
                    importAudio = true
                }.disabled(busy || scanning || ownsMic || transcribing)
                if transcribing { ProgressView("Preparing AI model / transcribing") }''',1)
s=s.replace('.disabled(busy || scanning || ownsMic || !loaded','.disabled(busy || scanning || ownsMic || transcribing || !loaded',1)
s=s.replace('        .navigationTitle("Text translation")','''        .fileImporter(isPresented: $importAudio, allowedContentTypes: [.audio]) { result in
            Task { @MainActor in
                transcribing = true
                defer { transcribing = false }
                do {
                    let url = try result.get()
                    let access = url.startAccessingSecurityScopedResource()
                    defer { if access { url.stopAccessingSecurityScopedResource() } }
                    let config = WhisperKitConfig(model: "base")
                    let engine = try await WhisperKit(config)
                    let results = try await engine.transcribe(audioPath: url.path)
                    input = results.map { $0.text }.joined(separator: " ")
                    output = ""
                    error = ""
                } catch {
                    self.error = error.localizedDescription
                }
            }
        }
        .navigationTitle("Text translation")''',1)
p.write_text(s)
