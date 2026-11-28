# Tài liệu PayGuard

Thư mục `docs/` hiện chỉ có file này. Các tài liệu dưới đây sẽ được viết cùng lúc với phần chức năng tương ứng, để nội dung khớp với mã và kết quả chạy thử.

## Tài liệu cần bổ sung

| Tài liệu | Nội dung cần ghi |
| --- | --- |
| Luồng shop mẫu và IPN | Đơn hàng được lưu ở đâu, IPN đi qua các bước kiểm tra nào, lúc nào trạng thái đơn thay đổi. |
| Các tình huống thử nghiệm | Đầu vào, cách chạy, kết quả mong đợi và kết quả thực tế. |
| Rà soát mã | Dữ liệu gửi cho AI, cách che bí mật, cách dẫn vị trí mã và cách ghi nhận trường hợp thiếu ngữ cảnh. |
| Cài đặt và sử dụng | Phiên bản Python, thư viện, biến môi trường, lệnh chạy và địa chỉ demo. |
| Nguồn gốc thành phần | Thư viện, dữ liệu, tài sản có sẵn và công cụ AI thực sự đã dùng. |

## Nguồn tham khảo

- [MoMo: thông báo thanh toán IPN](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/) — kiểm tra chữ ký, đối chiếu thông tin và xử lý `resultCode`.
- [MoMo: chữ ký điện tử](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) — thuật toán HMAC-SHA256.
- [OWASP: tích hợp cổng thanh toán](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) — khuyến nghị bảo mật chung, bao gồm xác thực callback và tránh xử lý lặp.

Khi ghi nhận một lỗi, cần nêu mã hoặc dữ liệu đầu vào, bước tái hiện và kết quả quan sát được. Nhận xét của AI không thay cho kết quả chạy thử. Dữ liệu mô phỏng cũng không cho biết lỗi đó phổ biến đến đâu ở các hệ thống thực tế.

Phạm vi sản phẩm và trạng thái repo được mô tả tại [README chính](../README.md); tiêu chí kiểm thử nằm tại [tests/README.md](../tests/README.md).
