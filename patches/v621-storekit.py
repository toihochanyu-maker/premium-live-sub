from pathlib import Path
import json

views = Path("LiveSub/Views")
views.mkdir(parents=True, exist_ok=True)

store = r'''import Foundation
import Combine
import StoreKit

@MainActor
final class PremiumStore: ObservableObject {
    static let productIDs = [
        "com.premiumlivesub.basic.monthly",
        "com.premiumlivesub.basic.yearly",
        "com.premiumlivesub.pro.monthly",
        "com.premiumlivesub.pro.yearly",
        "com.premiumlivesub.max.monthly",
        "com.premiumlivesub.max.yearly"
    ]

    static let shared = PremiumStore()

    @Published private(set) var products: [Product] = []
    @Published private(set) var activeProductIDs: Set<String> = []
    @Published var message = "Đang tải gói…"
    @Published var isBusy = false
    private var updatesTask: Task<Void, Never>?

    init() {
        updatesTask = Task { [weak self] in
            for await result in Transaction.updates {
                guard let self else { return }
                await self.handle(result)
            }
        }
        Task {
            await updateEntitlements()
            for await result in Transaction.unfinished {
                await handle(result)
            }
            await refresh()
        }
    }

    deinit { updatesTask?.cancel() }

    func refresh() async {
        do {
            products = try await Product.products(for: Self.productIDs)
                .sorted { $0.id < $1.id }
            message = products.isEmpty
                ? "Chưa có giá từ App Store."
                : "Giá do App Store cung cấp."
        } catch {
            message = "Unable to load plans: \(error.localizedDescription)"
        }
        await updateEntitlements()
    }

    func purchase(_ product: Product) async {
        guard !isBusy else { return }
        isBusy = true
        defer { isBusy = false }
        do {
            switch try await product.purchase() {
            case .success(let result):
                await handle(result)
            case .pending:
                message = "Purchase is pending App Store approval."
            case .userCancelled:
                message = "Purchase cancelled."
            @unknown default:
                message = "Purchase could not be completed."
            }
        } catch {
            message = "Purchase failed: \(error.localizedDescription)"
        }
    }

    func restore() async {
        guard !isBusy else { return }
        isBusy = true
        defer { isBusy = false }
        do {
            try await AppStore.sync()
            await updateEntitlements()
            message = activeProductIDs.isEmpty ? "Không tìm thấy gói còn hiệu lực." : "Đã khôi phục gói Premium."
        } catch {
            message = "Restore failed: \(error.localizedDescription)"
        }
    }

    private func handle(_ result: VerificationResult<Transaction>) async {
        guard case .verified(let transaction) = result else {
            message = "The App Store could not verify this transaction."
            return
        }
        guard Self.productIDs.contains(transaction.productID) else { return }
        await updateEntitlements()
        // Acknowledge only verified, recognized transactions after refreshing access.
        await transaction.finish()
        message = activeProductIDs.contains(transaction.productID)
            ? "Đã xác minh gói Premium."
            : "Giao dịch đã cập nhật; gói không còn hiệu lực."
    }

    func updateEntitlements() async {
        var active = Set<String>()
        for await result in Transaction.currentEntitlements {
            guard case .verified(let transaction) = result,
                  Self.productIDs.contains(transaction.productID),
                  transaction.revocationDate == nil,
                  !transaction.isUpgraded
            // currentEntitlements includes subscribed and billing grace-period access.
            else { continue }
            active.insert(transaction.productID)
        }
        activeProductIDs = active
    }

    var hasPremium: Bool { !activeProductIDs.isEmpty }
    var remainingLabel: String {
        do {
            let seconds = try UsageMeter.shared.remaining(period: UsageMeter.currentPeriod(), verifiedIDs: activeProductIDs)
            return "Còn \(Int(seconds / 60)) phút"
        } catch {
            return "Không đọc được hạn mức"
        }
    }
    var allowanceLabel: String {
        if let minutes = activeProductIDs.compactMap({ SubscriptionAllowance.minutes(for: $0) }).max() {
            return "\(minutes) phút/tháng"
        }
        return "Gói miễn phí"
    }
}
'''
(views / "PremiumStore.swift").write_text(store)

view = r'''import SwiftUI
import StoreKit

struct PremiumPlansView: View {
    @ObservedObject private var store = PremiumStore.shared
    @Environment(\.scenePhase) private var scenePhase

    var body: some View {
        Form {
            Section {
                Text(store.allowanceLabel).font(.headline)
                Text(store.remainingLabel).font(.subheadline)
                Label(store.hasPremium ? "Premium đang hoạt động" : "Chọn gói",
                      systemImage: store.hasPremium ? "checkmark.seal.fill" : "crown.fill")
                    .font(.headline)
                Text("Gói tự động gia hạn theo tháng hoặc năm. Bạn có thể quản lý hoặc hủy trong tài khoản Apple. Giá và điều khoản thanh toán được Apple hiển thị trước khi xác nhận.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }

            ForEach(["Basic", "Pro", "Max"], id: \.self) { name in
                let planKey = name.lowercased()
                let products = store.products.filter { $0.id.contains("." + planKey + ".") }
                if products.isEmpty {
                    Section(name) {
                        Text(name == "Basic" ? "400 phút/tháng" : name == "Pro" ? "1.200 phút/tháng" : "3.000 phút/tháng")
                        Text(name == "Basic" ? "99.000 đ / tháng · 999.000 đ / năm" : name == "Pro" ? "249.000 đ / tháng · 2.490.000 đ / năm" : "499.000 đ / tháng · 4.990.000 đ / năm")
                        Text("Giá xem trước tại Việt Nam — chưa mở thanh toán").font(.caption).foregroundStyle(.secondary)
                    }
                } else {
                    Section(name) {
                    ForEach(products, id: \.id) { product in
                        HStack(spacing: 12) {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(product.displayName).font(.headline)
                                Text(name == "Basic" ? "400 phút/tháng" : name == "Pro" ? "1.200 phút/tháng" : "3.000 phút/tháng").font(.caption)
                                Text(product.description)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                Text(product.displayPrice + (product.id.hasSuffix(".yearly") ? " / năm" : " / tháng"))
                                    .font(.subheadline.weight(.semibold))
                            }
                            Spacer()
                            Button("Đăng ký") {
                                Task { await store.purchase(product) }
                            }
                            .buttonStyle(.borderedProminent)
                            .disabled(true)
                        }
                    }
                    }
                }
            }

            Section {
                Button("Khôi phục giao dịch") { Task { await store.restore() } }
                    .disabled(store.isBusy)
                Button("Làm mới gói") { Task { await store.refresh() } }
                    .disabled(store.isBusy)
                Link("Quản lý hoặc hủy thuê bao",
                     destination: URL(string: "https://apps.apple.com/account/subscriptions")!)
                Link("Điều khoản sử dụng của Apple", destination: URL(string: "https://www.apple.com/legal/internet-services/itunes/dev/stdeula/")!)
                Text("Đang xem trước gói; chưa mở thanh toán.")
                    .font(.footnote)
                Text(store.message)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Gói Premium")
        .task { await store.refresh() }
        .onChange(of: scenePhase) { phase in
            if phase == .active { Task { await store.updateEntitlements() } }
        }
    }
}
'''
import os
if os.environ.get("PREMIUM_QUOTA_QA") == "1":
    assert view.count(".disabled(true)") == 1
    view = view.replace(".disabled(true)", ".disabled(store.isBusy)", 1)
    view = view.replace("Đang xem trước gói; chưa mở thanh toán.", "Bản QA — chỉ kiểm thử với môi trường thanh toán giả lập.")
(views / "PremiumPlansView.swift").write_text(view)

p = Path("LiveSub/Views/ContentView.swift")
s = p.read_text()
marker = "                actionsSection"
assert marker in s
s = s.replace(marker, marker + '\n                NavigationLink("Gói Premium") { PremiumPlansView() }.task { await PremiumStore.shared.refresh() }', 1)
p.write_text(s)

# Independent text/photo tools; no live recognizer changes.
(views / "PremiumTextTools.swift").write_text("import SwiftUI\nimport Translation\nimport NaturalLanguage\nimport PhotosUI\nimport Vision\nimport UIKit\nimport AVFoundation\n\n@available(iOS 18.0, *)\nstruct PremiumTextTools: View {\n    var imageMode = false\n    @State private var previewImage: UIImage?\n    @State private var regions: [NormalizedRect] = []\n    @State private var regionTexts: [String] = []\n    @State private var translatedRegions: [String] = []\n    @State private var showTranslated = true\n    @State private var showRegions = true\n    @State private var input = \"\"\n    @State private var output = \"\"\n    @State private var status = \"\"\n    @State private var source = \"zh-Hans\"\n    @State private var target = \"vi\"\n    @State private var config: TranslationSession.Configuration?\n    @State private var photo: PhotosPickerItem?\n    @State private var camera = false\n    @State private var busy = false\n    @State private var speaker = AVSpeechSynthesizer()\n    @State private var deviceLanguages: [String] = []\n    private var languages: [String] { imageMode ? [\"zh-Hans\", \"vi\", \"en\", \"ja\", \"ko\", \"fr\", \"de\", \"es\"] : deviceLanguages }\n    var body: some View {\n        Form {\n            Section(\"Ngôn ngữ\") {\n                Picker(\"Nguồn\", selection: $source) { ForEach(languages, id: \\.self) { Text(Locale.current.localizedString(forIdentifier: $0) ?? $0).tag($0) } }\n                Picker(\"Đích\", selection: $target) { ForEach(languages, id: \\.self) { Text(Locale.current.localizedString(forIdentifier: $0) ?? $0).tag($0) } }\n                if !imageMode { Button(\"Nhận diện ngôn ngữ nguồn\") { detectSource() }.disabled(input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty) }\n                Button(\"Đảo ngôn ngữ\") { let old = source; source = target; target = old; output = \"\"; translatedRegions = [] }\n            }.disabled(busy)\n            if let image = previewImage {\n                Section(\"Ảnh gốc\") {\n                    Image(uiImage: image)\n                        .resizable()\n                        .aspectRatio(contentMode: .fit)\n                        .overlay {\n                            if showRegions {\n                                GeometryReader { proxy in\n                                    ForEach(regions.indices, id: \\.self) { index in\n                                        let rect = regions[index].toImageCoordinates(proxy.size, origin: .upperLeft)\n                                        Group {\n                                            if showTranslated && translatedRegions.indices.contains(index) {\n                                                Text(translatedRegions[index])\n                                                    .font(.system(size: max(8, min(18, rect.height * 0.8))))\n                                                    .minimumScaleFactor(0.4)\n                                                    .foregroundStyle(Color.primary)\n                                                    .frame(width: max(1, rect.width), height: max(1, rect.height))\n                                                    .background(Color(uiColor: .systemBackground))\n                                            } else {\n                                                Rectangle().stroke(Color.teal, lineWidth: 2)\n                                                    .frame(width: rect.width, height: rect.height)\n                                            }\n                                        }.position(x: rect.midX, y: rect.midY)\n                                    }\n                                }.allowsHitTesting(false)\n                            }\n                        }\n                    Toggle(\"Hiện vùng chữ nhận diện\", isOn: $showRegions)\n                    if !translatedRegions.isEmpty { Toggle(\"Hiện bản dịch trên ảnh\", isOn: $showTranslated) }\n                }\n            }\n            Section(imageMode ? \"Ảnh cần dịch\" : \"Văn bản nguồn\") {\n                TextEditor(text: $input)\n                    .scrollContentBackground(.hidden)\n                    .frame(minHeight: 140)\n                    .padding(8)\n                    .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 16))\n                    .overlay(RoundedRectangle(cornerRadius: 16).stroke(Color.secondary.opacity(0.2)))\n                    .disabled(busy)\n                Button(\"Xóa văn bản\", systemImage: \"xmark.circle\") { input = \"\"; output = \"\"; status = \"\"; translatedRegions = []; regionTexts = []; regions = []; previewImage = nil }.disabled(busy || input.isEmpty)\n                PhotosPicker(selection: $photo, matching: .images) { Label(\"Chọn ảnh\", systemImage: \"photo\") }.disabled(busy)\n                Button { Task { if await AVCaptureDevice.requestAccess(for: .video) { camera = true } else { status = \"Hãy cấp quyền camera trong Cài đặt.\" } } } label: { Label(\"Chụp ảnh\", systemImage: \"camera\") }\n                    .disabled(busy || !UIImagePickerController.isSourceTypeAvailable(.camera))\n                Button(\"Dịch ngay\") {\n                    output = \"\"; status = \"Đang dịch…\"; busy = true\n                    let next = TranslationSession.Configuration(source: Locale.Language(identifier: source), target: Locale.Language(identifier: target))\n                    if config == next { config?.invalidate() } else { config = next }\n                }.buttonStyle(.borderedProminent)\n                    .tint(Color(red: 0.03, green: 0.50, blue: 0.45))\n                    .disabled(busy || input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || source == target || languages.isEmpty)\n            }\n            Section(\"Bản dịch\") {\n                Text(output.isEmpty ? \"Bản dịch sẽ xuất hiện ở đây\" : output)\n                    .foregroundStyle(output.isEmpty ? Color.secondary : Color.primary)\n                    .textSelection(.enabled)\n                    .frame(maxWidth: .infinity, minHeight: 100, alignment: .topLeading)\n                    .padding(12)\n                    .background(Color(uiColor: .secondarySystemGroupedBackground), in: RoundedRectangle(cornerRadius: 16))\n                Button(\"Sao chép\") { UIPasteboard.general.string = output }.disabled(output.isEmpty)\n                Button(\"Phát âm\") {\n                    let utterance = AVSpeechUtterance(string: output)\n                    utterance.voice = AVSpeechSynthesisVoice(language: target)\n                    speaker.stopSpeaking(at: .immediate)\n                    speaker.speak(utterance)\n                }.disabled(output.isEmpty)\n                Text(status).font(.footnote)\n            }\n        }\n        .navigationTitle(imageMode ? \"Dịch ảnh\" : \"Dịch văn bản\")\n        .task {\n            guard !imageMode else { return }\n            let available = await LanguageAvailability().supportedLanguages\n            let ids = Array(Set(available.map { $0.minimalIdentifier })).sorted()\n            guard !ids.isEmpty else { status = \"Không có ngôn ngữ dịch khả dụng.\"; return }\n            deviceLanguages = ids\n            if !ids.contains(source) { source = ids.first(where: { $0.hasPrefix(\"zh\") }) ?? ids[0] }\n            if !ids.contains(target) || target == source { target = ids.first(where: { $0 == \"vi\" && $0 != source }) ?? ids.first(where: { $0 != source }) ?? source }\n        }\n        .translationTask(config) { session in\n            do {\n                let availability = await LanguageAvailability().status(from: Locale.Language(identifier: source), to: Locale.Language(identifier: target))\n                guard availability != .unsupported else { status = \"Thiết bị chưa hỗ trợ cặp ngôn ngữ này.\"; busy = false; return }\n                if !imageMode && availability == .supported {\n                    status = \"Đang chuẩn bị mô hình dịch…\"\n                    try await session.prepareTranslation()\n                }\n                translatedRegions = []\n                if imageMode && !regionTexts.isEmpty && input == regionTexts.joined(separator: \"\\n\") {\n                    let requests = regionTexts.map { TranslationSession.Request(sourceText: $0) }\n                    let responses = try await session.translations(from: requests)\n                    guard responses.count == regions.count else { status = \"Kết quả dịch ảnh chưa đầy đủ. Vui lòng thử lại.\"; busy = false; return }\n                    translatedRegions = responses.map { $0.targetText }\n                    output = translatedRegions.joined(separator: \"\\n\")\n                    showRegions = true\n                    showTranslated = true\n                } else {\n                    output = try await session.translate(input).targetText\n                }\n                status = \"\"\n            }\n            catch { status = \"Không dịch được. Kiểm tra cặp ngôn ngữ và tải mô hình.\"; output = \"\" }\n            busy = false\n        }\n        .onChange(of: photo) { _, item in\n            guard let item else { return }\n            busy = true\n            Task {\n                defer { busy = false; photo = nil }\n                do { if let data = try await item.loadTransferable(type: Data.self) { await recognize(data) } else { status = \"Không đọc được ảnh\" } }\n                catch { status = \"Không đọc được ảnh\" }\n            }\n        }\n        .sheet(isPresented: $camera) {\n            PremiumCamera { data in\n                camera = false\n                if let data { busy = true; Task { await recognize(data); busy = false } }\n            }\n        }\n    }\n    private func detectSource() {\n        let recognizer = NLLanguageRecognizer()\n        recognizer.processString(input)\n        guard let guess = recognizer.dominantLanguage?.rawValue, let match = languages.first(where: { $0 == guess }) else { status = \"Không xác định được ngôn ngữ nguồn được hỗ trợ.\"; return }\n        source = match\n        output = \"\"\n        status = source == target ? \"Hãy chọn ngôn ngữ đích khác.\" : \"Đã nhận diện ngôn ngữ nguồn.\"\n    }\n    private func recognize(_ data: Data) async {\n        output = \"\"; input = \"\"; regions = []; regionTexts = []; translatedRegions = []; previewImage = UIImage(data: data); status = \"Đang nhận diện chữ…\"\n        do {\n            var request = RecognizeTextRequest()\n            request.recognitionLevel = .accurate\n            request.automaticallyDetectsLanguage = true\n            let lines = try await request.perform(on: data)\n            let recognized = lines.compactMap { line -> (NormalizedRect, String)? in\n                guard let text = line.topCandidates(1).first?.string else { return nil }\n                return (line.boundingBox, text)\n            }\n            regions = recognized.map { $0.0 }\n            regionTexts = recognized.map { $0.1 }\n            input = regionTexts.joined(separator: \"\\n\")\n            status = input.isEmpty ? \"Không tìm thấy chữ\" : \"Đã nhận diện. Chỉnh sửa rồi bấm Dịch ngay.\"\n        } catch { status = \"Không nhận diện được ảnh\" }\n    }\n}\n\nstruct PremiumCamera: UIViewControllerRepresentable {\n    let completion: (Data?) -> Void\n    func makeCoordinator() -> Coordinator { Coordinator(completion) }\n    func makeUIViewController(context: Context) -> UIImagePickerController {\n        let picker = UIImagePickerController()\n        picker.sourceType = .camera\n        picker.delegate = context.coordinator\n        return picker\n    }\n    func updateUIViewController(_ uiViewController: UIImagePickerController, context: Context) {}\n    final class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {\n        let completion: (Data?) -> Void\n        init(_ completion: @escaping (Data?) -> Void) { self.completion = completion }\n        func imagePickerControllerDidCancel(_ picker: UIImagePickerController) { completion(nil) }\n        func imagePickerController(_ picker: UIImagePickerController, didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]) {\n            completion((info[.originalImage] as? UIImage)?.jpegData(compressionQuality: 0.9))\n        }\n    }\n}\n")
s = p.read_text()
marker = '                NavigationLink("Gói Premium")'
assert marker in s
s = s.replace(marker, '                if #available(iOS 18.0, *) { NavigationLink("Dịch văn bản và ảnh") { PremiumTextTools() } }\n' + marker, 1)
p.write_text(s)

import plistlib
info = Path("LiveSub/Resources/Info.plist")
with info.open("rb") as f: data = plistlib.load(f)
data["NSCameraUsageDescription"] = "Premium Live Sub sử dụng camera để chụp ảnh và nhận diện chữ cần dịch."
with info.open("wb") as f: plistlib.dump(data, f)

# Navigation shell keeps the original live view mounted beneath tool pages.
s = p.read_text()
anchor = "    public var body: some View {"
assert s.count(anchor) == 1
s = s.replace(anchor, r'''    @State private var premiumTab = 0
    private let premiumTint = Color(red: 0.03, green: 0.50, blue: 0.45)

    public var body: some View {
        ZStack {
            premiumLiveBody
                .navigationViewStyle(.stack)
                .frame(maxWidth: .infinity, maxHeight: .infinity)
                .opacity(premiumTab == 0 || premiumTab == 4 ? 1 : 0)
                .allowsHitTesting(premiumTab == 0 || premiumTab == 4)
                .accessibilityHidden(premiumTab != 0 && premiumTab != 4)
            ForEach([1, 2], id: \.self) { tab in
                NavigationView {
                    if #available(iOS 18.0, *) {
                        PremiumTextTools(imageMode: tab == 2)
                    } else {
                        Text("Cần iOS 18 trở lên")
                    }
                }.navigationViewStyle(.stack)
                    .opacity(premiumTab == tab ? 1 : 0)
                    .allowsHitTesting(premiumTab == tab)
                    .accessibilityHidden(premiumTab != tab)
            }
            if premiumTab == 3 {
                NavigationView { PremiumPlansView() }.navigationViewStyle(.stack)
            }
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(Color(uiColor: .systemGroupedBackground).ignoresSafeArea())
        .safeAreaInset(edge: .bottom, spacing: 0) {
            HStack(spacing: 0) {
                premiumTabButton(0, "Live Sub", "captions.bubble")
                premiumTabButton(1, "Văn bản", "character.bubble")
                premiumTabButton(2, "Dịch ảnh", "camera")
                premiumTabButton(3, "Premium", "crown")
                premiumTabButton(4, "Cài đặt", "gearshape")
            }
            .padding(.vertical, 4)
            .background(.regularMaterial)
        }
        .tint(premiumTint)
        .onChange(of: showSettings) { value in
            if !value && premiumTab == 4 { premiumTab = 0 }
        }
    }

    private func premiumTabButton(_ index: Int, _ title: String, _ symbol: String) -> some View {
        Button {
            premiumTab = index
            if index == 4 { showSettings = true }
        } label: {
            VStack(spacing: 4) {
                Image(systemName: symbol).font(.system(size: 21))
                Text(title).font(.caption.weight(premiumTab == index ? .semibold : .regular))
                    .lineLimit(1)
                    .minimumScaleFactor(0.8)
            }
            .foregroundStyle(premiumTab == index ? premiumTint : Color.secondary)
            .frame(maxWidth: .infinity, minHeight: 44)
            .contentShape(Rectangle())
            .accessibilityLabel(title)
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(premiumTab == index ? .isSelected : [])
    }

    private var premiumLiveBody: some View {''', 1)
s = s.replace('                if #available(iOS 18.0, *) { NavigationLink("Dịch văn bản và ảnh") { PremiumTextTools() } }\n', '', 1)
s = s.replace('                NavigationLink("Gói Premium") { PremiumPlansView() }.task { await PremiumStore.shared.refresh() }\n', '', 1)
p.write_text(s)

# Compact live navigation title; preserve original settings and live hosts.
s = p.read_text()
s = s.replace('.navigationBarTitleDisplayMode(.large)', '.navigationBarTitleDisplayMode(.inline)')
s = s.replace('.navigationTitle("Premium Live Sub")', '.navigationTitle("Premium Live Sub").navigationBarTitleDisplayMode(.inline)')
p.write_text(s)

# Vietnamese presentation labels only; never rewrite recognition or translation data.
s = p.read_text()
for old, new in [("I'm hearing", "Ngôn ngữ nguồn"), ("Subtitles in", "Ngôn ngữ dịch"), ("Swap languages", "Đảo ngôn ngữ"), ("Languages", "Ngôn ngữ"), ("LANGUAGES", "NGÔN NGỮ"), ("Ready", "Sẵn sàng")]:
    for prefix in ("Text(", "Label(", "Picker(", "Section(", "Button(", "Toggle("):
        s = s.replace(prefix + '"' + old + '"', prefix + '"' + new + '"')
p.write_text(s)

# Expand live language catalog with Apple Speech locales, preserving existing defaults.
p = Path("LiveSub/Translation/TranslationManager.swift")
s = p.read_text()
anchor = "public static let supportedLanguages: [AppLanguage] = ["
assert s.count(anchor) == 1
s = s.replace(anchor, "private static let baselineLanguages: [AppLanguage] = [", 1)
s = "import Speech\n" + s
anchor = "    // MARK: Persisted settings"
assert anchor in s
s = s.replace(anchor, '''    public static let supportedLanguages: [AppLanguage] = {
        var result = baselineLanguages
        let known = Set(result.map { $0.code })
        // Only add speech locales whose translation language is already supported by the baseline.
        let supported = Set(result.map { $0.langCode })
        for locale in SFSpeechRecognizer.supportedLocales().sorted(by: { $0.identifier < $1.identifier }) {
            let code = locale.identifier.replacingOccurrences(of: "_", with: "-")
            guard !known.contains(code), let lang = locale.languageCode, supported.contains(lang) else { continue }
            guard !result.contains(where: { $0.code == code }) else { continue }
            result.append(AppLanguage(code: code, langCode: lang, name: Locale.current.localizedString(forIdentifier: locale.identifier) ?? code, flag: ""))
        }
        return result
    }()

''' + anchor, 1)
p.write_text(s)

# Text auto-translation: debounce input and serialize sessions; reject stale results.
p = Path("LiveSub/Views/PremiumTextTools.swift")
if not p.exists():
    matches = list(Path("LiveSub").rglob("PremiumTextTools.swift"))
    assert len(matches) == 1
    p = matches[0]
s = p.read_text()
def replace_once(a,b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a,b,1)
replace_once('@State private var busy = false', '@State private var busy = false\n    @State private var autoTranslate = true\n    @State private var pendingText = ""\n    @State private var pendingSource = ""\n    @State private var pendingTarget = ""')
replace_once('Section("Ngôn ngữ") {', 'Section("Ngôn ngữ") {\n                if !imageMode { Toggle("Tự động dịch khi nhập", isOn: $autoTranslate) }')
replace_once('.disabled(busy)\n                Button("Xóa văn bản"', '.disabled(busy && imageMode)\n                Button("Xóa văn bản"')
replace_once('output = ""; status = "Đang dịch…"; busy = true', 'pendingText = input; pendingSource = source; pendingTarget = target\n                    output = ""; status = "Đang dịch…"; busy = true')
replace_once('.translationTask(config) { session in', '''.task(id: [input, source, target, String(autoTranslate), String(busy), String(languages.count)]) {
            guard !imageMode, autoTranslate, !busy, !languages.isEmpty else { return }
            guard !input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty, source != target else { output = ""; return }
            guard input != pendingText || source != pendingSource || target != pendingTarget else { return }
            output = ""
            do { try await Task.sleep(for: .milliseconds(500)) } catch { return }
            guard !Task.isCancelled else { return }
            pendingText = input; pendingSource = source; pendingTarget = target
            status = "Đang dịch…"; busy = true
            let next = TranslationSession.Configuration(source: Locale.Language(identifier: source), target: Locale.Language(identifier: target))
            if config == next { config?.invalidate() } else { config = next }
        }
        .translationTask(config) { session in''')
replace_once('output = try await session.translate(input).targetText', '''let requested = imageMode ? input : pendingText
                    let result = try await session.translate(requested).targetText
                    if imageMode || (input == requested && source == pendingSource && target == pendingTarget) { output = result }''')
p.write_text(s)
# Expose the existing background preference in settings.
p = Path("LiveSub/Views/ContentView.swift")
s = p.read_text()
if '@AppStorage("backgroundOpacity")' not in s:
    anchor = '    @AppStorage("subtitleMode")'
    assert s.count(anchor) == 1
    s = s.replace(anchor, '    @AppStorage("backgroundOpacity") private var backgroundOpacity: Double = 0.20\n' + anchor, 1)
anchor = 'Toggle("Center subtitles", isOn: $subtitleCentered)'
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + '\n                    VStack(alignment: .leading) {\n                        Text("Độ đậm nền: \\(Int(backgroundOpacity * 100))%")\n                        Slider(value: $backgroundOpacity, in: 0...1, step: 0.05)\n                        Button("Xóa nền (0%)") { backgroundOpacity = 0 }\n                    }', 1)
p.write_text(s)

# Clear stale text immediately, even while a previous request is running.
p = next(Path("LiveSub").rglob("PremiumTextTools.swift"))
s = p.read_text()
anchor = '.translationTask(config) { session in'
assert s.count(anchor) == 1
s = s.replace(anchor, '''.onChange(of: input) { _, value in
            guard !imageMode else { return }
            output = ""
            if value.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { status = ""; pendingText = "" }
        }
        .translationTask(config) { session in''', 1)
p.write_text(s)
