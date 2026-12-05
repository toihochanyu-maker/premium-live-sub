# Apple release setup

Reference: https://github.com/Apple-Actions/Example-iOS/blob/main/.github/workflows/build-ios-app.yml (MIT).

## Before enrollment
- Preserve stable translation build and pricing. StoreKit simulator run 47473890109: 17 tests passed. Privacy build run 47474162707: both variants passed.
- Complete privacy disclosures, support contact and device acceptance. Unsigned builds are not distribution builds.

## After enrollment
1. Confirm Team ID and register the app and broadcast extension identifiers (proposed com.premiumlivesub.app and com.premiumlivesub.app.LiveSubBroadcast). Verify capabilities against actual entitlements.
2. Create App Store Connect app record and distribution certificate and profiles for both targets.
3. Configure repository variables APPSTORE_ISSUER_ID and APPSTORE_API_KEY_ID; secrets APPSTORE_API_PRIVATE_KEY, APPSTORE_CERTIFICATES_FILE_BASE64 and APPSTORE_CERTIFICATES_PASSWORD. Never commit credentials.
4. Run signing-preflight.yml. Use Apple-Actions/import-codesign-certs and download-provisioning-profiles, then archive/export with Xcode. Match both profile names to export options. Verify signed app and extension.
5. Verify actual iPhone behavior, Sandbox subscriptions and release quota switches before submission.
6. Upload signed build to App Store Connect. TestFlight group distribution is optional; direct App Review is preferred. Do not automatically submit beta review or publish.

References: https://github.com/Apple-Actions/download-provisioning-profiles and https://github.com/Apple-Actions/upload-testflight-build/blob/main/README.md . The latter defaults to TestFlight metadata processing; do not enable groups or invent export compliance answers. Actual signing/upload remains blocked until credentials and membership are available.

## Reusable bootstrap option
Apple-Actions/download-provisioning-profiles provides scripts/setup.sh and scripts/generate-export-options.sh. Review the pinned upstream script before execution. Supply both app and extension bundle IDs and names, confirm required capabilities, and generate ExportOptions.plist mapping both profiles. Run only after enrollment and explicit credential setup; never commit .p8 or .p12 files. The download action alone does not create profiles. Reference: https://github.com/Apple-Actions/download-provisioning-profiles

## Owner-selected brand and enrollment handoff (2026-12-05)
Brand: Enkiupi. App name remains Premium Live Sub. Owner intends to purchase Apple Developer membership; enrollment and payment not yet confirmed. Individual enrollment uses legal personal name for seller/developer display; do not assume Enkiupi is an approved organization or seller name. Keep brand as marketing identity pending name availability and applicable rights. No app assets, identifiers, source, pricing or build changes authorized by this branding decision. Prepare paperwork only; copyright filing remains first, no upload or submission until owner approval and release gates satisfied. Never request Apple ID password or OTP.
