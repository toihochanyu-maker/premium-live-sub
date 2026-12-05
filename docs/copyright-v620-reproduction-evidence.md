# Chứng cứ quy trình tạo mã nguồn V6.20

Commit nghiệm thu: 6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4
Git blob workflow: ccf98ffc90ffb16383f14cf5f0f8b16ff649cece

Bản sao nguyên văn quy trình lịch sử, chỉ dùng đối chiếu; không chạy workflow này. Chưa phải mã nguồn sau biến đổi.

```yaml
name: Build Premium Live Sub V6.20-Logo ASR IPA
on:
  push:
    branches: [dev/v2-skills, feature/storekit-competitive-pricing]
    paths:
      - '.github/workflows/build-v620-logo.yml'
      - 'PremiumLiveSub-AppIcon.png'
      - 'patches/v621-storekit.py'
      - 'patches/v622-stable-segments.py'
      - 'patches/v623-quota-core.py'
      - 'patches/v624-audio-meter.py'
  workflow_dispatch:
permissions:
  contents: read
jobs:
  build:
    runs-on: xcode-27
    strategy:
      fail-fast: false
      matrix:
        quota: ['0', '1']
    timeout-minutes: 25
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.sha }}
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.sha }}
          path: logo-input
      - name: Verify logo input
        run: test -f logo-input/PremiumLiveSub-AppIcon.png
      - name: Fetch upstream MIT source
        run: |
          git init upstream
          git -C upstream fetch --depth 1 https://github.com/martinfou/live-sub.git a0a1af0b124e852150c4e39864d8770e632b2e1d
          git -C upstream checkout --detach FETCH_HEAD
          git -C upstream rev-parse HEAD | tee upstream-sha.txt
      - name: Enable Japanese to Vietnamese
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          from pathlib import Path
          p = Path("LiveSub/Translation/TranslationManager.swift")
          s = p.read_text()
          marker = '        AppLanguage(code: "ja-JP", langCode: "ja", name: "日本語", flag: "🇯🇵"),'
          assert marker in s
          s = s.replace(marker, marker + '\n        AppLanguage(code: "vi-VN", langCode: "vi", name: "Tiếng Việt", flag: "🇻🇳"),')
          s = s.replace('?? "en-US"', '?? "ja-JP"').replace('?? "fr-FR"', '?? "vi-VN"')
          p.write_text(s)
          p = Path("LiveSub/Views/ContentView.swift")
          s = p.read_text().replace('.navigationTitle("LiveSub")', '.navigationTitle("Premium Live Sub")')
          p.write_text(s)
          PY
      - name: Apply V4 stability patch
        working-directory: upstream/ios
        run: python3 ../../patches/v2-stability.py
      - name: Apply V3 display patch
        working-directory: upstream/ios
        run: python3 ../../patches/v3-display.py
      - name: Apply V4 settings patch
        working-directory: upstream/ios
        run: python3 ../../patches/v4-settings.py
      - name: Apply V5 font patch
        working-directory: upstream/ios
        run: python3 ../../patches/v5-font.py
      - name: Mark recovery baseline
        working-directory: upstream/ios
        run: |
          python3 -c 'from pathlib import Path; p=Path("project.yml"); p.write_text(p.read_text().replace("1.4.0", "1.5.13").replace("VERSION: \"5\"", "VERSION: \"26\"").replace("CFBundleVersion: \"5\"", "CFBundleVersion: \"26\""))'
      - name: Apply ASR session rotation
        working-directory: upstream/ios
        run: |
          python3 ../../patches/v614-asr-rotation.py
          python3 -c 'from pathlib import Path; p=Path("project.yml"); p.write_text(p.read_text().replace("1.5.13", "1.5.20").replace("VERSION: \"26\"", "VERSION: \"33\"").replace("CFBundleVersion: \"26\"", "CFBundleVersion: \"33\""))'
      - name: Apply transport recovery
        working-directory: upstream/ios
        run: python3 ../../patches/v615-transport.py
      - name: Apply bounded audio delivery
        working-directory: upstream/ios
        run: python3 ../../patches/v616-bounded-audio.py
      - name: Reduce redundant work
        working-directory: upstream/ios
        run: python3 ../../patches/v617-reduce-work.py
      - name: Correct PiP containment
        working-directory: upstream/ios
        run: python3 ../../patches/v618-pip-containment.py
      - name: Track confirmed PiP start
        working-directory: upstream/ios
        run: python3 ../../patches/v619-pip-state.py
      - name: Instrument audio lifecycle
        working-directory: upstream/ios
        run: python3 ../../patches/v620-lifecycle-diagnostics.py
      - name: Stabilize finalized subtitle segments
        working-directory: upstream/ios
        run: python3 ../../patches/v622-stable-segments.py
      - name: Add StoreKit 2 subscriptions
        env:
          PREMIUM_QUOTA_QA: ${{ matrix.quota }}
        working-directory: upstream/ios
        run: |
          python3 ../../patches/v623-quota-core.py
          python3 ../../patches/v621-storekit.py
          python3 ../../patches/v624-audio-meter.py
      - name: Apply approved app icon only
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          import json, pathlib, shutil
          p = pathlib.Path("LiveSub/Assets.xcassets/AppIcon.appiconset")
          p.mkdir(parents=True, exist_ok=True)
          shutil.copyfile("../../logo-input/PremiumLiveSub-AppIcon.png", p/"AppIcon.png")
          (p/"Contents.json").write_text(json.dumps({"images":[{"filename":"AppIcon.png","idiom":"universal","platform":"ios","size":"1024x1024"}],"info":{"author":"xcode","version":1}}))
          project = pathlib.Path("project.yml")
          config = project.read_text()
          needle = "        INFOPLIST_FILE: LiveSub/Resources/Info.plist"
          assert needle in config
          project.write_text(config.replace(needle, needle + "\n        ASSETCATALOG_COMPILER_APPICON_NAME: AppIcon"))
          PY
      - name: Verify App Store toolchain
        run: |
          xcodebuild -version
          xcodebuild -showsdks | grep -E 'iOS 27|iOS 26'
      - name: Install XcodeGen
        run: brew install xcodegen
      - name: Remove inherited signing team from unsigned project
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          from pathlib import Path
          import re
          p = Path("project.yml")
          s = p.read_text()
          s = re.sub(r"(?m)^ *DEVELOPMENT_TEAM:.*\n", "", s)
          assert "DEVELOPMENT_TEAM:" not in s
          p.write_text(s)
          PY
      - name: Audit inherited identity references
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          from pathlib import Path
          import json
          findings = []
          for p in Path(".").rglob("*"):
              if p.suffix not in {".swift", ".plist", ".entitlements", ".yml"} or not p.is_file(): continue
              for n, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                  if "com.martinfournier" in line:
                      findings.append({"file": str(p), "line": n, "reference": line.strip()})
          Path("../../identity-source-audit.json").write_text(json.dumps(findings, indent=2))
          PY
      - name: Migrate identity in QA only
        if: matrix.quota == '1'
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          from pathlib import Path
          for p in Path(".").rglob("*"):
              if not p.is_file() or p.suffix not in {".swift", ".plist", ".entitlements", ".yml"}: continue
              s = p.read_text()
              t = s.replace("com.martinfournier.livesub", "com.premiumlivesub.app").replace("com.martinfournier", "com.premiumlivesub")
              if t != s: p.write_text(t)
          assert "PRODUCT_BUNDLE_IDENTIFIER: com.premiumlivesub.app" in Path("project.yml").read_text()
          PY
      - name: Declare verified app-local preferences
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          import plistlib
          from pathlib import Path
          p = Path("LiveSub/Resources/PrivacyInfo.xcprivacy")
          p.parent.mkdir(parents=True, exist_ok=True)
          data = plistlib.loads(p.read_bytes()) if p.exists() else {}
          entries = data.setdefault("NSPrivacyAccessedAPITypes", [])
          category = "NSPrivacyAccessedAPICategoryUserDefaults"
          entry = next((e for e in entries if e["NSPrivacyAccessedAPIType"] == category), None)
          if entry is None:
              entries.append({"NSPrivacyAccessedAPIType": category, "NSPrivacyAccessedAPITypeReasons": ["CA92.1"]})
          elif "CA92.1" not in entry["NSPrivacyAccessedAPITypeReasons"]:
              entry["NSPrivacyAccessedAPITypeReasons"].append("CA92.1")
          p.write_bytes(plistlib.dumps(data))
          PY
      - name: Preserve camera permission in generated project
        working-directory: upstream/ios
        run: |
          python3 - <<'PY'
          from pathlib import Path
          p = Path("project.yml")
          s = p.read_text()
          anchor = "        NSSpeechRecognitionUsageDescription:"
          assert s.count(anchor) == 1
          if "NSCameraUsageDescription:" not in s:
              s = s.replace(anchor, '        NSCameraUsageDescription: "Premium Live Sub sử dụng camera để chụp ảnh cần dịch."\n' + anchor, 1)
          if not any(key + ":" in s for key in ("UILaunchScreen", "UILaunchStoryboardName", "UILaunchStoryboards", "UILaunchScreens")):
              s = s.replace(anchor, "        UILaunchScreen: {}\n" + anchor, 1)
          p.write_text(s)
          PY
      - name: Generate project
        working-directory: upstream/ios
        run: |
          sed -i '' 's/CFBundleDisplayName: "LiveSub"/CFBundleDisplayName: "Premium Live Sub"/' project.yml
          xcodegen generate
      - name: Verify QA switches before build
        env:
          PREMIUM_QUOTA_QA: ${{ matrix.quota }}
        run: |
          python3 - <<'PY'
          import os
          from pathlib import Path
          qa = os.environ["PREMIUM_QUOTA_QA"] == "1"
          root = Path("upstream/ios/LiveSub")
          speech = (root / "Speech/SpeechRecognizer.swift").read_text()
          plans = (root / "Views/PremiumPlansView.swift").read_text()
          assert ("private let enforceUsageQuota = true" in speech) == qa
          assert ("private let enforceUsageQuota = false" in speech) == (not qa)
          assert (".disabled(true)" in plans) == (not qa)
          print("QA switches verified:", qa)
          PY
      - name: Build unsigned device app
        working-directory: upstream/ios
        run: |
          xcodebuild -project LiveSub.xcodeproj -scheme LiveSub -configuration Release -sdk iphoneos -destination 'generic/platform=iOS' -derivedDataPath build CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO IPHONEOS_DEPLOYMENT_TARGET=18.0 build
      - name: Collect privacy audit evidence
        run: |
          python3 - <<'PY'
          import pathlib, re, plistlib, json
          root = pathlib.Path("upstream/ios")
          report = {"scope": "static evidence only; not a privacy certification", "matches": [], "manifests": []}
          pattern = re.compile(r"URLSession|https?://|SFSpeechRecognizer|requiresOnDeviceRecognition|UserDefaults|@AppStorage|AVAudioEngine|RPBroadcast|Keychain|NSLog|Logger")
          for p in sorted(root.rglob("*.swift")):
              if "build" in p.parts: continue
              for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                  hits = sorted(set(pattern.findall(line)))
                  if hits: report["matches"].append({"file": str(p.relative_to(root)), "line": i, "signals": hits})
          for p in sorted(root.rglob("PrivacyInfo.xcprivacy")):
              try:
                  with p.open("rb") as f: data = plistlib.load(f)
                  report["manifests"].append({"file": str(p.relative_to(root)), "keys": sorted(data)})
              except Exception: report["manifests"].append({"file": str(p.relative_to(root)), "invalid": True})
          bundle = root / "build/Build/Products/Release-iphoneos/LiveSub.app"
          manifest = bundle / "PrivacyInfo.xcprivacy"
          if not manifest.is_file():
              raise SystemExit("Missing app-root PrivacyInfo.xcprivacy")
          data = plistlib.loads(manifest.read_bytes())
          if not any(e.get("NSPrivacyAccessedAPIType") == "NSPrivacyAccessedAPICategoryUserDefaults" and "CA92.1" in e.get("NSPrivacyAccessedAPITypeReasons", []) for e in data.get("NSPrivacyAccessedAPITypes", [])):
              raise SystemExit("Missing verified app-local UserDefaults reason CA92.1")
          report["bundled_manifests"] = []
          for p in sorted(bundle.rglob("PrivacyInfo.xcprivacy")):
              with p.open("rb") as f: data = plistlib.load(f)
              report["bundled_manifests"].append({"file": str(p.relative_to(bundle)), "keys": sorted(data), "required_reasons": data.get("NSPrivacyAccessedAPITypes", [])})
          categories = {"UserDefaults": r"\bUserDefaults\b|@AppStorage", "SystemBootTime": r"systemUptime|mach_absolute_time", "DiskSpace": r"volumeAvailableCapacity|systemFreeSize|statfs", "FileTimestamp": r"creationDate|modificationDate|contentModificationDate", "ActiveKeyboards": r"activeInputModes"}
          report["required_reason_candidates"] = []
          for p in sorted(root.rglob("*.swift")):
              if "build" in p.parts: continue
              for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                  for category, regex in categories.items():
                      if re.search(regex, line):
                          report["required_reason_candidates"].append({"file": str(p.relative_to(root)), "line": i, "category": category})
          approved = {"FileTimestamp": {"DDA9.1","C617.1","3B52.1","0A2A.1"}, "SystemBootTime": {"35F9.1","8FFB.1","3D61.1"}, "DiskSpace": {"85F4.1","E174.1","7D9E.1","B728.1"}, "ActiveKeyboards": {"3EC4.1","54BD.1"}, "UserDefaults": {"CA92.1","1C8F.1","C56D.1","AC6B.1"}}
          report["reason_code_review"] = []
          for manifest in report["bundled_manifests"]:
              for entry in manifest["required_reasons"]:
                  category = entry.get("NSPrivacyAccessedAPIType", "").removeprefix("NSPrivacyAccessedAPICategory")
                  reasons = entry.get("NSPrivacyAccessedAPITypeReasons", [])
                  if category not in approved or not reasons or any(r not in approved[category] for r in reasons):
                      report["reason_code_review"].append({"file": manifest["file"], "category": category, "reasons": reasons})
          declared = set()
          for manifest in report["bundled_manifests"]:
              for entry in manifest["required_reasons"]:
                  if entry.get("NSPrivacyAccessedAPITypeReasons"):
                      declared.add(entry.get("NSPrivacyAccessedAPIType", ""))
          report["missing_reason_candidates"] = sorted({x["category"] for x in report["required_reason_candidates"] if "NSPrivacyAccessedAPICategory" + x["category"] not in declared})
          report["required_reason_review"] = "Verify each executable and extension separately against Apple documentation."
          pathlib.Path("privacy-audit.json").write_text(json.dumps(report, indent=2))
          import os
          with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
              f.write("## Privacy audit (static evidence only)\n\n")
              f.write(f"- Source signals: {len(report['matches'])}\n- Bundled manifests: {len(report['bundled_manifests'])}\n")
              for category in categories:
                  count = sum(x["category"] == category for x in report["required_reason_candidates"])
                  f.write(f"- Required reason candidate {category}: {count} occurrences\n")
              for manifest in report["bundled_manifests"]:
                  f.write(f"- Manifest: {manifest['file']}\n")
              for finding in report["reason_code_review"]:
                  f.write(f"- REVIEW: reason code in {finding['file']} / {finding['category']}\n")
              for category in report["missing_reason_candidates"]:
                  f.write(f"- REVIEW: candidate category without bundled declaration: {category}\n")
              if not report["bundled_manifests"]:
                  f.write("**Manual review required: no bundled privacy manifests found.**\n")
          PY
      - name: Report packaged app identity
        env:
          PREMIUM_QUOTA_QA: ${{ matrix.quota }}
        run: |
          python3 - <<'PY'
          import plistlib, pathlib, json, os
          root = pathlib.Path("upstream/ios/build/Build/Products/Release-iphoneos/LiveSub.app")
          with (root / "Info.plist").open("rb") as f:
              app_info = plistlib.load(f)
          assert app_info.get("NSCameraUsageDescription", "").strip(), "Packaged app missing camera usage description"
          assert any(key in app_info for key in ("UILaunchScreen", "UILaunchStoryboardName", "UILaunchStoryboards", "UILaunchScreens")), "Packaged app missing launch screen configuration"
          paths = [root / "Info.plist", *sorted(root.glob("PlugIns/*.appex/Info.plist"))]
          identities = []
          for p in paths:
              with p.open("rb") as f: d = plistlib.load(f)
              identities.append({"path": str(p.relative_to(root)), "bundle_id": d["CFBundleIdentifier"], "version": d.get("CFBundleShortVersionString"), "build": d.get("CFBundleVersion")})
          if os.environ["PREMIUM_QUOTA_QA"] == "1":
              assert identities[0]["bundle_id"] == "com.premiumlivesub.app", identities
              assert len(identities) == 2, identities
              assert identities[1]["bundle_id"] == "com.premiumlivesub.app.LiveSubBroadcast", identities
          pathlib.Path("identity-audit.json").write_text(json.dumps(identities, indent=2))
          with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
              f.write("\n## Packaged identity (unsigned)\n")
              for item in identities:
                  f.write("- " + item["path"] + ": " + item["bundle_id"] + "\n")
          PY
      - name: Package IPA
        run: |
          mkdir -p Payload
          cp -R upstream/ios/build/Build/Products/Release-iphoneos/LiveSub.app Payload/
          test -d Payload/LiveSub.app/PlugIns/LiveSubBroadcast.appex
          zip -qry PremiumLiveSub-V6.20-Logo.ipa Payload
          unzip -t PremiumLiveSub-V6.20-Logo.ipa
          if [ -f upstream/LICENSE ]; then cp upstream/LICENSE LICENSE-upstream; else cp upstream/README.md LICENSE-upstream; fi
      - uses: actions/upload-artifact@v4
        with:
          name: PremiumLiveSub-V6.20-Logo-unsigned-quota-${{ matrix.quota }}
          path: |
            PremiumLiveSub-V6.20-Logo.ipa
            upstream-sha.txt
            LICENSE-upstream
            privacy-audit.json
            identity-audit.json
            identity-source-audit.json
          if-no-files-found: error

```
