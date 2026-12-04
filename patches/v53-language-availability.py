from pathlib import Path
p=Path("LiveSub/Views/TextTranslateView.swift")
s=p.read_text()
old='    private let languages = ["en","zh","ja","ko","fr","de","es","it","pt","vi"]'
assert old in s
s=s.replace(old,'''    @State private var languages: [String] = ["en", "zh"]
    @State private var pairSupported = false
    @State private var loaded = false''')
s=s.replace('.disabled(busy || source == target ||', '.disabled(busy || !loaded || !pairSupported || source == target ||')
s=s.replace('            Section("Text") {','''            Section("Text") {
                if loaded && !pairSupported {
                    Text("This language pair is not supported on this device.").foregroundStyle(.secondary)
                }''')
s=s.replace('        .navigationTitle("Text translation")','''        .task {
            let available = await LanguageAvailability().supportedLanguages
            let codes = Array(Set(available.map { $0.minimalIdentifier })).sorted()
            guard codes.count >= 2 else { return }
            languages = codes
            if !codes.contains(source) { source = codes[0] }
            if !codes.contains(target) || source == target {
                target = codes.first(where: { $0 != source }) ?? codes[1]
            }
            loaded = true
        }
        .task(id: source + "|" + target) {
            pairSupported = false
            let src = source
            let dst = target
            let status = await LanguageAvailability().status(from: Locale.Language(identifier: src), to: Locale.Language(identifier: dst))
            guard !Task.isCancelled, src == source, dst == target else { return }
            switch status {
            case .installed, .supported: pairSupported = true
            case .unsupported: pairSupported = false
            @unknown default: pairSupported = false
            }
        }
        .navigationTitle("Text translation")''')
p.write_text(s)
