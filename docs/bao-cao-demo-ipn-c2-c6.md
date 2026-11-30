# Báo cáo demo kiểm thử IPN C2 đến C6

Ngày cập nhật: 30/11/2026. Phạm vi: cửa hàng và IPN mô phỏng do nhóm viết, chạy cục bộ bằng FastAPI và SQLite. Không có giao dịch MoMo thật, không kiểm thử mã hoặc URL do người dùng đưa vào.

## Kết quả đã kiểm chứng

| Task | Trạng thái theo phần đã triển khai | Bằng chứng |
| --- | --- | --- |
| C2 | Shop mẫu tạo hai đơn độc lập, lưu phía server. Trang hiện giải thích các bước thử, dữ liệu đầu vào, điều kiện mong đợi, trạng thái trước/sau và mã nguồn của hai hàm xử lý. | `app/main.py`, `app/demo_page.html`, `tests/test_shop.py`. |
| C3 | Ba ca chữ ký thiếu, sai định dạng, sai giá trị: bản lỗi chấp nhận IPN và chuyển đơn `PENDING → PAID`; bản sửa từ chối và giữ `PENDING`. | [Kết quả ba ca C3](../evidence/c3-results.json), [log kiểm thử khi ghi C3](../evidence/c3-tests.txt). |
| C4 | Hai ca dữ liệu không khớp: `amount` trong IPN là 125.000 đ khi đơn lưu 100.000 đ; hoặc `orderId` trong IPN khác mã đơn lưu. IPN được ký hợp lệ bằng khóa mô phỏng. Cả hai ca: bản lỗi chuyển đơn sang `PAID`, bản sửa từ chối với `order_data_mismatch` và giữ `PENDING`. | [Kết quả hai ca C4](../evidence/c4-results.json), lệnh tạo lại: `python -m tests.save_c4_evidence`. |

Trong lượt kiểm tra hiện tại, `python -m unittest discover -s tests -p "test_*.py" -v` chạy **11/11 bài đạt**. Bài kiểm tra API đọc lại lần thử và trạng thái từng đơn từ SQLite; giao diện cũng đã được chạy trên trình duyệt cho các ca chữ ký, sai số tiền và IPN hợp lệ.

## Cách giám khảo đọc một lần thử trên web

1. Chọn **Thiếu chữ ký** hoặc **Chữ ký hợp lệ nhưng số tiền không khớp**, rồi bấm **Tạo hai đơn và kiểm thử**.
2. Xem **điều kiện an toàn mong đợi**: với IPN không hợp lệ, đơn phải giữ `PENDING`.
3. Đối chiếu mã đơn, số tiền và tình trạng chữ ký trong khu vực **Dữ liệu được đưa vào phép thử**. Hai bản xử lý nhận cùng loại tình huống nhưng dùng hai đơn riêng.
4. Xem **Kết quả thực tế**: bản lỗi chấp nhận và chuyển `PAID`; bản sửa từ chối và giữ `PENDING`. Liên kết dưới hai cột cho phép đọc lại lần thử và từng đơn từ máy chủ.
5. Xem **Mã nguồn tạo ra kết quả**: hàm `process_ipn_flawed` chỉ dựa vào `resultCode = 0`; hàm `process_ipn_fixed` xác minh chữ ký và đối chiếu dữ liệu đơn. Dòng liên quan được tô màu; đoạn mã được đọc từ phiên bản Python hiện đang chạy.
6. Chạy thêm **Chữ ký và dữ liệu đều hợp lệ** để thấy cả hai bản chấp nhận IPN hợp lệ. Nếu ứng dụng được cập nhật sau một lần thử cũ, mã nguồn hiện tại có thể khác mã đã chạy ở lần thử đó.

## Phần chưa hoàn thành

- **C5:** web chưa nhận mã nguồn của người dùng, chưa gọi AI để phân tích mã, chưa có nhận định hoặc đề xuất sửa của AI. Mã hiển thị trên web là mã demo do nhóm viết và đã được chạy trong phép thử IPN.
- **C6:** giao diện đã gắn nhãn kết quả trên là kiểm thử động shop mẫu và nói rõ AI chưa được tích hợp. Chưa có khu vực báo cáo phân tích tĩnh thực tế để đặt cạnh kết quả kiểm thử; vì vậy C6 chưa hoàn thành đầy đủ.

Không dùng kết quả C2–C4 để khẳng định PayGuard đã phát hiện lỗi trong website bất kỳ. Chữ ký của bản mô phỏng có định dạng riêng, không phải chữ ký MoMo.
