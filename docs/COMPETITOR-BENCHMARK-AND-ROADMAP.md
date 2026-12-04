# Competitor benchmark — live subtitles and translation

Research date: 2026-12-05

## Primary benchmark
The closest public App Store match to the competitor previously shown by the product owner is "Live Translator: AI Subtitles" / "Live Subtitles" (App Store ID 6760197210). Confirm identity against the user's screenshots before treating every feature as the same app.

Publicly listed strengths:
- System-audio live captions and translation across video, calls, games, streams and other apps.
- Floating Picture-in-Picture subtitles.
- Original + translation bilingual display; microphone mode.
- 50+ languages claimed in listing.
- Free minutes, subscriptions and pay-as-you-go minute packs.
- Release 1.5.6 specifically says previously read subtitles are no longer rewritten and new text appears at a steady, comfortable speed.
- Release 1.5.4 explains listening / waiting / no sound states.
- Release 1.5.5 explains minute exhaustion instead of showing a silent paywall and localizes dates/prices.
- Release 1.2 adds remaining-minute progress and renewal date.

## Product decisions already agreed
- Free: 20 minutes per month + one-time 10-minute welcome bonus in first month.
- Basic: 400 minutes / 99,000 VND monthly; 999,000 VND yearly.
- Pro: 1,200 minutes / 249,000 VND monthly; 2,490,000 VND yearly.
- Max: 3,000 minutes / 499,000 VND monthly; 4,990,000 VND yearly.
- No automatic charge when Free quota ends.
- These are proposed Vietnam launch prices, not yet configured in App Store Connect.

## What to learn and implement, in priority order

### P0 — Subtitle stability (must fix before launch)
1. Separate mutable ASR partial hypothesis from finalized speech segments.
2. Only update the active line while ASR marks it partial; once final, freeze it and append the next segment.
3. Do not send the entire cumulative transcript to translation on every partial callback. Translate only changed/new segment IDs.
4. Ignore stale async translation responses using segment IDs / generation tokens.
5. Prevent old source words and new translated words from being concatenated into one line.
6. Render stable line replacement / append transitions at a controlled cadence; no flashing italic/style changes.
7. Close PiP when broadcast/audio session ends and show explicit states: Listening, Waiting for speech, No sound detected, Reconnecting, Paused, Minutes exhausted.

### P1 — Readability controls (match the competitor's proven utility)
- Display modes: Both / Original / Translation.
- Alignment: left / center.
- Font size: 12–32.
- Visible lines: 1–5.
- Auto-clear silence: 0–15 seconds.
- User-selected text and background colors.
- Newest line placement and scroll behavior should be consistent.

### P2 — Trust and conversion
- Always show remaining minutes and renewal date for paid users.
- Show clear remaining-minute progress.
- Explain quota exhaustion and next reset date; never silently stop.
- Localize currency, dates, and product labels.
- Restore purchases, manage subscription, and clear privacy explanation.
- Meter audio duration consistently and reconcile quota after interrupted sessions.

### P3 — Differentiation only after P0–P2
- Evaluate offline language packs and on-device recognition/translation for privacy and lower variable costs.
- Consider transcript history and export only if retention and privacy requirements are met.
- Do not add screen OCR / recording / earbuds translation until the core sound translation is stable.

## Open-source assets to evaluate (do not copy wholesale)
- https://github.com/lyapple2008/DoubleSubtitleUseSystemAPI — reference for ReplayKit + Speech + Translation + bilingual PiP architecture.
- https://github.com/Compiler-Inc/Transcriber — possible speech recognition wrapper; assess licensing and integration cost.
- https://github.com/aisultanios/storekit-2-demo-app — StoreKit 2 reference for purchase, entitlements, renewal/cancellation and receipt validation.
- https://github.com/Chedrian07/afm-screen-translator — useful iOS platform constraints, PiP and broadcast-extension architecture; its OCR/screen translation scope is not required for this product.
- https://github.com/senoldogann/Live-Translate — architectural reference for ReplayKit audio + WebSocket + PiP, not a drop-in dependency.

## Non-negotiable acceptance tests
- Rapid speech with overlapping partial ASR callbacks never leaves stale words.
- Finalized line never changes after being committed.
- Translation results arriving out of order cannot overwrite a newer line.
- 24-minute continuous video playback: no cumulative subtitle clutter, flicker, or PiP leak.
- Broadcast stop closes PiP and stops minute metering.
- Minute usage, Free quota, welcome bonus, renewal and restore are reconciled correctly.
- Build and physical-iPhone test required; source-code presence alone is not acceptance.
