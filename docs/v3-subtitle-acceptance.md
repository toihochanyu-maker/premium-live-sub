# V3 subtitle acceptance

V2 runs on iPhone but stale captions obscure new translations. Prioritize latest valid caption replacing old content, idle-only clearing, reject stale asynchronous completions and preserve matched source/target segments. Inspect TranslationManager and SubtitleOverlayView; upstream PiP preferred size 360x90 and 2/1 line limits can clip long text. Test long sentences and rapid speech on iPhone.

## Reference UI requirements
- Display: both / original / translation.
- Layout: block / paired phrase (only aligned source and translation).
- Independent source and translation colors, font family and size, left/center alignment, maximum lines, optional idle auto-clear, live preview, Vietnamese UI.
- Speaker colors only when reliable speaker identification exists; read translation only in microphone mode initially. Defer these until core caption acceptance.
- Version 1.2.0 build 3; preserve V1/main and existing bundle identifiers for signing compatibility.

## Release gates
Test latest-wins, out-of-order responses, long text, silence, settings persistence, PiP rendering, actual Vietnamese translation and KSign device installation. No paid services or store publication. Do not claim build or device acceptance before verification.

Reference upstream: https://github.com/martinfou/live-sub (pinned source a0a1af0b124e852150c4e39864d8770e632b2e1d). User screenshots are functional inspiration, not assets to copy.
