# StoreKit release gate

Reference: https://github.com/RevenueCat/ai-toolkit/blob/main/revenuecat/skills/revenuecat-testing-setup/SKILL.md

Keep native StoreKit; no new SDK required. Use local StoreKitTest for fast deterministic checks, then Apple Sandbox and TestFlight before release. Never charge real money during QA.

## Required evidence
- Purchase, renewal, expiration, cancellation, refund and restore: record verified transaction and entitlement outcomes.
- Verify repeated entitlement reads do not reset usage; verify persistence after restart and quota exhaustion.
- Verify calendar rollover separately from subscription renewal; do not change the approved quota policy without confirmation.
- Verify upgrade/downgrade and billing retry; test annual subscriptions separately from monthly quota allocation.
- Run native simulator tests and retain xcresult. Then exercise the actual application UI and metering, not only the isolated test host.
- Sandbox: verify real configured product IDs and restore on a fresh install; TestFlight smoke test before submission.
- Preserve stable translation behavior, logo, pricing, main and Android. No production purchase or publication as a test.

Record commit, CI run, pass/fail and remaining blockers. A pending run is not a pass.
