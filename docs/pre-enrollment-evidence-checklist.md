# Pre-enrollment evidence gate

This is an evidence checklist, not a claim of readiness. Preserve V6.20, quota-0, logo and pricing. No paid enrollment or submission automatically.

- [ ] Record successful build SHA and artifact links; baseline 77672a06eaffa3b689fca7af3807886f989e9a8a, run 47614080842.
- [ ] Inspect actual simulator screenshots, verify content, count (1–10 per required size), JPEG/PNG without transparency, and dimensions against current Apple specifications. Include medium Dynamic Island iPhone (1179×2556 or 1206×2622 portrait, or corresponding landscape); include 13-inch iPad if supported (2064×2752 or 2048×2732 portrait, or corresponding landscape). Do not upscale unrelated screenshots or fabricate UI. Reuse Pillow and existing capture workflow.
- [ ] Run `python3 marketing/prepare_metadata.py --check`; review Vietnamese and English copy against actual functionality and subscription terms.
- [ ] Verify public privacy and support URLs, and reconcile disclosures with actual network fallback and third-party SDKs. Do not claim no collection without evidence.
- [ ] Record existing simulator StoreKit, privacy and regression results; distinguish unsigned build from distribution build.
- [ ] List unresolved device acceptance, signing, App Store Connect and sandbox steps separately as post-enrollment gates. Never report these as passed without evidence.
- [ ] Confirm owner copyright-first decision before recommending payment. READY TO PAY requires documented evidence for all applicable pre-enrollment checks, not merely this checklist.

Official references: https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/ and https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy and https://developer.apple.com/help/app-store-connect/reference/app-information/app-information/ .
