# Kế hoạch kiểm thử PayGuard

`test_ipn_demo.py` kiểm tra hai bản xử lý IPN trên dữ liệu mô phỏng. `test_shop.py` gọi API, kiểm tra trạng thái hai đơn độc lập, đọc lại kết quả từ SQLite và đối chiếu đoạn mã hiển thị với hàm Python đang chạy. Chạy bằng lệnh trong [README chính](../README.md). Các trường hợp dưới đây là tiêu chí của bản đầu tiên.

## Thử kết nối LLM

Chạy phép thử theo lệnh trong [README chính](../README.md) sau khi cài thư viện và cấu hình `GROQ_API_KEY`. Phép thử ngày 28/11/2026 đã in phản hồi và thông tin token; xem [kết quả A5](../docs/a5-llm-smoke.md). Không dùng khóa thật trong ảnh chụp hoặc log chia sẻ. Kết quả này chỉ kiểm tra kết nối, không đánh giá chất lượng phân tích mã.

Nếu Groq trả về `429`, kiểm tra hạn mức trên [trang Limits](https://console.groq.com/docs/rate-limits) của tài khoản; không tự động gọi lại liên tục.

## Kiểm thử shop mẫu

| Mã | Kịch bản trên shop mẫu | Kết quả mong đợi |
| --- | --- | --- |
| T1 | IPN thiếu chữ ký hoặc có chữ ký sai. | Từ chối thông báo; đơn hàng không chuyển sang đã thanh toán. |
| T2 | IPN có chữ ký hợp lệ trong môi trường mô phỏng nhưng `orderId` hoặc `amount` khác đơn đã lưu. | Từ chối cập nhật thanh toán; hiển thị giá trị IPN và đơn lưu để đối chiếu. |
| T3 | IPN có chữ ký hợp lệ, khớp đơn đã lưu và có `resultCode = 0`. | Đơn chuyển sang đã thanh toán. |
| T4 | IPN có chữ ký hợp lệ và khớp đơn nhưng `resultCode` biểu thị giao dịch không thành công. | Không đánh dấu đơn đã thanh toán. |

Việc kiểm tra chữ ký, đối chiếu `partnerCode`, `orderId`, `amount` và xử lý `resultCode` dựa trên [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/). T1 và T2 là hai tình huống lỗi nhóm chọn để minh họa; T3 và T4 giúp kiểm tra luồng thành công và giao dịch thất bại.

Để tạo lại bằng chứng C3 và C4 trong cơ sở dữ liệu tạm, chạy `python -m tests.save_c3_evidence` và `python -m tests.save_c4_evidence`. Kết quả nằm tại [C3](../evidence/c3-results.json) và [C4](../evidence/c4-results.json). Hai script không gọi dịch vụ thanh toán bên ngoài.

## Kiểm chứng phần AI

- Chuẩn bị sáu ca mã Python B6 trong repo mẫu: có ca thiếu kiểm tra chữ ký, thiếu đối chiếu đơn, ca an toàn và ca thiếu ngữ cảnh. Dùng tên file và biến trung tính, không đặt lời giải trong chú thích; lưu đáp án thủ công riêng để AI không nhìn thấy.
- Chạy cùng sáu ca qua web và CLI; ghi nhận số ca đúng/sai theo đáp án độc lập, không suy từ bài kiểm thử Cửa hàng Mây sang chất lượng AI. CLI đã có, nhưng chưa có bảng kết quả mới của toàn bộ B6 qua CLI được lưu trong repo.
- Kiểm tra nhận xét của AI có dẫn đúng mã đầu vào và nói rõ khi thiếu ngữ cảnh. Không coi nhận xét tĩnh là lỗi đã xác nhận.
- Kiểm tra bí mật mẫu được che trước khi gửi sang dịch vụ AI; không dùng khóa thật trong dữ liệu kiểm thử.
- Nếu có gợi ý sửa, chỉ ghi “đã kiểm chứng” sau khi áp dụng vào mã mẫu và chạy lại bài kiểm thử.

Mã người dùng dán vào và file từ repo được quét không được thực thi. Bài kiểm thử không gửi yêu cầu đến hệ thống hay URL do người dùng nhập. Lõi AI cục bộ có kiểm tra trong `test_analyzer.py`; CLI được kiểm tra trong `test_cli.py`. Sáu ca B6 và đáp án nằm ở `b5_b6/`; `b5_b6/results/ket_qua.md` là kết quả Groq lịch sử, không phải kết quả mới nhất của model hoặc bản đa ngôn ngữ. Cách tích hợp CLI/API nằm trong [hướng dẫn](../docs/integration.md).
