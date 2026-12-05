# Danh mục thành phần và rà soát phụ thuộc — upstream iOS

Ngày kiểm tra: 05/12/2026  
Upstream cố định: `martinfou/live-sub` commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`.

## 1. Phạm vi cây iOS đã truy xuất

- Tổng 21 tệp trong thư mục `ios/`.
- 13 tệp Swift.
- 8 tệp cấu hình/tài liệu (project.pbxproj, workspace metadata, entitlements, Info.plist, README, project.yml).
- Không tìm thấy file asset hình/font có phần mở rộng PNG/JPG/PDF/TTF/OTF/JSON trong cây `ios/` tại commit này theo lần quét Git tree. Icon xuất hiện trong artifact V6.20 là asset được workflow hồ sơ bổ sung/đưa vào cây xuất; không được mặc nhiên quy là asset gốc upstream.

## 2. Các module import trong 13 tệp Swift

`AVFoundation`, `AVKit`, `Combine`, `CoreMedia`, `Foundation`, `ReplayKit`, `Speech`, `SwiftUI`, `Translation`, `UIKit`, `os`.

Đây là các framework/module nền tảng Apple được import trực tiếp trong source iOS được rà soát. Trong `ios/project.yml` không thấy khai báo dependency qua Swift Package Manager, CocoaPods hoặc Carthage. Không thấy các file `Package.swift`, `Package.resolved`, `Podfile` hay `Cartfile` trong cây repository tại commit đã khóa.

## 3. Giới hạn kết luận

- Kết quả trên chỉ mô tả import và cấu hình nhìn thấy trong cây repository; không chứng minh toàn bộ dependency transitively hoặc binary SDK đều không có.
- Cần kiểm tra project build thực tế, binary frameworks, asset được thêm bởi workflow và các dịch vụ bên ngoài trước khi kết luận SBOM hoàn chỉnh.
- Các framework Apple chịu điều khoản nền tảng/SDK của Apple; không phải thành phần thuộc MIT của LiveSub.
- README upstream tuyên bố MIT ở cấp dự án, nhưng chưa tìm thấy LICENSE cấp root tại commit đã khóa. LICENSE lồng trong thư mục BMAD skill chỉ áp dụng cho skill đó, không chứng minh giấy phép cho toàn bộ ứng dụng.
- Chưa xác minh các asset/icon và mọi nội dung trong artifact sau biến đổi có nguồn/giấy phép gì. Chủ đơn cần kiểm tra trước khi ký cam đoan về quyền sử dụng.

## 4. Kết luận sử dụng cho hồ sơ

Có thể mô tả rằng cây iOS upstream đã rà soát sử dụng các framework Apple được liệt kê và không khai báo package manager dependency trong project.yml. Không được viết “không có thành phần bên thứ ba” như một kết luận tuyệt đối. Cần ghi nhận riêng asset do workflow hoặc nhóm phát triển thêm và kiểm tra nguồn gốc của chúng.

Không thay đổi mã nguồn sản phẩm hoặc nhánh nghiệm thu; đây chỉ là tài liệu kiểm kê phục vụ hồ sơ.
