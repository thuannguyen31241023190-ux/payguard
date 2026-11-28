# PayGuard

PayGuard là dự án của nhóm 2 thành viên, viết bằng Python. Sản phẩm hướng đến việc giúp lập trình viên kiểm tra cách ứng dụng xử lý thông báo thanh toán (IPN) của MoMo. Nhóm dùng một cửa hàng mẫu và giao dịch mô phỏng để minh họa; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng:** repo có khung mã Python và một script đã gọi thử Groq thành công; [kết quả A5](docs/a5-llm-smoke.md) ghi lại phản hồi và số token. Ứng dụng chính, bài kiểm thử tự động và bản demo trực tuyến chưa được triển khai. Phần chức năng dưới đây là kế hoạch xây dựng.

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
- `.env.example` chứa giá trị mẫu cho `GROQ_API_KEY`. Tệp `.env` được `.gitignore` loại khỏi Git.
- Script thử gửi một câu do nhóm viết tới Groq. Khi làm chức năng rà soát mã, nhóm cần ghi rõ dữ liệu nào được gửi tới dịch vụ này và che thông tin nhạy cảm trước khi gửi.

## Cấu trúc hiện có

| Đường dẫn | Nội dung hiện tại |
| --- | --- |
| `app/main.py` | Khung ứng dụng; chưa có triển khai. |
| `app/llm_smoke.py` | Thử gọi model `openai/gpt-oss-20b` qua Groq API. |
| `tests/README.md` | Các tình huống cần kiểm thử. |
| `docs/README.md` | Nguồn tham khảo và tài liệu cần bổ sung. |
| `.env.example` | Tên biến `GROQ_API_KEY` với giá trị mẫu. |
| `.gitignore` | Các tệp môi trường, cache và đầu ra cục bộ không đưa vào Git. |

## Thử kết nối Groq

Từ thư mục gốc của repo, tạo môi trường ảo và cài hai thư viện mà script đang dùng:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install groq python-dotenv
```

Nếu PowerShell không nhận lệnh `python`, dùng đường dẫn đầy đủ tới `python.exe` đã cài trên máy cho dòng đầu tiên. Tạo `.env` từ `.env.example` nếu chưa có, rồi thay giá trị mẫu bằng khóa Groq của nhóm:

```text
GROQ_API_KEY=khóa_của_nhóm
```

Không chép khóa vào mã nguồn hoặc commit `.env`. Chạy phép thử bằng lệnh:

```powershell
& ".\.venv\Scripts\python.exe" -m app.llm_smoke
```

Khi thành công, terminal in tên model, phản hồi và số token đã dùng. Script này chỉ kiểm tra kết nối; `app/main.py` vẫn chưa có ứng dụng để chạy. Model và giới hạn sử dụng cần được kiểm tra lại trong tài khoản Groq trước khi mở demo công khai. Xem [Groq Quickstart](https://console.groq.com/docs/quickstart) và [Rate Limits](https://console.groq.com/docs/rate-limits).

## Thông tin cần hoàn thiện trước khi nộp

Trước khi nộp bài cho [MoMo Tech Contest](https://techday.momo.vn/topic.html), nhóm cần cập nhật công nghệ và lệnh chạy của ứng dụng thực tế, các tài sản có sẵn từ trước, thư viện mã nguồn mở, công cụ AI và nguồn dữ liệu đã dùng. Phần thử kết nối đã dùng Python, `groq`, `python-dotenv` và model `openai/gpt-oss-20b`; kết quả được ghi tại [docs/a5-llm-smoke.md](docs/a5-llm-smoke.md).

Xem [kế hoạch kiểm thử](tests/README.md) và [chỉ mục tài liệu](docs/README.md) để theo dõi việc triển khai.
