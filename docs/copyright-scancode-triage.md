# Đối chiếu ScanCode và IPA nghiệm thu

Nguồn: artifact 15917661636 và 15916842339, đọc trực tiếp ZIP ngày 05/12/2026. approved.json: 180 mục, 2 có biểu thức giấy phép, 0 mục báo scan_errors. upstream.json: 4857 mục, 31 có biểu thức, 0 mục báo scan_errors.

- approved/docs/competitor-release-reference.md: PolyForm Noncommercial 1.0.0; approved/docs/voiceping-engine-selection.md: Apache 2.0. Đây là phát hiện trong tài liệu, không chứng minh mã đối thủ được tích hợp.
- upstream/app/build.gradle.kts: LGPL 2.1; gradlew và gradlew.bat: Apache 2.0. Các phát hiện còn lại nằm ở README và thư mục agent/.agents skills. Không suy diễn các thành phần này có trong iOS.
- IPA chứa Payload/LiveSub.app, executable LiveSub, extension LiveSubBroadcast, Assets.car, icon, plist và PrivacyInfo.xcprivacy. Không thấy đường dẫn LICENSE/NOTICE/README/BMAD trong IPA. Không chứng minh executable không chứa mã bên thứ ba hoặc không có attribution trong UI.
- Tệp LICENSE-upstream nằm ngoài IPA trong ZIP build; bắt đầu bằng tiêu đề README LiveSub, không phải văn bản MIT đầy đủ. Cần xác minh thông báo quyền tác giả chính xác.
- Kết quả ScanCode là quét cây nguồn, không phải chứng nhận pháp lý hay quét toàn bộ generated source. Cần đối chiếu nguồn sau patch, phạm vi quyền và thông báo phân phối trước khi phát hành. Không thay đổi sản phẩm, không build lại.
