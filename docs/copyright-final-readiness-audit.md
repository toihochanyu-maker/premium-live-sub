# Rà soát kỹ thuật trước khi nộp — 05/12/2026

## Phạm vi kiểm tra
- Mẫu 03 PDF dự thảo, trang 14–18.
- Phụ lục AI PDF dự thảo, trang 63–64.
- Artifact `legal-v620-quota0-source.zip`, workflow run 47490731673, commit hồ sơ 645a7d363149b381fd9932e476713b26003c4de5.
- Upstream `martinfou/live-sub` tại commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`.

## Phát hiện quan trọng

1. **Mẫu 03 vẫn là bản dự thảo, chưa thể ký/nộp.** Các ô chọn tư cách đăng ký, tác giả/chủ sở hữu, cơ sở phát sinh quyền, tình trạng công bố và cam đoan cần được chủ đơn xác nhận. Mục tác phẩm phái sinh yêu cầu khai tác phẩm gốc, tác giả gốc, chủ sở hữu quyền tác giả gốc và thông tin liên quan; bản dự thảo đang ghi LiveSub và để phần thông tin pháp lý cần xác minh.
2. **Phụ lục AI chưa hoàn chỉnh.** Bản hiện tại mới ghi ChatGPT và OpenAI Codex hỗ trợ phân tích/gợi ý/tạo mã; cần mô tả rõ công đoạn, loại hỗ trợ, phần con người tự quyết định, phần AI tạo/gợi ý, và ví dụ câu lệnh thực tế. Không được ký cam đoan chung khi phần phân định này chưa được chủ đơn kiểm tra.
3. **MIT: hiện chưa xác minh được tệp giấy phép đầy đủ.** Tại upstream commit nêu trên, README có badge MIT và câu “This project is licensed under the MIT License”, nhưng GitHub repository metadata trả `license: null`; các đường dẫn `LICENSE`, `COPYING`, `NOTICE` tại đúng commit đều trả 404. Artifact build có `LICENSE-upstream` nhưng nội dung được workflow tạo bằng cách sao chép README khi không tồn tại `upstream/LICENSE`; vì vậy nó KHÔNG phải văn bản MIT đầy đủ và KHÔNG phải thông báo bản quyền chính thức. Cần xin/thu thập văn bản cấp phép và xác minh người nắm quyền/đối tượng được cấp phép trước khi kết luận quyền sử dụng.
4. **Phạm vi mã nguồn xuất:** ZIP có 30 mục, trong đó 17 tệp Swift, cấu hình iOS, asset và README. Đây là bản tái tạo cây iOS từ workflow, không phải toàn bộ repository upstream đa nền tảng và cũng không phải bản dump toàn bộ nội dung IPA. Không mô tả nó là toàn bộ mã nguồn hoàn chỉnh của mọi nền tảng.
5. **Bản sao ứng dụng:** IPA là bản biên dịch nghiệm thu, bổ trợ chứng cứ nhưng không thay thế mã nguồn nộp theo yêu cầu hồ sơ.
6. **Tính toàn vẹn:** SHA-256 của artifact mã nguồn được đối chiếu với GitHub Actions digest thành công theo log tải xuống. Đây chỉ chứng minh tính toàn vẹn tệp, không chứng minh quyền tác giả hay tính hợp pháp của mọi thành phần.

## Kết luận trạng thái
- Có thể tiếp tục hoàn thiện tài liệu và chuẩn bị hồ sơ.
- Chưa đủ căn cứ đánh dấu hồ sơ pháp lý hoàn chỉnh hoặc khẳng định giấy phép MIT đã được chứng minh đầy đủ.
- Không thay đổi mã nguồn ứng dụng, không build lại, không sửa nhánh nghiệm thu.
- Chỉ chủ đơn mới xác nhận được tư cách tác giả/chủ sở hữu, nguồn gốc đóng góp sáng tạo, tính chính xác của cam đoan và ký hồ sơ.


## Bổ sung rà soát LICENSE lồng trong repository (05/12/2026)
- Git tree tại upstream commit có hai đường dẫn LICENSE: `.agents/skills/bmad-story-automator/LICENSE` và `agent/skills/bmad-story-automator/LICENSE`; cả hai có cùng Git blob SHA `28474a71f98c339405528c08f881388190286a0c`.
- Nội dung ghi `Copyright (c) 2026 BMAD` và cấp phép MIT cho phần mềm/tài liệu đi kèm skill `bmad-story-automator`. Không có căn cứ để coi LICENSE lồng này là giấy phép MIT cho toàn bộ LiveSub hoặc toàn bộ mã iOS.
- README gốc tuyên bố MIT ở cấp dự án, nhưng root `LICENSE`, `COPYING`, `NOTICE` không tồn tại tại commit đang dùng; GitHub repository metadata `license=null`. Vì thế vẫn cần bản LICENSE cấp dự án/ xác nhận phạm vi từ người nắm quyền.
- Kết luận: không sao chép LICENSE của skill vào hồ sơ như giấy phép toàn dự án; ghi rõ khác biệt phạm vi. Chưa khẳng định toàn bộ mã nguồn có giấy phép hợp lệ chỉ dựa vào README.
