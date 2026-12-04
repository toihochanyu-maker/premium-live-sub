from pathlib import Path
p=Path("LiveSub/Views/ContentView.swift")
s=p.read_text()
assert "                actionsSection" in s
p.write_text(s.replace("                actionsSection",'''                actionsSection
                NavigationLink("Premium plans (preview)") { PremiumPlansView() }''',1))
Path("LiveSub/Views/PremiumPlansView.swift").write_text('''import SwiftUI
import StoreKit

struct PremiumPlansView: View {
    private let ids = ["com.premiumlivesub.plus.monthly", "com.premiumlivesub.ai.monthly"]
    @State private var products: [Product] = []
    @State private var active = false
    @State private var activeIDs: Set<String> = []
    @State private var status = "Checking availability"
    var body: some View {
        Form {
            Section("Premium preview") {
                Text("Purchases are disabled in this preview.")
                Text(activeIDs.contains(ids[1]) ? "AI Premium" : activeIDs.contains(ids[0]) ? "Plus" : "Free access")
                ForEach(products, id: \\.id) { product in
                    HStack {
                        Text(product.displayName)
                        Spacer()
                        Text(product.displayPrice)
                    }
                }
                Text(status)
                Button("Refresh") { Task { await refresh() } }
            }
        }
        .navigationTitle("Premium")
        .task { await refresh() }
        .task {
            for await result in Transaction.updates {
                if case .verified(let transaction) = result, ids.contains(transaction.productID) {
                    await refresh()
                }
            }
        }
    }
    private func refresh() async {
        do {
            products = try await Product.products(for: ids)
            status = products.isEmpty ? "Plans not configured yet" : "Plans available for preview"
        } catch { status = error.localizedDescription }
        var found = false
        var verifiedIDs: Set<String> = []
        for await result in Transaction.currentEntitlements {
            if case .verified(let transaction) = result,
               ids.contains(transaction.productID), transaction.revocationDate == nil {
                found = true
                verifiedIDs.insert(transaction.productID)
            }
        }
        activeIDs = verifiedIDs
        active = found
    }
}
''')
