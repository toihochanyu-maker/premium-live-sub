# Manifest kiểm tra mã nguồn V6.20 quota-0

Nguồn artifact: GitHub Actions run `47490731673`  
Artifact: `legal-v620-quota0-source`  
Archive SHA-256: `75eb5c14ede64b693151aa4d285b6044e550e213fb4598c7d555ac622049d277`  
Upstream commit: `a0a1af0b124e852150c4e39864d8770e632b2e1d`  
Build recipe commit: `645a7d363149b381fd9932e476713b26003c4de5`

## Kiểm tra cấu trúc
- 30 mục trong ZIP.
- 17 tệp Swift.
- Bao gồm 2 target (ứng dụng iOS và Broadcast Extension), Shared Swift, cấu hình, README, privacy manifest và app icon.
- Không có thư mục Android trong artifact này; đây là gói mã nguồn iOS được tái tạo, không phải toàn bộ repository đa nền tảng.

## Hash từng tệp
| Đường dẫn | Byte | SHA-256 |
|---|---:|---|
| upstream-sha.txt | 41 | 9087132e0dc696600c15067279f4349d2e6075963d72565659c594c1939be13d |
| upstream/README.md | 12429 | e778d6a7ebaca3651c84936c8abc3287ceadf4ae27b47b6e3c1d6363fe2bcfda |
| upstream/ios/LiveSub.xcodeproj/project.pbxproj | 22399 | 7e38109880f2b4d4d047d5694eb7bbd2932f17673dcd3384111e40ae6e0e042a |
| upstream/ios/LiveSub.xcodeproj/project.xcworkspace/contents.xcworkspacedata | 135 | 7f3b00b5c3fdb45242d7b87e1e5c4e25d1fa8129a16c94295ecc4e8ea2235c5f |
| upstream/ios/LiveSub/App/BackgroundKeepAlive.swift | 3710 | 71162b91fd3064ebdef81a8b7e4254c5ed5d62c6ee0f01304df8918fde960534 |
| upstream/ios/LiveSub/App/LiveSubApp.swift | 2732 | 3800f9e3886195c6e8c822282bb0ca9647d2ae1f631928dc0773692ec36be7cd |
| upstream/ios/LiveSub/Assets.xcassets/AppIcon.appiconset/AppIcon.png | 916452 | 36137771b7d1e69c9c24f5b5633f9a947e4a361cf0fcec665c040d23682a84c3 |
| upstream/ios/LiveSub/Assets.xcassets/AppIcon.appiconset/Contents.json | 146 | 1b2cc6b6e1ad340faeaae5f07d292eb20c7a22c9995ac8795ea6aa604efa491d |
| upstream/ios/LiveSub/IPC/AudioSocketServer.swift | 6203 | d0bd9261ef773c69d6096aac29412c26fbc7f275ce647da59c45c6b647d2fea2 |
| upstream/ios/LiveSub/LiveSub.entitlements | 181 | 97704a8960b4facceef54397a08fb5d0a456247c3627359215aa2a27df22656c |
| upstream/ios/LiveSub/PiP/PiPManager.swift | 3673 | 66fe44248668922fa303d487e9d475621540799ac59923bdf8c896f288c3e169 |
| upstream/ios/LiveSub/PiP/SubtitleOverlayView.swift | 5229 | d62a06766092f9e50e2ea5b3072e3e37f6a66734f93de333d98a1e57a9f503a3 |
| upstream/ios/LiveSub/Resources/Info.plist | 1267 | 5e0fbaa4a77ed1b8127fa3a1cbb901f0cc60aca46053536034d9c13db3c92145 |
| upstream/ios/LiveSub/Resources/PrivacyInfo.xcprivacy | 461 | dc8d7e1f9a7da7f3381f30746b59206ee62ce225b69fe3bcbb66234f8459be35 |
| upstream/ios/LiveSub/Speech/SpeechRecognizer.swift | 11165 | afbdc9018a577dcccd323bf162b75a81b6080b45d25791e88ce0061516cd9394 |
| upstream/ios/LiveSub/Translation/TranslationManager.swift | 13556 | 0afb67cf106f649d486c2b928e63049ac79e90c674cc41683277e8a43b2df5b5 |
| upstream/ios/LiveSub/Views/BroadcastPickerRepresentable.swift | 1273 | 8f959806e6c9f6f3b0a960f571c22ac9177b7b012df822c4642b2cce9453c7c6 |
| upstream/ios/LiveSub/Views/ContentView.swift | 20955 | c92b5e9118c26a76687236050cfe8c26a35bc1645feb0ca71a34f2b9203bd7e0 |
| upstream/ios/LiveSub/Views/PremiumPlansView.swift | 4012 | 8f9b611ecf75a2e0e9894b99b350e9e29a861e19441474e29f9219204660b19c |
| upstream/ios/LiveSub/Views/PremiumStore.swift | 4562 | e3adc3aabe6f42204413c9937dc63c2f5d99fa538d03071341f7b9b80d81a746 |
| upstream/ios/LiveSub/Views/PremiumTextTools.swift | 10620 | 625893f76f4529dc0475ba21e9fe8d60d4c26bd8f2203d0128d0401c8674d834 |
| upstream/ios/LiveSub/Views/UsageLedger.swift | 4571 | 8d5850cd868d60cffe185221ffb7f2ad0c7eb27523b4493d257996d82d6abeca |
| upstream/ios/LiveSubBroadcast/AudioSocketClient.swift | 8949 | fc69f89613c2df985faf052f55fb67a05640552e94d46e12f66c8f2e7e868c7d |
| upstream/ios/LiveSubBroadcast/Info.plist | 1090 | 0d789538ee32786f7f14f647bf99e1f3abd083b9f9199a845117ad2852d1f546 |
| upstream/ios/LiveSubBroadcast/LiveSubBroadcast.entitlements | 181 | 97704a8960b4facceef54397a08fb5d0a456247c3627359215aa2a27df22656c |
| upstream/ios/LiveSubBroadcast/SampleHandler.swift | 2081 | 2ffafa99f5d782f591af03dcd8ffca658d2b56858e060728c96c2cb1ddca7033 |
| upstream/ios/README.md | 3306 | 7f78324de944e3bb773f49ad8ae26424bd11032e874518a89284c1ca5344a3ae |
| upstream/ios/Shared/AudioPCMUtils.swift | 2099 | 6ab3a47228eedadb912f4417eb9d6da0ae2590a3d21c86151eb6b292f4043fc7 |
| upstream/ios/Shared/AudioSocketConstants.swift | 348 | 5da4f09f9e9064a80146ed54c742b4a5432921aebbf3312fa0dd8e973231ce05 |
| upstream/ios/project.yml | 2178 | 236343510fec76057708bc35fbb7551a543014fb17b6a4fa7d8d6c76debc5de6 |

## Giới hạn pháp lý
Manifest chứng minh định danh và tính toàn vẹn của artifact đã kiểm tra; không chứng minh quyền tác giả hoặc quyền phân phối. Gói này chỉ là cây iOS; không phải toàn bộ source repository đa nền tảng.
