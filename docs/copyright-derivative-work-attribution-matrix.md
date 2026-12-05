# Ma trận phân định nguồn kế thừa và phần thay đổi — Premium Live Sub V6.20

Ngày lập: 05/12/2026  
Upstream: `martinfou/live-sub` commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`  
Patch scripts: repo `toihochanyu-maker/premium-live-sub`, commit nghiệm thu `6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4`.

## Cách đọc
- “Nguồn kế thừa” nghĩa là tệp có trong cây iOS upstream được dùng làm nền.
- “Thay đổi” chỉ mô tả những gì patch script trong repository thể hiện đã chỉnh; không khẳng định toàn bộ dòng code trong tệp là sáng tạo mới.
- “Tệp bổ sung” là tệp được patch tạo mới hoặc thay thế nội dung, cần đối chiếu bản diff đầy đủ khi xác định phạm vi quyền.
- Bảng này là chứng cứ kỹ thuật để chủ đơn/đơn vị tư vấn rà soát, không phải kết luận pháp lý về quyền tác giả.

## Ma trận patch và tệp chịu tác động

| Patch | Tệp nguồn bị tác động theo script | Nội dung thay đổi thể hiện trong script |
|---|---|---|
| v2-stability | `LiveSub/Translation/TranslationManager.swift` | Giới hạn thời gian hiển thị subtitle, xử lý cancellation/generation của tác vụ dịch |
| v3-display | `LiveSub/PiP/SubtitleOverlayView.swift`; `LiveSub/PiP/PiPManager.swift`; `project.yml` | Điều chỉnh hiển thị subtitle PiP, kích thước vùng PiP, tên/phiên bản hiển thị |
| v4-settings | `LiveSub/PiP/SubtitleOverlayView.swift`; `LiveSub/Views/ContentView.swift`; `LiveSub/Translation/TranslationManager.swift`; `project.yml` | Bổ sung tùy chọn hiển thị/màu/số dòng và thiết lập liên quan |
| v5-font | `LiveSub/PiP/SubtitleOverlayView.swift`; `LiveSub/Views/ContentView.swift`; `project.yml` | Điều chỉnh cỡ chữ mặc định và giới hạn cỡ chữ |
| v614-asr-rotation | `LiveSub/Speech/SpeechRecognizer.swift` | Quản lý generation phiên ASR, xoay/restart phiên nhận dạng, thêm thông tin chẩn đoán |
| v615-transport | `LiveSubBroadcast/SampleHandler.swift`; `LiveSubBroadcast/AudioSocketClient.swift`; `LiveSub/IPC/AudioSocketServer.swift` | Thử kết nối lại có khoảng nghỉ, ngắt kết nối khi pause, timeout socket |
| v616-bounded-audio | `LiveSub/IPC/AudioSocketServer.swift`; `LiveSub/Speech/SpeechRecognizer.swift` | Giới hạn số công việc audio đang chờ, tránh backlog không giới hạn |
| v617-reduce-work | `LiveSubBroadcast/AudioSocketClient.swift`; `LiveSub/Speech/SpeechRecognizer.swift` | Giảm chi phí đo peak và tránh cập nhật transcript không đổi |
| v618-pip-containment | `LiveSub/PiP/PiPManager.swift` | Quản lý containment child view controller và xử lý lỗi khởi chạy PiP |
| v619-pip-state | `LiveSub/PiP/PiPManager.swift` | Cập nhật trạng thái theo callback PiP đã bắt đầu |
| v620-lifecycle-diagnostics | `LiveSub/App/BackgroundKeepAlive.swift` | Chuyển log và bổ sung chẩn đoán vòng đời audio/foreground |
| v622-stable-segments | `LiveSub/Speech/SpeechRecognizer.swift` | Chọn đoạn transcript mới nhất dựa trên khoảng ngắt giữa các segment |
| v623-quota-core | `LiveSub/Views/UsageLedger.swift` | Tạo/ghi lại lõi ledger thời lượng sử dụng |
| v621-storekit | `LiveSub/Views/ContentView.swift`; `LiveSub/Resources/Info.plist`; tạo thêm `LiveSub/Views/PremiumStore.swift` và cấu hình liên quan | Bổ sung StoreKit 2, định nghĩa sản phẩm đăng ký và giao diện/trạng thái mua |
| v624-audio-meter | `LiveSub/Speech/SpeechRecognizer.swift`; phụ thuộc `UsageLedger`/meter và store | Thêm đường kiểm soát quota có cờ `enforceUsageQuota = false` trong bản preview nghiệm thu |

## Phân biệt phần kế thừa và phần cần mô tả là thay đổi

1. Các tệp upstream nền gồm app lifecycle, PiP, ASR, IPC, broadcast extension, translation, UI và Shared audio utilities. Nguồn gốc phải ghi nhận theo upstream commit cố định.
2. Những thay đổi liệt kê ở bảng chỉ là các chỉnh sửa có thể truy vết từ 15 patch script. Muốn xác định chính xác từng dòng mới/xóa/sửa phải lưu và đối chiếu diff giữa upstream commit và cây sau patch.
3. StoreKit 2, UsageLedger/quota và các màn hình/logic liên quan là những phần thay đổi/bổ sung đáng chú ý theo script; vẫn cần xác định mức độ đóng góp con người và công cụ AI trước khi kê khai tác giả.
4. Các asset, biểu tượng, thư viện hệ thống Apple, nội dung README và thành phần khác phải được xem xét riêng; không mặc nhiên coi là sáng tạo mới của chủ đơn.
5. Việc một patch script được viết trong repository của chủ đơn không tự chứng minh ai là người trực tiếp sáng tạo nội dung script hoặc mọi thay đổi mà script áp dụng.

## Dữ liệu nguồn
- 15 script: `patches/v2-stability.py`, `v3-display.py`, `v4-settings.py`, `v5-font.py`, `v614-asr-rotation.py`, `v615-transport.py`, `v616-bounded-audio.py`, `v617-reduce-work.py`, `v618-pip-containment.py`, `v619-pip-state.py`, `v620-lifecycle-diagnostics.py`, `v622-stable-segments.py`, `v623-quota-core.py`, `v621-storekit.py`, `v624-audio-meter.py`.
- Bản xuất iOS: artifact `legal-v620-quota0-source`, run `47490731673`, SHA-256 `75eb5c14ede64b693151aa4d285b6044e550e213fb4598c7d555ac622049d277`.
- Bản kiểm tra giấy phép: `docs/copyright-license-scope-matrix.md`.

## Trạng thái pháp lý
README upstream có tuyên bố MIT, nhưng phạm vi cấp phép vẫn chưa được xác nhận bằng LICENSE gốc hoặc phản hồi của người duy trì. Bảng này không thay thế việc giữ văn bản giấy phép và thông báo bản quyền phù hợp. Khi kê khai, không nhận quyền đối với phần kế thừa; chỉ mô tả phần thay đổi có chứng cứ và do chủ đơn xác nhận là đóng góp của mình.
