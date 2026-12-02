# Tài liệu PayGuard

| Chủ đề | Tài liệu và trạng thái |
| --- | --- |
| Sử dụng trong dự án người dùng | [Hướng dẫn CLI, API và GitHub Actions](integration.md). CLI và API đọc mã nhiều ngôn ngữ dưới dạng văn bản; repo hiện công khai, Dockerfile chưa được build trên máy hiện tại. |
| Lõi AI và bộ ca B4–B6 | [Đánh giá C5a](c5a-evaluation.md) phân biệt các kết quả lịch sử với E1 mới nhất (16/18 lượt). Các phép thử tự động kiểm tra hợp đồng JSON và trích dẫn, chưa đo độ đúng trên mọi ngôn ngữ hoặc xác nhận đủ sáu ca trên web sau sửa. |
| Hai nguồn bằng chứng và lỗi AI | [Hướng dẫn C6–C7](c6-c7-guide.md): nhận định tĩnh, kiểm thử shop mô phỏng, 429 và phản hồi sai. |
| An toàn S1–S5 | [Ranh giới dữ liệu, secret, rate limit và log](s1-s5-safety.md). |
| Cửa hàng Mây C2–C4 | [Kết quả IPN mô phỏng](bao-cao-demo-ipn-c2-c4.md) và dữ liệu trong `evidence/`. Đây không phải kiểm thử cửa hàng thật. |
| Kết nối Groq A5 | [Kết quả smoke test ban đầu](a5-llm-smoke.md). Số token và model trong đó là kết quả lịch sử, không phải dự báo chi phí hiện tại. |

Lõi AI đã dùng schema B4 và prompt B5, kiểm tra JSON/trích dẫn trước khi hiển thị. Web, API và CLI cùng dùng lõi này. [CI fixture nội bộ](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46766441439) chạy thành công; workflow quét file dự án đã có nhưng chưa có pull request mẫu với Job Summary chứa bằng chứng theo tiêu chí C5b/C8. Một [lượt workflow quét file](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46770197365) gặp lỗi Groq và báo thất bại đúng. Không diễn giải hai lượt đó là bằng chứng chất lượng AI trên repository người dùng.

## Nguồn tham khảo

- [MoMo: thông báo thanh toán IPN](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/) — kiểm tra chữ ký, đối chiếu thông tin và xử lý `resultCode`.
- [MoMo: chữ ký điện tử](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) — thuật toán HMAC-SHA256.
- [OWASP: tích hợp cổng thanh toán](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) — khuyến nghị bảo mật chung.
- [Groq: sử dụng dữ liệu](https://console.groq.com/docs/your-data) và [hạn mức](https://console.groq.com/docs/rate-limits). Mã nguồn được gửi tới Groq sau bước che theo mẫu; không cam kết che hết mọi bí mật.

Nhận xét AI không thay cho kết quả chạy thử. Dữ liệu mô phỏng không cho biết lỗi phổ biến đến đâu ở hệ thống thực tế. [README chính](../README.md) mô tả sản phẩm và cách chạy; [kế hoạch kiểm thử](../tests/README.md) nêu tiêu chí.
