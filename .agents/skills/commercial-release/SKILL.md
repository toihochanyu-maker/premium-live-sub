---
name: commercial-release
description: Prepare reproducible IPA and compliant store release.
---

# commercial-release

Verify source provenance and licenses. Use XCTest and Fastlane with macOS CI after project discovery. Keep signing secrets outside repo. Review Apple public API, recording consent, privacy disclosures, StoreKit 2 and TestFlight requirements. No paid enrollment or submission without owner approval.

## StoreKit acceptance
Reference: https://github.com/RevenueCat/storekit2-demo-app and https://github.com/RevenueCat/ai-toolkit/tree/main/revenuecat/skills/revenuecat-testing-setup . Use native StoreKit 2, local Xcode configuration with matching monthly product IDs, no external SDK required. Test verified purchase, cancellation, pending, renewal, expiry, revocation and restore before enabling purchases. Keep preview disabled until feature entitlements and review disclosures are complete. Preserve V6.22 1800ms.
