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
