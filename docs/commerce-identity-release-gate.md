# Cross-platform entitlement release gate

Reference: https://github.com/RevenueCat/purchases-ios/blob/main/Sources/Purchasing/Purchases/PurchasesType.swift and https://github.com/RevenueCat/ai-toolkit/tree/main/revenuecat/skills/revenuecat-testing-setup . Reference architecture only; no SDK adoption.

- Keep native StoreKit and quota-0 baseline unchanged.
- Use a stable authenticated account identity for web and iOS; never trust a client-supplied entitlement or email as proof of purchase.
- Associate Apple purchases with an account using a server-issued appAccountToken UUID; verify Apple signed transactions server-side before granting cross-platform access.
- Reject account mismatch and sandbox transactions in production; test replay, refund, expiry and restore on a fresh install.
- Do not sum overlapping allowances without an explicit product policy.
- Local StoreKit tests are not Apple sandbox evidence. Require separate signed-device/TestFlight acceptance before enabling real payments.
- No external checkout links in the iOS app unless applicable storefront rules permit them. No production activation or submission in this change.
