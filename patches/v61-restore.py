from pathlib import Path
p=Path("LiveSub/Views/PremiumPlansView.swift")
s=p.read_text()
assert 'Button("Refresh") { Task { await refresh() } }' in s
s=s.replace('@State private var active = false','@State private var active = false\n    @State private var restoring = false')
s=s.replace('Button("Refresh") { Task { await refresh() } }','''Button("Refresh") { Task { await refresh() } }
                Button("Restore purchases") {
                    Task {
                        restoring = true
                        defer { restoring = false }
                        do {
                            try await AppStore.sync()
                            await refresh()
                            status = active ? "Subscription restored" : "No active subscription found"
                        } catch { status = error.localizedDescription }
                    }
                }
                .disabled(restoring)''')
s=s.replace('transaction.revocationDate == nil {','transaction.revocationDate == nil,\n               !transaction.isUpgraded,\n               transaction.expirationDate.map({ $0 > Date() }) ?? false {')
p.write_text(s)
