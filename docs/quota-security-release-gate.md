# Quota security release gate

Observed in patches/v623-quota-core.py: local JSON ledger, UTC calendar month, atomic persistence per accepted charge. Missing file creates a new ledger. Clock rollback is guarded only relative to stored period; forward clock jumps, deletion/reinstall and cross-device usage are not prevented. StoreKit verifies subscription entitlement, not consumed minutes.

## Acceptance before enabling enforcement
- Measure audio callback frequency and disk-write latency on a QA build; avoid synchronous per-buffer writes on the recognition path without evidence.
- Test corrupt ledger, reinstall, clock changes, concurrent sessions and upgrade/downgrade.
- Evaluate Keychain as local defense in depth, not a guaranteed reinstall or cross-device solution. Reference https://github.com/kishikawakatsumi/KeychainAccess (evaluate only; native Security API preferred).
- If account-wide or tamper-resistant quotas are required, use authoritative server time and an authenticated server ledger with idempotent usage events. Reference https://github.com/RevenueCat/purchases-ios for entitlement patterns, not usage metering.
- Do not claim fraud prevention is complete based on simulator tests. Preserve approved stable translation and keep enforcement disabled until device acceptance. Do not change billing-period policy or introduce paid infrastructure without owner approval.
