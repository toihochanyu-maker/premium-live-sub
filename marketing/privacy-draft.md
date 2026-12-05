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
