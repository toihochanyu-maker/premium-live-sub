# Nghiệm thu phụ đề liên tục trên iPhone

Giữ nguyên patch v622-stable-segments: cập nhật partial, chọn cụm mới sau khoảng nghỉ >= 0.7 giây. Không thay đổi engine trong lượt này.

## Kịch bản 24 phút
- 0–6 phút: hội thoại tiếng Trung liên tục, có câu ngắn và dài.
- 6–12 phút: livestream có nhạc nền và khoảng nghỉ.
- 12–18 phút: câu dài không ngắt, kiểm tra chữ mới không bị che bởi chữ cũ.
- 18–24 phút: chuyển nền/PiP, tạm dừng rồi tiếp tục.

Ghi thời điểm câu nói, chữ nguồn xuất hiện, chữ dịch xuất hiện, số lần chữ cũ che chữ mới, số lần treo và mất PiP. Không ghi nội dung riêng tư. Đạt khi không treo, không mất PiP ngoài thao tác chủ động, không có chữ cũ che chữ mới. So sánh độ trễ với bản 24 phút cũ trên cùng thiết bị và cùng nội dung; chưa có số đo chuẩn nên không tự đặt kết quả.

## Tham khảo README (không sao chép mã)
- https://github.com/zch6a/livesub : local agreement, bounded buffer.
- https://github.com/CHAOJICHENG5/livesub : committed text and rolling lines.
- https://github.com/lujcmss/LiveSub : configurable dwell and dual-language display; macOS only.

Các cơ chế trên là mô tả của tác giả, chưa được nghiệm thu trên iOS. Chỉ áp dụng thay đổi sau khi có lỗi tái hiện và so sánh với baseline.
