from pathlib import Path
p=Path("LiveSub/Views/TextTranslateView.swift")
s=p.read_text()
s=s.replace("import Translation","import Translation\nimport PhotosUI\nimport Vision",1)
s=s.replace('    @State private var source', '    @State private var photo: PhotosPickerItem?\n    @State private var scanning = false\n    @State private var source',1)
s=s.replace('                TextEditor(text: $input)', '''                PhotosPicker(selection: $photo, matching: .images) {
                    Label("Import photo text", systemImage: "photo")
                }.disabled(busy || scanning)
                if scanning { ProgressView("Reading image") }
                TextEditor(text: $input)''',1)
s=s.replace('.disabled(busy || !loaded', '.disabled(busy || scanning || !loaded',1)
s=s.replace('        .navigationTitle("Text translation")','''        .task(id: photo) {
            guard let selected = photo else { return }
            scanning = true
            defer { scanning = false }
            error = ""
            do {
                guard let data = try await selected.loadTransferable(type: Data.self) else {
                    error = "Cannot read image"
                    return
                }
                var request = RecognizeTextRequest()
                request.recognitionLevel = .accurate
                let observations = try await request.perform(on: data)
                guard !Task.isCancelled else { return }
                let recognized = observations.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\\n")
                if recognized.isEmpty { error = "No text found" }
                else { input = recognized; output = "" }
            } catch {
                if !Task.isCancelled { self.error = error.localizedDescription }
            }
        }
        .navigationTitle("Text translation")''',1)
p.write_text(s)
