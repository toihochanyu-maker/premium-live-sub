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
        let beforeRenewal = Set(session.allTransactions().filter { $0.productIdentifier == id }.map(\.identifier))
        XCTAssertFalse(beforeRenewal.isEmpty)
        try session.forceRenewalOfSubscription(productIdentifier: id)
        var newTransaction = false
        for _ in 0..<60 {
            if session.allTransactions().contains(where: { $0.productIdentifier == id && !beforeRenewal.contains($0.identifier) }) {
                newTransaction = true
                break
            }
            try await Task.sleep(nanoseconds: 250_000_000)
        }
        XCTAssertTrue(newTransaction, "Renewal must create a distinct transaction")
        try await waitForEntitlement(id, expected: true)
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let meter = UsageMeter(storage: UsageLedgerStorage(url: dir.appendingPathComponent("usage.json")))
        var verified = Set<String>()
        for await result in Transaction.currentEntitlements {
            if case .verified(let tx) = result, tx.productID == id, tx.revocationDate == nil, !tx.isUpgraded, (tx.expirationDate ?? .distantFuture) > Date() {
                verified.insert(tx.productID)
            }
        }
        let balance = try meter.remaining(period: "2026-12", verifiedIDs: verified)
        XCTAssertEqual(balance, 24000)
        let accepted = try meter.charge(seconds: 60, period: "2026-12", verifiedIDs: verified)
        XCTAssertTrue(accepted)
        let remaining = try meter.remaining(period: "2026-12", verifiedIDs: verified)
        XCTAssertEqual(remaining, 23940)
        try session.expireSubscription(productIdentifier: id)
        try await waitForEntitlement(id, expected: false)
        var expiredIDs = Set<String>()
        for await result in Transaction.currentEntitlements {
            if case .verified(let tx) = result, tx.productID == id,
               tx.revocationDate == nil, !tx.isUpgraded,
               (tx.expirationDate ?? .distantFuture) > Date() {
                expiredIDs.insert(tx.productID)
            }
        }
        XCTAssertTrue(expiredIDs.isEmpty)
        XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: expiredIDs), 1740)
        XCTAssertFalse(try meter.charge(seconds: 1741, period: "2026-12", verifiedIDs: expiredIDs))
        XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: expiredIDs), 1740)

    }

    @MainActor func testQuotaPersistenceAndRollover() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let storage = UsageLedgerStorage(url: dir.appendingPathComponent("usage.json"))
        let ids: Set<String> = ["com.premiumlivesub.basic.monthly"]
        let meter = UsageMeter(storage: storage)
        XCTAssertTrue(try meter.charge(seconds: 60, period: "2026-12", verifiedIDs: ids))
        try meter.flush()
        let reopened = UsageMeter(storage: storage)
        for _ in 0..<3 {
            XCTAssertEqual(try reopened.remaining(period: "2026-12", verifiedIDs: ids), 23940)
        }
        XCTAssertEqual(try reopened.remaining(period: "2027-01", verifiedIDs: ids), 24000)
        XCTAssertTrue(try reopened.charge(seconds: 60, period: "2027-01", verifiedIDs: ids))
        try reopened.flush()
        XCTAssertEqual(try UsageMeter(storage: storage).remaining(period: "2027-01", verifiedIDs: ids), 23940)
        XCTAssertEqual(try reopened.remaining(period: "2027-01", verifiedIDs: []), 1140)
    }

    @MainActor func testRefundRevokesEntitlement() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.clearTransactions() }
        let id = "com.premiumlivesub.basic.monthly"
        try session.buyProduct(productIdentifier: id)
        try await waitForEntitlement(id, expected: true)
        let transaction = try XCTUnwrap(session.allTransactions().first(where: { $0.productIdentifier == id }))
        try session.refundTransaction(identifier: transaction.identifier)
        try await waitForEntitlement(id, expected: false)
    }

    @MainActor func testExhaustionAndClockRollback() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let storage = UsageLedgerStorage(url: dir.appendingPathComponent("usage.json"))
        let meter = UsageMeter(storage: storage)
        let ids = Set<String>()
        XCTAssertTrue(try meter.charge(seconds: 1800, period: "2026-12", verifiedIDs: ids))
        XCTAssertFalse(try meter.charge(seconds: 1, period: "2026-12", verifiedIDs: ids))
        XCTAssertEqual(try meter.remaining(period: "2026-11", verifiedIDs: ids), 0)
        XCTAssertEqual(try UsageMeter(storage: storage).remaining(period: "2026-12", verifiedIDs: ids), 0)
        XCTAssertEqual(try meter.remaining(period: "2027-01", verifiedIDs: ids), 1200)
        XCTAssertFalse(try meter.charge(seconds: .infinity, period: "2027-01", verifiedIDs: ids))
        XCTAssertFalse(try meter.charge(seconds: -1, period: "2027-01", verifiedIDs: ids))
        XCTAssertEqual(try meter.remaining(period: "2027-01", verifiedIDs: ids), 1200)
    }

    @MainActor func testFractionalChargePersistence() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let storage = UsageLedgerStorage(url: dir.appendingPathComponent("usage.json"))
        let meter = UsageMeter(storage: storage)
        XCTAssertTrue(try meter.charge(seconds: 0.25, period: "2026-12", verifiedIDs: []))
        XCTAssertEqual(try UsageMeter(storage: storage).remaining(period: "2026-12", verifiedIDs: []), 1799.75, accuracy: 0.0001)
    }

    @MainActor func testFailedWriteDoesNotConsumeQuota() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let storage = UsageLedgerStorage(url: dir.appendingPathComponent("usage.json"))
        let meter = UsageMeter(storage: storage)
        XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: []), 1800)
        try Data([0]).write(to: dir)
        XCTAssertThrowsError(try meter.charge(seconds: 1, period: "2026-12", verifiedIDs: []))
        XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: []), 1800)
        try FileManager.default.removeItem(at: dir)
        XCTAssertTrue(try meter.charge(seconds: 1, period: "2026-12", verifiedIDs: []))
        XCTAssertEqual(try UsageMeter(storage: storage).remaining(period: "2026-12", verifiedIDs: []), 1799)
    }

    @MainActor func testBillingGracePeriod() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.resetToDefaultState(); session.clearTransactions() }
        let id = "com.premiumlivesub.basic.monthly"
        try session.buyProduct(productIdentifier: id)
        try await waitForEntitlement(id, expected: true)
        session.billingGracePeriodIsEnabled = true
        session.shouldEnterBillingRetryOnRenewal = true
        try session.forceRenewalOfSubscription(productIdentifier: id)
        let products = try await Product.products(for: [id])
        let product = try XCTUnwrap(products.first)
        let subscription = try XCTUnwrap(product.subscription)
        for _ in 0..<60 {
            let statuses = try await subscription.status
            if statuses.contains(where: { $0.state == .inGracePeriod }) {
                var entitled = false
                for await result in Transaction.currentEntitlements {
                    if case .verified(let tx) = result, tx.productID == id,
                       tx.revocationDate == nil, !tx.isUpgraded {
                        entitled = true
                    }
                }
                XCTAssertTrue(entitled)
                return
            }
            try await Task.sleep(nanoseconds: 250_000_000)
        }
        XCTFail("Expected billing grace period")
    }

    @MainActor func testAnnualPlansUseMonthlyAllowance() throws {
        let dir = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        defer { try? FileManager.default.removeItem(at: dir) }
        let meter = UsageMeter(storage: UsageLedgerStorage(url: dir.appendingPathComponent("usage.json")))
        for (plan, minutes) in [("basic", 400), ("pro", 1200), ("max", 3000)] {
            let annual: Set<String> = ["com.premiumlivesub.\(plan).yearly"]
            let monthly: Set<String> = ["com.premiumlivesub.\(plan).monthly"]
            XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: annual), Double(minutes * 60))
            XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: monthly), Double(minutes * 60))
            XCTAssertEqual(try meter.remaining(period: "2026-12", verifiedIDs: annual.union(monthly)), Double(minutes * 60))
        }
    }

    @MainActor func testAllSixProductsAvailable() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        let ids = Set(["basic", "pro", "max"].flatMap { plan in
            ["monthly", "yearly"].map { "com.premiumlivesub.\(plan).\($0)" }
        })
        let products = try await Product.products(for: ids)
        XCTAssertEqual(Set(products.map(\.id)), ids)
        for product in products {
            let subscription = try XCTUnwrap(product.subscription)
            XCTAssertEqual(subscription.subscriptionPeriod.unit, product.id.hasSuffix(".yearly") ? .year : .month)
            XCTAssertEqual(subscription.subscriptionPeriod.value, 1)
        }
    }

    @MainActor func testCancellationRetainsPaidAccess() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        defer { session.resetToDefaultState(); session.clearTransactions() }
        let id = "com.premiumlivesub.basic.monthly"
        try session.buyProduct(productIdentifier: id)
        try await waitForEntitlement(id, expected: true)
        let transaction = try XCTUnwrap(session.allTransactions().first(where: { $0.productIdentifier == id }))
        try session.disableAutoRenewForTransaction(identifier: transaction.identifier)
        try await waitForEntitlement(id, expected: true)
        try session.expireSubscription(productIdentifier: id)
        try await waitForEntitlement(id, expected: false)
    }

    @MainActor func testEmptyPurchaseHistory() async throws {
        let session = try SKTestSession(configurationFileNamed: "PremiumProducts")
        session.resetToDefaultState()
        session.disableDialogs = true
        session.clearTransactions()
        for plan in ["basic", "pro", "max"] {
            for period in ["monthly", "yearly"] {
                try await waitForEntitlement("com.premiumlivesub.\(plan).\(period)", expected: false)
            }
        }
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
