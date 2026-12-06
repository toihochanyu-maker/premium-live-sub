# iOS-first release route

Preserve approved V6.20 playback and quota-0 evidence. No new VPS, domain, commerce website, or external checkout required for native StoreKit release. Retain commerce code disabled for later channels. Do not submit or incur fees without owner approval.

## Critical path
1. Recover and verify original native source and approved IPA provenance; do not substitute another implementation.
2. Apply existing storekit-release-gate.md and quota-security-release-gate.md to actual app, not just test host.
3. Verify approved product IDs and pricing in App Store Connect, restore purchases and sandbox transactions. Use simulator CI where possible, retain device smoke test as unresolved until evidence exists.
4. Prepare accurate privacy disclosures from actual source, public privacy/support URLs on free static hosting, screenshots from actual build, review notes and rights evidence. Never publish private source to enable Pages.
5. Use Fastlane deliver/precheck after account authorization; review metadata report before submission. No automatic submission or release.

## References
- https://github.com/fastlane/fastlane
- https://docs.fastlane.tools/actions/deliver/
- https://docs.fastlane.tools/actions/check_app_store_metadata/
- https://developer.apple.com/app-store/review/guidelines/

## Blockers to verify
Native source/build provenance, Apple Developer membership and App Store Connect authorization, configured products, actual app test evidence, public privacy/support URLs. Do not report release readiness without evidence. Apple membership may incur fees; free tooling does not remove that requirement.
