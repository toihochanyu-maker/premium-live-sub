# Bảng rà soát phạm vi giấy phép — LiveSub upstream

Ngày kiểm tra: 05/12/2026  
Nguồn cố định: `martinfou/live-sub` commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`.

## Kết quả truy xuất trực tiếp

| Kiểm tra | Kết quả | Ý nghĩa |
|---|---|---|
| README dự án | Có câu tuyên bố MIT ở phần License | Là tuyên bố của README, chưa thay thế văn bản LICENSE cấp gốc |
| Metadata GitHub `license` | `null` | API không nhận diện được giấy phép cấp repository |
| LICENSE/COPYING/NOTICE ở root | Không có tại commit đã chốt | Chưa có bản văn MIT cấp gốc để lưu kèm |
| LICENSE lồng trong thư mục skill BMAD | Có 2 đường dẫn, cùng blob SHA `28474a71f98c339405528c08f881388190286a0c` | Chỉ ghi Copyright (c) 2026 BMAD; phạm vi skill, không phải bằng chứng cho toàn ứng dụng |
| Header bản quyền/giấy phép trong 13 tệp Swift | Không tìm thấy trong 15 dòng đầu mỗi tệp | Không thấy header riêng ở vị trí đã rà soát; không kết luận quyền sở hữu |
| `ios/project.yml` | Khai báo 2 target iOS và nguồn Shared; không khai báo dependency package bên ngoài | Chưa thay thế việc rà soát thư viện nhúng, asset, SDK và mã bên thứ ba |

## Yêu cầu đang chờ

GitHub issue [#1 — Clarification of MIT License and Copyright Notice for iOS Source](https://github.com/martinfou/live-sub/issues/1) được mở ngày 05/12/2026 để hỏi:
1. MIT có bao phủ mã iOS không?
2. Có cho phép phân phối thương mại bản sửa đổi không?
3. Phải giữ thông báo bản quyền và văn bản giấy phép nào?
4. Thành phần/thư viện/asset bên thứ ba nào bị loại trừ?

Tại thời điểm kiểm tra, issue vẫn mở và không có bình luận phản hồi. Không suy diễn việc không trả lời là đồng ý.

## Hướng xử lý hồ sơ

- Tạm mô tả LiveSub là mã nguồn nền/được README tuyên bố MIT, đang chờ xác minh phạm vi và văn bản giấy phép gốc.
- Không ghi rằng toàn bộ LiveSub chắc chắn được cấp phép MIT chỉ dựa trên README.
- Không nhận quyền tác giả đối với mã nguồn, tên, logo hoặc thành phần thuộc chủ thể khác.
- Hồ sơ quyền tác giả Premium Live Sub cần phân định phần đóng góp mới do chủ đơn trực tiếp tạo ra, phần sửa đổi, phần kế thừa và thành phần bên thứ ba.
- Cần rà soát SBOM/dependency và asset trước khi kết luận đầy đủ về nghĩa vụ thông báo giấy phép.

## Giới hạn

Đây là rà soát cấu trúc repository và một phần mã nguồn iOS tại commit cố định; không phải ý kiến pháp lý, không phải xác nhận của tác giả upstream, và không chứng minh toàn bộ thành phần có thể phân phối thương mại.
