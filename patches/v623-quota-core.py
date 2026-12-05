from pathlib import Path
p = Path("LiveSub/Views/UsageLedger.swift")
p.write_text(r'''import Foundation

struct UsageLedger: Codable {
    var period: String
    var usedSeconds: Double = 0
    var firstPeriod: String
    init(period: String) {
        self.period = period
        self.firstPeriod = period
    }
    mutating func rollover(to next: String) {
        guard next > period else { return }
        period = next
        usedSeconds = 0
    }
    func remaining(limitMinutes: Int) -> Double {
        max(0, Double(limitMinutes) * 60 - usedSeconds)
    }
    var freeMinutes: Int { period == firstPeriod ? 30 : 20 }
    mutating func consume(seconds: Double, limitMinutes: Int) -> Bool {
        guard seconds.isFinite, seconds > 0, seconds <= remaining(limitMinutes: limitMinutes) else { return false }
        usedSeconds += seconds
        return true
    }
}
struct UsageLedgerStorage {
    let url: URL
    func load(period: String) throws -> UsageLedger {
        guard FileManager.default.fileExists(atPath: url.path) else {
            return UsageLedger(period: period)
        }
        var ledger = try JSONDecoder().decode(UsageLedger.self, from: Data(contentsOf: url))
        guard ledger.usedSeconds.isFinite, ledger.usedSeconds >= 0 else {
            throw CocoaError(.fileReadCorruptFile)
        }
        ledger.rollover(to: period)
        return ledger
    }
    func save(_ ledger: UsageLedger) throws {
        let directory = url.deletingLastPathComponent()
        if !FileManager.default.fileExists(atPath: directory.path) {
            try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: true)
        }
        try JSONEncoder().encode(ledger).write(to: url, options: .atomic)
    }
}
enum SubscriptionAllowance {
    static func minutes(for productID: String) -> Int? {
        switch productID {
        case "com.premiumlivesub.basic.monthly", "com.premiumlivesub.basic.yearly": return 400
        case "com.premiumlivesub.pro.monthly", "com.premiumlivesub.pro.yearly": return 1200
        case "com.premiumlivesub.max.monthly", "com.premiumlivesub.max.yearly": return 3000
        default: return nil
        }
    }
    static func effectiveLimit(verifiedIDs: Set<String>, freeMinutes: Int) -> Int {
        verifiedIDs.compactMap { minutes(for: $0) }.max() ?? freeMinutes
    }
}
@MainActor
final class UsageMeter {
    private let storage: UsageLedgerStorage
    private var cachedLedger: UsageLedger?
    private var dirtySeconds = 0.0
    private func ledger(for period: String) throws -> UsageLedger {
        if let cached = cachedLedger, period <= cached.period { return cached }
        try flush()
        let loaded = try storage.load(period: period)
        cachedLedger = loaded
        return loaded
    }
    func flush() throws {
        guard dirtySeconds > 0, let cached = cachedLedger else { return }
        try storage.save(cached)
        dirtySeconds = 0
    }
    private let checkpointSeconds: Double
    init(storage: UsageLedgerStorage, checkpointSeconds: Double = 0) { self.storage = storage; self.checkpointSeconds = checkpointSeconds }
    static let shared = UsageMeter(storage: UsageLedgerStorage(url: FileManager.default.urls(for: .applicationSupportDirectory, in: .userDomainMask)[0].appendingPathComponent("PremiumLiveSub/usage.json")), checkpointSeconds: 1)
    static func currentPeriod(now: Date = Date()) -> String {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = TimeZone(secondsFromGMT: 0)!
        let parts = calendar.dateComponents([.year, .month], from: now)
        return String(format: "%04d-%02d", parts.year!, parts.month!)
    }
    func remaining(period: String, verifiedIDs: Set<String>) throws -> Double {
        let ledger = try ledger(for: period)
        let limit = SubscriptionAllowance.effectiveLimit(verifiedIDs: verifiedIDs, freeMinutes: ledger.freeMinutes)
        return ledger.remaining(limitMinutes: limit)
    }
    func charge(seconds: Double, period: String, verifiedIDs: Set<String>) throws -> Bool {
        var ledger = try ledger(for: period)
        let limit = SubscriptionAllowance.effectiveLimit(verifiedIDs: verifiedIDs, freeMinutes: ledger.freeMinutes)
        guard ledger.consume(seconds: seconds, limitMinutes: limit) else { return false }
        let pending = dirtySeconds + seconds
        if pending >= checkpointSeconds || ledger.remaining(limitMinutes: limit) <= 0 {
            try storage.save(ledger)
            dirtySeconds = 0
        } else {
            dirtySeconds = pending
        }
        cachedLedger = ledger
        return true
    }
}
''')
