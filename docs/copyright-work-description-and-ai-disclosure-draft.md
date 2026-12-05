# Nội dung dự thảo điền mô tả tác phẩm và phụ lục AI — Premium Live Sub

Ngày lập: 05/12/2026  
Phiên bản đối chiếu: V6.20 quota-0; upstream LiveSub commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`; bộ patch 15 script tại commit nghiệm thu `6a46cd5cfc7a8849b11d4231fbae0ebfb81341d4`.

> Đây là nội dung hỗ trợ soạn hồ sơ, không phải cam đoan thay chủ đơn. Chỉ dùng sau khi chủ đơn đối chiếu thực tế và xác nhận các đóng góp, ngày tháng, tình trạng công bố, tư cách tác giả/chủ sở hữu.

## A. Mô tả ngắn tác phẩm

**Tên tác phẩm:** Premium Live Sub  
**Loại hình:** Chương trình máy tính  
**Phiên bản làm căn cứ mô tả:** V6.20 quota-0  
**Ngày hoàn thành do chủ đơn khai báo:** 05/12/2026  
**Tình trạng công bố do chủ đơn khai báo:** Chưa công bố

**Mô tả chức năng và cấu trúc:**

Premium Live Sub là ứng dụng iOS hỗ trợ nhận dạng lời nói và hiển thị phụ đề dịch theo thời gian thực. Cấu trúc iOS được đóng gói trong bộ chứng cứ gồm ứng dụng chính, Broadcast Extension, các mô-đun chia sẻ xử lý âm thanh, nhận dạng giọng nói, dịch, hiển thị phụ đề Picture-in-Picture, quản lý trạng thái và giao diện gói dịch vụ. Phiên bản được dùng làm căn cứ là bản quota-0; cờ thực thi quota được để tắt trong bản preview/nghiệm thu.

**Phạm vi kế thừa và sửa đổi:**

Tác phẩm được phát triển trên cơ sở mã nguồn LiveSub công khai tại repository `martinfou/live-sub`, commit `a0a1af0b124e852150c4e39864d8770e632b2e1d`. README của nguồn này có tuyên bố dự án được cấp phép MIT. Hồ sơ hiện lưu tuyên bố đó làm chứng cứ nguồn gốc; chưa có LICENSE cấp gốc tại commit đã kiểm tra và chưa nhận được phản hồi xác nhận phạm vi cấp phép. Vì vậy, phần mã kế thừa, thành phần bên thứ ba, asset và các sửa đổi cần được phân định; không kê khai mã nguồn gốc hoặc thành phần bên thứ ba là sáng tạo riêng của chủ đơn.

Các thay đổi kỹ thuật có thể truy vết từ 15 patch script được liệt kê trong tài liệu `copyright-derivative-work-attribution-matrix.md`, gồm các điều chỉnh ổn định dịch, hiển thị PiP, cài đặt phụ đề, cỡ chữ, quản lý phiên ASR, kết nối truyền âm thanh, giới hạn hàng đợi âm thanh, tối ưu xử lý, lifecycle diagnostics, ổn định phân đoạn transcript, StoreKit 2 và lõi ledger/quota. Việc các patch được lưu trong repository không tự chứng minh cá nhân nào là tác giả; chủ đơn phải xác nhận phần trực tiếp sáng tạo và phần AI hỗ trợ.

## B. Dự thảo nội dung khai báo công cụ AI

**Công cụ AI đã sử dụng theo thông tin chủ đơn xác nhận:** ChatGPT và OpenAI Codex.

**Mục đích/công đoạn sử dụng:**
- Hỗ trợ phân tích yêu cầu, phân rã công việc và đề xuất giải pháp kỹ thuật.
- Hỗ trợ soạn thảo, chỉnh sửa mã nguồn và tài liệu kỹ thuật theo yêu cầu cụ thể.
- Hỗ trợ rà soát lỗi, đề xuất cách kiểm thử và giải thích kết quả kiểm tra.
- Hỗ trợ tổng hợp chứng cứ phát triển, đối chiếu patch và chuẩn bị tài liệu mô tả.

**Phân định vai trò:**

ChatGPT và OpenAI Codex là công cụ hỗ trợ trong quá trình phát triển. Chủ đơn cung cấp yêu cầu, quyết định lựa chọn giải pháp, xem xét và chấp nhận hoặc từ chối đề xuất, kiểm tra kết quả và quyết định nội dung đưa vào bản nghiệm thu. Nội dung mã hoặc tài liệu do AI gợi ý/tạo cần được chủ đơn rà soát và không mặc nhiên được khai là phần sáng tạo độc lập của chủ đơn. Phần mã kế thừa từ LiveSub và các thành phần bên thứ ba phải được ghi nhận riêng.

**Ví dụ câu lệnh/mô tả hỗ trợ:**
- Yêu cầu rà soát và cải thiện tính ổn định của luồng nhận dạng giọng nói.
- Yêu cầu phân tích tình trạng kết nối giữa Broadcast Extension và ứng dụng chính.
- Yêu cầu rà soát hiển thị phụ đề PiP và cách xử lý các đoạn transcript.
- Yêu cầu xây dựng/kiểm tra cơ chế StoreKit và ledger sử dụng.
- Yêu cầu kiểm tra mã nguồn, tạo manifest và tài liệu kỹ thuật phục vụ nghiệm thu.

Các ví dụ trên là mô tả loại yêu cầu, không phải trích dẫn nguyên văn nhật ký prompt. Nếu biểu mẫu bắt buộc câu lệnh nguyên văn, chủ đơn cần cung cấp/chọn từ lịch sử thực tế trước khi ký.

## C. Các thông tin chủ đơn phải tự xác nhận trước khi ký

1. Tư cách đăng ký: tác giả, chủ sở hữu hay đồng thời cả hai; căn cứ sở hữu.
2. Có hay không đồng tác giả, người làm thuê, bên giao việc hoặc bên góp phần sáng tạo.
3. Ngày hoàn thành và tình trạng công bố.
4. Chính xác những phần mã/thiết kế do chủ đơn trực tiếp tạo ra; phần do AI tạo/gợi ý; phần kế thừa từ LiveSub.
5. Thông tin tác giả/chủ sở hữu của LiveSub và điều kiện giấy phép áp dụng cho toàn bộ mã iOS.
6. Danh sách SDK, thư viện, font, icon, ảnh và asset bên thứ ba, kèm giấy phép/điều khoản tương ứng.
7. Nội dung cam đoan trên Mẫu 03 và phụ lục AI phải đúng sự thật.

## D. Tình trạng chứng cứ

- Có bản xuất mã nguồn iOS 30 mục, 17 tệp Swift; SHA-256 artifact ghi trong `copyright-v620-source-sha256-manifest.md`.
- Có 15 patch script và ma trận tệp bị tác động.
- README upstream tuyên bố MIT, nhưng chưa có LICENSE cấp gốc tại commit đã khóa; issue xác minh với người duy trì đang mở, chưa có phản hồi.
- Bản ZIP mã nguồn là cây iOS, không phải toàn bộ source đa nền tảng.
- Không thay đổi ứng dụng hoặc nhánh nghiệm thu khi tạo tài liệu này.

**Trạng thái:** DỰ THẢO NỘI DUNG ĐỂ CHỦ ĐƠN KIỂM TRA; chưa phải hồ sơ đã ký, chưa khẳng định đủ điều kiện cấp Giấy chứng nhận.
