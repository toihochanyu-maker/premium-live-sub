# V6 release acceptance

Use the latest successful cumulative IPA; retain V5 as rollback. Build success is not device acceptance.

## iPhone 12 Pro Max / iOS 18
- [ ] Launch and verify version; start/stop ReplayKit and PiP.
- [ ] Watch Japanese video for 60 minutes; record crashes, stale captions, heat and battery.
- [ ] Switch away from YouTube and back 10 times; measure time from resumed audio to first translated caption.
- [ ] Check compact mode, text size, colors, language labels and idle clear.
- [ ] Text translation: supported and unsupported pairs, offline packs, swap and copy.
- [ ] Photo OCR: clear text, rotated image, no text, cancellation.
- [ ] Dictation: permission denial, stop, leave screen, verify live subtitle language remains unchanged.
- [ ] Speech playback: stop, unavailable voice, leaving screen.
- [ ] WhisperKit: explicit model download, offline audio file, cancel/failure, RAM and heat; no live-ASR replacement until measured.

## StoreKit local test gate
Use Xcode local StoreKit configuration, matching com.premiumlivesub.plus.monthly and com.premiumlivesub.plus.yearly. Prices are test placeholders only. Test product loading, verified/unverified entitlements, expiration, revocation, purchase cancellation, restore and renewal before enabling purchase UI. Current preview is read-only; purchase tests are not yet executable.

Reference: https://developer.apple.com/documentation/xcode/setting-up-storekit-testing-in-xcode

No paid enrollment, production purchase, or submission without owner approval. Record evidence for each checked item. Android remains paused.
