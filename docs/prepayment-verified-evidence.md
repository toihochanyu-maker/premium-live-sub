# Prepayment evidence

Verified GitHub Actions runs: 47603082665 (both quota variants, simulator capture and medium Dynamic Island dimensions); 47602963223 (JPEG validation); 47598759719 (66 commerce tests); 47598361898 (isolated StoreKit runtime); 47600077451 (catalog audit fixtures).

Apple screenshot reference: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications
Fastlane reference: https://docs.fastlane.tools/getting-started/ios/screenshots/

Do not equate launch screenshot with visual content review, ReplayKit playback, signed distribution, or real purchases. Remaining before payment: inspect actual screenshot content, confirm supported device families and any iPad screenshot requirement, review release privacy and metadata, and verify release archive configuration without paid credentials. After enrollment: signing, App Store Connect setup, sandbox and device acceptance. Preserve quota-0 V6.20; no paid provisioning or submission without owner approval.

## CI recheck — 2026-12-10

Head checked: `74ab5aee0dcaa5b6bec925c36368b6fc9da973f0`.
- [Commerce workflow lint](https://github.com/toihochanyu-maker/premium-live-sub/actions/runs/48135854639): completed, success.
- [Retry Premium simulator visual QA](https://github.com/toihochanyu-maker/premium-live-sub/actions/runs/48135854628): completed, failure; job `147724009963` cancelled, no step data. Job log retrieval returned HTTP 404 BlobNotFound. Root cause remains unverified; do not infer an app defect or successful capture.
- No new macOS run requested: remaining free Actions allowance and spending controls have not been verified. Do not rerun until zero-cost execution is established.
- Lint success is not a substitute for runtime tests, visual acceptance or release archive verification. No change to quota variants or application code in this evidence update.

## Visual artifact inspection — 2026-12-12

Downloaded existing [visual QA artifact 15968272604](https://github.com/toihochanyu-maker/premium-live-sub/actions/runs/47603082665/artifacts/15968272604) from head `13fb3f5d9ee2de5cdec93be365371656e673aa86`; ZIP contains only `launch.png` and `launch.jpg`. PNG decoded at 1206 × 2622. Actual visual inspection: the iOS speech recognition permission alert obscures the main interface; English and Vietnamese labels coexist. Reject this capture for App Store marketing. The alert also says speech data will be sent to Apple, so review privacy disclosures against actual recognition configuration; do not infer that all recognition is on-device from the purpose string alone.

Next capture must handle simulator permissions before taking screenshots, show the unobscured interface and representative features, and verify localization. Existing artifact was reused without starting a paid runner or uploading new artifacts. This is a documentation-only change; V6.20 and quota-0 are untouched. Visual QA remains open.

## Archive audit artifact inspection — 2026-12-12

Downloaded and inspected `archive-audit.json` from [artifact 16172411211](https://github.com/toihochanyu-maker/premium-live-sub/actions/runs/48067710370/artifacts/16172411211). Both build jobs (quota 0 and 1) and visual job report success in run 48067710370. Both app and broadcast extension declare device families [1, 2], version 1.5.20: iPad screenshots are required for the current configuration. App privacy manifest audit lists UserDefaults CA92.1 and SystemBootTime 35F9.1; tracking and encryption declaration are null in the audit, and the extension has no listed privacy manifest. These are review findings, not proof of noncompliance or compliance. Verify source API usage, tracking declaration, extension requirements and export compliance before submission. The retry workflow defaults to run 48067710370, but its current artifact listing has no `premium-simulator-build`; do not dispatch against that source without a valid matching artifact. Existing unsigned archive audit does not establish signed distribution readiness. No new runner or artifact upload requested; no app or quota changes.
