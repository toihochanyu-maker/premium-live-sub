# Premium Live Sub — privacy disclosure draft (not for publication yet)

The app uses user-initiated screen broadcast or microphone access to recognize speech. Text translation, photo OCR, audio file transcription and speech playback are optional features. Before publishing, verify which audio and text leave the device, each provider, retention, model downloads, diagnostics and deletion behavior. Do not claim that all processing is offline. The current online fallback must be reviewed for provider terms and data handling before commercial release.

## Release checklist
- Confirm actual network destinations and data types for each mode.
- Confirm whether identifiers, analytics or purchase data are collected.
- Verify permission prompts and broadcast stop behavior.
- Complete App Store privacy labels from verified behavior.
- Supply verified publisher contact, privacy policy URL and retention/deletion terms.
- Obtain owner approval before publication.

No claims of zero collection or guaranteed confidentiality are approved by this draft.


## Upstream architecture evidence (not final release verification)
The upstream README at https://github.com/martinfou/live-sub describes iOS ReplayKit audio capture, local TCP loopback, Apple Speech recognition, Apple TranslationSession and Google GTX online fallback when local models are unavailable. Do not advertise fully offline processing or no external transmission until the pinned, patched release build is audited. Verify actual fallback request payload, endpoint, consent, retention and provider terms; distinguish local audio IPC from external transcript transfer. Confirm whether Apple speech recognition requires on-device mode in every path. No engine changes are authorized by this documentation.

## Verified pinned upstream source findings
Inspected ios/LiveSub/Translation/TranslationManager.swift at upstream a0a1af0b124e852150c4e39864d8770e632b2e1d. Google endpoint https://translate.googleapis.com/translate_a/single includes q (recognized text), sl, tl, client and dt query parameters. MyMemory endpoint https://api.mymemory.translated.net/get includes q and langpair. Both use URLSession.shared.data(for:). These are potential external transcript disclosures, not proof of runtime use in every session. Verify patched release reachability, provider terms, retention and consent before publishing; do not assert zero collection. No changes to translation engine.

## MyMemory provider review (2026-12-05)
Official terms https://mymemory.translated.net/terms-and-conditions restrict resale of services as-is without consent, prohibit quota circumvention, describe long-term storage of submitted segments and potential partner sharing. Whether GET lookup text has the same retention as contributed segments remains unconfirmed. Official limits https://mymemory.translated.net/doc/usagelimits.php specify 5,000 characters/day anonymous and 50,000 with valid contact email; https://mymemory.translated.net/doc/spec.php specifies 500 bytes per GET query. QTranslate reference https://github.com/YoukaiCat/QTranslate/blob/main/doc/free-endpoints.md describes chunking and pacing; do not copy code without license review. Before commercial release verify fallback reachability, provider permission and retention, and test quota exhaustion without stale captions. Preserve stable engine; no provider replacement or paid service authorized by this review.

## Release privacy verification matrix (2026-12-12)

Use synthetic, non-personal speech/text for all QA. Record the exact release commit and device/OS for each case; do not retain real transcripts or audio in public CI artifacts.

| Case | Required evidence before approval |
| --- | --- |
| Local translation model available | Confirm whether transcript leaves device; distinguish model download from text transmission. |
| Local model unavailable | Identify actual fallback destination and payload; verify disclosure before transmission and commercial permission. |
| Network unavailable or quota exhausted | Confirm clear failure state and no stale captions; preserve quota-0 acceptance and 24-minute behavior. |
| Speech permission denied or revoked | Verify recovery instructions and no unauthorized capture. |
| Broadcast stopped | Verify capture stops and document buffer/cache deletion behavior. |
| Purchase and restore | Identify purchase identifiers and any external transmission; distinguish Apple processing from app collection. |

These are pending verification cases, not passed tests. Do not finalize App Store privacy labels until data retention, linkage, purpose and third-party processing are verified. No change to runtime or entitlement behavior is made by this matrix.
