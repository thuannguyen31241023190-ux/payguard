# Tài liệu PayGuard

Thư mục này có [báo cáo demo IPN C2–C4](bao-cao-demo-ipn-c2-c4.md) và [kết quả thử kết nối LLM A5](a5-llm-smoke.md). Các tài liệu khác sẽ được viết cùng với chức năng tương ứng để nội dung khớp với mã và kết quả chạy thử.

## Tài liệu cần bổ sung

| Tài liệu | Nội dung cần ghi |
| --- | --- |
| Luồng shop mẫu và IPN | Phần đã chạy được ghi trong [báo cáo C2–C4](bao-cao-demo-ipn-c2-c4.md); có thể bổ sung sơ đồ khi luồng thay đổi. |
| Các tình huống thử nghiệm | C3 và C4 đã có kết quả JSON; các ca khác tiếp tục ghi theo đầu vào, kết quả mong đợi và thực tế. |
| Rà soát mã | Dữ liệu gửi cho AI, cách che bí mật, cách dẫn vị trí mã và cách ghi nhận trường hợp thiếu ngữ cảnh. |
| Lõi AI dùng chung | Bản C5a cục bộ ở `app/analyzer.py` đã dùng schema B4, prompt B5 và kiểm tra JSON/trích dẫn. Sáu ca B6 đã chạy Groq thật; [đánh giá C5a](c5a-evaluation.md) ghi 9/18 lượt đạt, chưa đủ ổn định. |
| CLI và GitHub Actions | Lệnh quét file IPN Python, workflow pull request và Job Summary; chỉ thêm khi C5a trên web chạy ổn và đạt mốc 12:00 ngày 02/12. Chưa triển khai. |

**C6/C7:** Trang đã tách nhận định AI và kết quả chạy Cửa hàng Mây thành hai nguồn bằng chứng, có liên kết tới lần chạy và đơn đã lưu. Lỗi AI, 429, JSON hỏng và thời gian chờ được báo riêng; phần cửa hàng vẫn hoạt động. Xem [hướng dẫn C6–C7](c6-c7-guide.md).
| Cài đặt và sử dụng | Phiên bản Python, thư viện, biến môi trường, lệnh chạy và địa chỉ demo. |
| Nguồn gốc thành phần | Thư viện, dữ liệu, tài sản có sẵn và công cụ AI thực sự đã dùng. |

## Dịch vụ LLM đang thử

`app/llm_smoke.py` đã gọi thử Groq API với model `openai/gpt-oss-20b`; [kết quả và số token](a5-llm-smoke.md) được ghi riêng. Tên model có tiền tố `openai/`, nhưng yêu cầu được gửi tới Groq bằng khóa Groq. Đây mới là phép thử kết nối, chưa phải chức năng rà soát mã của PayGuard. Khóa `GROQ_API_KEY` được đọc từ `.env` trên máy chạy script; file này không được đưa lên Git. Cách tạo khóa và gọi API được mô tả trong [Groq Quickstart](https://console.groq.com/docs/quickstart).

Groq có Free Tier nhưng áp dụng hạn mức theo tài khoản; khi vượt hạn mức, API trả về lỗi `429`. Trước khi cho người khác dùng demo, cần xem hạn mức của chính tài khoản nhóm và giới hạn số lượt gọi, độ dài mã đầu vào ở server. [Nguồn: Groq Rate Limits](https://console.groq.com/docs/rate-limits).

Theo [tài liệu dữ liệu của Groq](https://console.groq.com/docs/your-data), yêu cầu suy luận thường không được lưu mặc định, nhưng có ngoại lệ để xử lý sự cố hoặc điều tra lạm dụng. Bản thử hiện chỉ gửi câu mẫu do nhóm viết; chưa gửi mã người dùng.

## Nguồn tham khảo

- [MoMo: thông báo thanh toán IPN](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/) — kiểm tra chữ ký, đối chiếu thông tin và xử lý `resultCode`.
- [MoMo: chữ ký điện tử](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) — thuật toán HMAC-SHA256.
- [OWASP: tích hợp cổng thanh toán](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) — khuyến nghị bảo mật chung, bao gồm xác thực callback và tránh xử lý lặp.

Khi ghi nhận một lỗi, cần nêu mã hoặc dữ liệu đầu vào, bước tái hiện và kết quả quan sát được. Nhận xét của AI không thay cho kết quả chạy thử. Dữ liệu mô phỏng cũng không cho biết lỗi đó phổ biến đến đâu ở các hệ thống thực tế. Phương án CLI + GitHub Actions hiện là kế hoạch có điều kiện; chưa có kết quả workflow hay pull request mẫu để dẫn như bằng chứng.

Phạm vi sản phẩm và trạng thái repo được mô tả tại [README chính](../README.md); tiêu chí kiểm thử nằm tại [tests/README.md](../tests/README.md).
