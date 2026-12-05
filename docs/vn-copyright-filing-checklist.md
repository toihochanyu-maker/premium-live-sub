# Premium Live Sub — hồ sơ đăng ký quyền tác giả

Trạng thái: chuẩn bị, chưa đủ điều kiện xác nhận sẵn sàng nộp.

## Nguồn chính thức
- Mẫu hiện hành: Thông tư 08/2026/TT-BVHTTDL: https://cov.gov.vn/tin-tuc/thong-bao-ve-viec-ap-dung-thong-tu-quy-dinh-cac-mau-van-ban-trong-hoat-dong-dang-ky-quyen-tac-gia-quyen-lien-quan-168898.html
- Hướng dẫn nộp trực tuyến, thanh toán, nhận kết quả: https://cov.gov.vn/quyen-tac-gia-quyen-lien-quan/bo-tai-lieu-huong-dan-thu-tuc-hanh-chinh-ve-dang-ky-quyen-tac-gia-quyen-lien-quan-171084.html
- Đối chiếu Nghị định 134/2026/NĐ-CP trước khi chốt thành phần hồ sơ.

## Checklist bàn giao
- [x] Khóa baseline 6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4.
- [x] ScanCode run 47484133617 hoàn thành; artifact 15917661636.
- [ ] Xác minh quyền sử dụng upstream, thông báo bản quyền, thành phần thực tế sau patch và trong IPA.
- [ ] Xác nhận đóng góp sáng tạo của con người, tác giả/chủ sở hữu và tình trạng công bố; không mặc định toàn bộ upstream thuộc người nộp.
- [ ] Tải và đọc mẫu chính thức, xác định đúng mẫu chương trình máy tính và thành phần bản sao theo quy định hiện hành.
- [ ] Hoàn thiện bản mô tả, ảnh thật, bản sao tác phẩm và tài liệu quyền sở hữu.
- [ ] Đóng gói riêng tư, kiểm tra không có secret; không đưa CCCD/chữ ký lên GitHub.
- [ ] Chủ dự án kiểm tra, ký, tự nộp và thanh toán theo cổng chính thức.

Không thay đổi baseline, không tự nộp, không chi tiền. Tra cứu nhãn hiệu là quy trình riêng.

## Bàn giao phần việc còn thiếu
- [Mẫu chính thức của Chính phủ](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/4/08-bvhttdl-pl1.pdf): Mẫu 03 bắt đầu trang 14; phụ lục khai báo AI theo mục lục trang 2. Không dùng bản dự thảo Markdown thay tờ khai.
- Dữ liệu điền: docs/copyright-form03-preparation.md; docs/copyright-ai-disclosure-preparation.md; docs/copyright-owner-confirmation-vi.md.
- Cần chủ dự án xác nhận ngày hoàn thành, công bố, tác giả, căn cứ sở hữu, công cụ AI và đóng góp trực tiếp; ký riêng ngoài GitHub.
- Cần xác minh thông báo MIT và phạm vi quyền upstream; thư dự thảo docs/upstream-permission-request.md chưa gửi.
- Cần bản sao tác phẩm và ảnh thực tế; chứng cứ kỹ thuật không thay thế bản sao theo thủ tục.
- Không coi hồ sơ đủ điều kiện nộp khi các mục này chưa hoàn thành. Không thay đổi baseline hoặc build lại.

## Xử lý song song sau khi gửi Issue #1
Yêu cầu xác minh đã được chủ dự án gửi tại https://github.com/martinfou/live-sub/issues/1. Không chờ phản hồi để chuẩn bị tờ khai, phụ lục AI, bản sao tác phẩm và chứng cứ đóng góp. Nếu không có phản hồi, đánh giá quyền dựa trên tuyên bố MIT tại revision đã ghim, thông báo bản quyền và phạm vi thành phần thực tế; im lặng không phải sự đồng ý mới. Không tự xác nhận đủ quyền khi chứng cứ chưa đủ. Không sửa hoặc build lại sản phẩm đã nghiệm thu. Chỉ chuyển sang phát hành sau khi hoàn tất điều kiện pháp lý và được chủ dự án duyệt.
