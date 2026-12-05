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
''')
