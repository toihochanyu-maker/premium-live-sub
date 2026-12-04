---
name: subtitle-stability
description: Fix flicker, stale translations and unstable live captions.
---

# subtitle-stability

Keep last successful translated sentence until replacement or configured expiry (3–15s, default 8). Separate source and target. Debounce partial recognition; use sequence IDs and cancel stale requests. Update UI on main actor. Test delayed, failed, duplicate and out-of-order responses; verify YouTube on real device.
