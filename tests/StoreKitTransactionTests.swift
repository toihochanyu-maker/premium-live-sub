import XCTest
import StoreKit
import StoreKitTest

final class StoreKitTransactionTests: XCTestCase {
    @MainActor func testPurchaseAndExpiry() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.clearTransactions() }
        let id = "com.premiumlivesub.basic.monthly"
        let products = try await Product.products(for: [id])
        XCTAssertEqual(products.map(\.id), [id])
        try session.buyProduct(productIdentifier: id)
        try await waitForEntitlement(id, expected: true)
        try session.forceRenewalOfSubscription(productIdentifier: id)
        try await waitForEntitlement(id, expected: true)
        try session.expireSubscription(productIdentifier: id)
        try await waitForEntitlement(id, expected: false)
    }

    private func waitForEntitlement(_ id: String, expected: Bool) async throws {
        var consecutive = 0
        for _ in 0..<60 {
            var found = false
            for await result in Transaction.currentEntitlements {
                if case .verified(let tx) = result, tx.productID == id,
                   tx.revocationDate == nil, !tx.isUpgraded,
                   (tx.expirationDate ?? .distantFuture) > Date() {
                    found = true
                }
            }
            consecutive = found == expected ? consecutive + 1 : 0
            if consecutive >= 3 { return }
            try await Task.sleep(nanoseconds: 250_000_000)
        }
        XCTFail("Entitlement did not stabilize: \(id), expected \(expected)")
    }
}
