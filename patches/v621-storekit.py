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
        "com.martinfournier.livesub.basic.monthly",
        "com.martinfournier.livesub.basic.yearly",
        "com.martinfournier.livesub.pro.monthly",
        "com.martinfournier.livesub.pro.yearly",
        "com.martinfournier.livesub.max.monthly",
        "com.martinfournier.livesub.max.yearly"
    ]

    @Published private(set) var products: [Product] = []
    @Published private(set) var activeProductIDs: Set<String> = []
    @Published var message = "Loading plans…"
    @Published var isBusy = false
    private var updatesTask: Task<Void, Never>?

    init() {
        updatesTask = Task {
            for await result in Transaction.updates {
                await handle(result)
            }
        }
        Task { await refresh() }
    }

    deinit { updatesTask?.cancel() }

    func refresh() async {
        do {
            products = try await Product.products(for: Self.productIDs)
                .sorted { $0.id < $1.id }
            message = products.isEmpty
                ? "Plans are being prepared. Please check again later."
                : "Prices are provided by the App Store."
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
                message = "Purchase verified."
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
        isBusy = true
        defer { isBusy = false }
        do {
            try await AppStore.sync()
            await updateEntitlements()
            message = "Purchase restoration completed."
        } catch {
            message = "Restore failed: \(error.localizedDescription)"
        }
    }

    private func handle(_ result: VerificationResult<Transaction>) async {
        guard case .verified(let transaction) = result else {
            message = "The App Store could not verify this transaction."
            return
        }
        await transaction.finish()
        await updateEntitlements()
    }

    private func updateEntitlements() async {
        var active = Set<String>()
        for await result in Transaction.currentEntitlements {
            guard case .verified(let transaction) = result,
                  Self.productIDs.contains(transaction.productID),
                  transaction.revocationDate == nil,
                  (transaction.expirationDate == nil || transaction.expirationDate! > Date())
            else { continue }
            active.insert(transaction.productID)
        }
        activeProductIDs = active
    }

    var hasPremium: Bool { !activeProductIDs.isEmpty }
}
'''
(views / "PremiumStore.swift").write_text(store)

view = r'''import SwiftUI
import StoreKit

struct PremiumPlansView: View {
    @StateObject private var store = PremiumStore()

    private var groupedProducts: [(String, [Product])] {
        let groups = [
            ("Basic", store.products.filter { $0.id.contains(".basic.") }),
            ("Pro", store.products.filter { $0.id.contains(".pro.") }),
            ("Max", store.products.filter { $0.id.contains(".max.") })
        ]
        return groups.filter { !$0.1.isEmpty }
    }

    var body: some View {
        Form {
            Section {
                Label(store.hasPremium ? "Premium is active" : "Choose a plan",
                      systemImage: store.hasPremium ? "checkmark.seal.fill" : "crown.fill")
                    .font(.headline)
                Text("Choose monthly or annual access. The final price and billing terms are shown by Apple before you confirm.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }

            ForEach(groupedProducts, id: \.0) { name, products in
                Section(name) {
                    ForEach(products, id: \.id) { product in
                        HStack(spacing: 12) {
                            VStack(alignment: .leading, spacing: 3) {
                                Text(product.displayName).font(.headline)
                                Text(product.description)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                Text(product.displayPrice)
                                    .font(.subheadline.weight(.semibold))
                            }
                            Spacer()
                            Button("Subscribe") {
                                Task { await store.purchase(product) }
                            }
                            .buttonStyle(.borderedProminent)
                            .disabled(store.isBusy || store.activeProductIDs.contains(product.id))
                        }
                    }
                }
            }

            Section {
                Button("Restore purchases") { Task { await store.restore() } }
                    .disabled(store.isBusy)
                Button("Refresh plans") { Task { await store.refresh() } }
                    .disabled(store.isBusy)
                Link("Manage or cancel subscription",
                     destination: URL(string: "https://apps.apple.com/account/subscriptions")!)
                Text(store.message)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .navigationTitle("Premium plans")
        .task { await store.refresh() }
    }
}
'''
(views / "PremiumPlansView.swift").write_text(view)

p = Path("LiveSub/Views/ContentView.swift")
s = p.read_text()
marker = "                actionsSection"
assert marker in s
s = s.replace(marker, marker + '\n                NavigationLink("Premium plans") { PremiumPlansView() }', 1)
p.write_text(s)
