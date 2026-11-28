# PayGuard

PayGuard là dự án của nhóm 2 thành viên, viết bằng Python. Sản phẩm hướng đến việc giúp lập trình viên kiểm tra cách ứng dụng xử lý thông báo thanh toán (IPN) của MoMo. Nhóm dùng một cửa hàng mẫu và giao dịch mô phỏng để minh họa; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng:** repo mới có khung mã Python, `.gitignore` và `.env.example`. Chưa có ứng dụng chạy được, danh sách thư viện, bài kiểm thử tự động hoặc bản demo trực tuyến. Phần dưới mô tả kế hoạch xây dựng, không phải kết quả đã hoàn thành.

## Bài toán

Theo [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), bên nhận cần kiểm tra chữ ký và đối chiếu `partnerCode`, `orderId`, `amount` với dữ liệu đã lưu. MoMo dùng [HMAC-SHA256](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) để tạo chữ ký. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) khuyến nghị thêm việc kiểm tra trạng thái thanh toán và tránh xử lý lặp một đơn hàng.

Các lỗi trong bản mô phỏng không phản ánh tình trạng của bất kỳ cửa hàng hoặc hệ thống thanh toán thực tế nào.

## Bản đầu tiên dự định làm gì?

1. **Cửa hàng mẫu:** lưu đơn hàng và nhận IPN mô phỏng. Đơn chỉ chuyển sang trạng thái đã thanh toán khi chữ ký, thông tin đơn hàng và trạng thái giao dịch đều hợp lệ.
2. **Hai tình huống lỗi chính:** IPN thiếu hoặc sai chữ ký; IPN được ký hợp lệ trong môi trường mô phỏng nhưng `orderId` hoặc `amount` không khớp đơn đã lưu. Cả hai phải bị từ chối.
3. **Rà soát mã bằng AI:** người dùng dán mã nguồn để nhận nhận xét, vị trí mã liên quan, mức độ chắc chắn và gợi ý sửa. Kết quả này chỉ là phân tích tĩnh.
4. **Kiểm chứng:** hiển thị riêng nhận xét của AI và kết quả chạy thử trên cửa hàng mẫu. Một bản sửa chỉ được gọi là đã kiểm chứng sau khi chạy lại bài kiểm thử phù hợp.

Kiểm tra IPN lặp, xuất PDF và tích hợp CI/CD nằm ngoài hai tình huống lỗi chính; tài liệu sẽ được cập nhật nếu nhóm triển khai các phần này.

## Cách xử lý mã và dữ liệu

- Phần mô phỏng chỉ chạy mã do nhóm tự viết. Mã người dùng dán vào chỉ được phân tích, không được thực thi. PayGuard không gửi yêu cầu kiểm thử đến URL do người dùng cung cấp.
- Khóa và dữ liệu nhạy cảm phải được che trước khi gửi mã tới dịch vụ AI. Khóa API đặt ở phía máy chủ qua biến môi trường và không đưa lên Git.
- `.env.example` chứa giá trị mẫu cho `LLM_API_KEY`. Tệp `.env` được `.gitignore` loại khỏi Git.
- Khi triển khai dịch vụ AI bên ngoài, hướng dẫn sử dụng cần ghi rõ dữ liệu nào được gửi tới dịch vụ đó.

## Cấu trúc hiện có

| Đường dẫn | Nội dung hiện tại |
| --- | --- |
| `app/` | Khung mã Python; `main.py` chưa có triển khai. |
| `tests/README.md` | Các tình huống cần kiểm thử. |
| `docs/README.md` | Nguồn tham khảo và tài liệu cần bổ sung. |
| `.env.example` | Tên biến `LLM_API_KEY` với giá trị mẫu. |
| `.gitignore` | Các tệp môi trường, cache và đầu ra cục bộ không đưa vào Git. |

## Cài đặt và chạy

Chưa có lệnh chạy vì `app/main.py` đang trống và repo chưa có danh sách thư viện. Khi ứng dụng chạy được, nhóm sẽ bổ sung phiên bản Python, lệnh cài đặt, cấu hình môi trường, lệnh chạy ứng dụng và kiểm thử, cùng địa chỉ demo.

## Thông tin cần hoàn thiện trước khi nộp

Trước khi nộp bài cho [MoMo Tech Contest](https://techday.momo.vn/topic.html), nhóm cần ghi lại công nghệ và cách chạy thực tế, các tài sản có sẵn từ trước, thư viện mã nguồn mở, công cụ AI và nguồn dữ liệu đã dùng. Những thông tin này chưa thể điền khi repo chỉ có khung dự án.

Xem [kế hoạch kiểm thử](tests/README.md) và [chỉ mục tài liệu](docs/README.md) để theo dõi việc triển khai.
