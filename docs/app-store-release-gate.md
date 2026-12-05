# App Store release gate
Apply during V4–V6. Review current Apple App Review Guidelines, especially public API and intended use of PiP/background execution, ReplayKit recording consent and indication, privacy and data retention, third-party licenses, and StoreKit subscription disclosures. Do not assume competitor approval guarantees ours. Document actual audio capture and processing, permissions, privacy policy and App Privacy answers. Test on device, prepare review instructions and screenshots, verify signing and direct App Review readiness; TestFlight is optional. No paid enrollment, purchase or submission without owner approval. Preserve V3 and main; prioritize stable core functionality over feature expansion.


## Direct submission acceptance
- Verify actual purchase controls are enabled in the release candidate and quota enforcement is accepted on device; preview builds are not release candidates.
- Public working privacy policy URL and in-app link, accurate privacy disclosures, support contact and actual screenshots required before submission.
- Submit first subscriptions with app version; no mandatory TestFlight stage. Physical device testing remains required for acceptance.
- References: https://developer.apple.com/app-store/review/guidelines/ and https://developer.apple.com/help/app-store-connect/manage-submissions-to-app-review/submit-an-app
