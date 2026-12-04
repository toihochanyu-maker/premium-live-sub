---
name: localization-release
description: Localize Premium Live Sub without changing translation language selection or breaking builds.
---
# Workflow
1. Inspect actual cumulative Swift source and extract user-facing strings. Never translate identifiers, language codes or product IDs.
2. Use native String Catalog or Localizable.strings, with English fallback and Vietnamese first.
3. Validate key parity, placeholders, UTF-8 and duplicate keys; run plutil -lint on strings files on macOS.
4. Verify resources are included in the app bundle, not just committed.
5. Check Vietnamese text on narrow iPhone layouts and accessibility sizes.
6. Preserve the existing app icon until the owner-selected original asset is available.
7. Build unsigned IPA, inspect bundle metadata and resources, and distinguish build success from device acceptance.
8. Keep purchases disabled until sandbox verification and owner approval.

References: https://github.com/SwiftGen/SwiftGen (optional tooling, inspect license and compatibility before adoption); https://developer.apple.com/documentation/xcode/localizing-and-varying-text-with-a-string-catalog
