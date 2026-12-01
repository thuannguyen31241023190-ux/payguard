# C6 và C7 — hai nguồn bằng chứng và xử lý lỗi AI

## C6: Giám khảo xem bằng chứng theo luồng nào?

1. Mở trang PayGuard. Mục **Hai nguồn bằng chứng riêng** dẫn tới hai thao tác độc lập.
2. Chọn file mã nguồn hoặc dán mã, chọn ngôn ngữ rồi bấm **Phân tích code**. Đây là *phân tích tĩnh*: AI đọc văn bản mã, không chạy file. Trích dẫn được máy chủ kiểm tra với dòng mã gốc trước khi hiển thị. Kết quả AI là nhận định, không xác nhận lỗi đã xảy ra khi chạy.
3. Chọn một tình huống ở **Cửa hàng Mây**, bấm **Tạo hai đơn và kiểm thử**. Đây là *kiểm thử động*: máy chủ tạo IPN mô phỏng, chạy hai hàm xử lý, lưu trạng thái đơn trong SQLite và hiển thị liên kết tới lần chạy cùng hai đơn. Các liên kết là bằng chứng đã chạy của chính tình huống đó.
4. Đối chiếu hai phần riêng. Không lấy nhận định AI làm kết quả chạy thử. Trang liên kết tới [CI quét fixture nội bộ đã thành công](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46766441439); repo private nên người ngoài nhóm cần quyền truy cập để mở link, và lần CI đó không kiểm thử dự án của người dùng. Workflow quét file dự án đã có nhưng [lần chạy gần đây](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46770197365) dừng vì lỗi dịch vụ AI và job báo thất bại đúng.

**IPN** là thông báo từ cổng thanh toán gửi về máy chủ. **SQLite** là cơ sở dữ liệu cục bộ lưu lần chạy và trạng thái đơn. **CI** là quy trình tự động chạy khi mã thay đổi; **Job Summary** là bản tóm tắt của một lần chạy CI.

## C7: Khi dịch vụ AI gặp lỗi

- Nút phân tích bị khóa và hiện trạng thái đang xử lý trong lúc chờ; phần Cửa hàng Mây không bị khóa.
- Groq trả **429** (quá hạn mức): máy chủ trả lỗi 503 với lời giải thích và thời gian thử lại nếu Groq cung cấp.
- AI trả JSON bị cắt, sai cấu trúc hoặc dẫn sai mã: máy chủ từ chối hiển thị như một phát hiện hợp lệ và trả lỗi 502. Máy chủ có một lượt yêu cầu AI sửa phản hồi không hợp lệ.
- Dịch vụ AI hoặc mạng lỗi: trang hiển thị lý do dễ hiểu. Trình duyệt ngừng chờ sau 60 giây; mỗi lời gọi Groq ở máy chủ có giới hạn 25 giây.
- Sau lỗi, nút phân tích hoạt động lại. Người dùng vẫn có thể chạy Cửa hàng Mây, xem lần chạy trước và các đơn đã lưu.

Kiểm thử cục bộ: `python -m unittest discover -s tests -p "test_*.py" -q`. Bài kiểm tra API mô phỏng 429 và JSON hỏng, rồi chạy Cửa hàng Mây để xác nhận phần kiểm thử động vẫn dùng được.
