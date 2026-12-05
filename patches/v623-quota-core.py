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
        try FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
        try JSONEncoder().encode(ledger).write(to: url, options: .atomic)
    }
}
''')
