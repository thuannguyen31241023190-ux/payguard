# PayGuard

PayGuard là dự án của nhóm 2 thành viên, viết bằng Python. Sản phẩm hướng đến việc giúp lập trình viên kiểm tra cách ứng dụng xử lý thông báo thanh toán (IPN) của MoMo. Nhóm dùng một cửa hàng mẫu và giao dịch mô phỏng để minh họa; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng:** shop mẫu đã có giao diện, API tạo hai đơn độc lập và lưu trạng thái vào SQLite. Có bản xử lý IPN cố ý mắc lỗi và bản đã sửa để so sánh trên dữ liệu mô phỏng. Web hiển thị đầu vào, điều kiện mong đợi, kết quả, liên kết tới dữ liệu đã lưu và mã của hai hàm xử lý. [Báo cáo demo C2–C6](docs/bao-cao-demo-ipn-c2-c6.md) ghi rõ phần đã kiểm chứng và phần còn thiếu. Phần rà soát mã bằng AI chưa được nối vào web; [kết quả A5](docs/a5-llm-smoke.md) chỉ xác nhận đã gọi thử Groq.

## Bài toán

Theo [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), bên nhận cần kiểm tra chữ ký và đối chiếu `partnerCode`, `orderId`, `amount` với dữ liệu đã lưu. MoMo dùng [HMAC-SHA256](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) để tạo chữ ký. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) khuyến nghị thêm việc kiểm tra trạng thái thanh toán và tránh xử lý lặp một đơn hàng.

Các lỗi trong bản mô phỏng không phản ánh tình trạng của bất kỳ cửa hàng hoặc hệ thống thanh toán thực tế nào.

## Phạm vi sản phẩm

1. **Cửa hàng mẫu (đã có):** server tạo đơn với giá cố định, lưu trạng thái vào SQLite và hiển thị trạng thái trước/sau IPN mô phỏng cho hai bản xử lý.
2. **Hai tình huống lỗi (đã có trong demo nội bộ):** IPN sai chữ ký; IPN được ký hợp lệ bằng khóa giả lập nhưng số tiền không khớp đơn đã lưu. Bản cố ý mắc lỗi xác nhận đơn; bản sửa từ chối.
3. **Rà soát mã bằng AI (chưa nối vào web):** người dùng dán mã nguồn để nhận nhận xét, vị trí mã liên quan, mức độ chắc chắn và gợi ý sửa. Kết quả này chỉ là phân tích tĩnh.
4. **Trình bày bằng chứng (đang hoàn thiện):** trang đã trình bày rõ bằng chứng kiểm thử shop mẫu. Nhận xét AI chưa có trên web, nên phần tách hai loại bằng chứng chưa hoàn thành. Một bản sửa chỉ được gọi là đã kiểm chứng sau khi chạy lại bài kiểm thử phù hợp.

Kiểm tra IPN lặp, xuất PDF và tích hợp CI/CD nằm ngoài hai tình huống lỗi chính; tài liệu sẽ được cập nhật nếu nhóm triển khai các phần này.

## Cách xử lý mã và dữ liệu

- Phần mô phỏng chỉ chạy mã do nhóm tự viết. Mã người dùng dán vào chỉ được phân tích, không được thực thi. PayGuard không gửi yêu cầu kiểm thử đến URL do người dùng cung cấp.
- Khóa và dữ liệu nhạy cảm phải được che trước khi gửi mã tới dịch vụ AI. Khóa API đặt ở phía máy chủ qua biến môi trường và không đưa lên Git.
- `.env.example` chứa giá trị mẫu cho `GROQ_API_KEY`. Tệp `.env` được `.gitignore` loại khỏi Git.
- Script thử gửi một câu do nhóm viết tới Groq. Khi làm chức năng rà soát mã, nhóm cần ghi rõ dữ liệu nào được gửi tới dịch vụ này và che thông tin nhạy cảm trước khi gửi.

## Cấu trúc hiện có

| Đường dẫn | Nội dung hiện tại |
| --- | --- |
| `app/main.py` | Trang shop mẫu và API chạy tình huống IPN nội bộ. |
| `app/db.py` | Lưu đơn hàng và kết quả chạy trong SQLite. |
| `app/ipn_demo.py` | Hai bản xử lý IPN mô phỏng để so sánh. |
| `app/llm_smoke.py` | Thử gọi model `openai/gpt-oss-20b` qua Groq API. |
| `tests/` | Kiểm thử logic IPN và API shop mẫu. |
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

Khi thành công, terminal in tên model, phản hồi và số token đã dùng. Script này chỉ kiểm tra kết nối, chưa phân tích mã trong ứng dụng web. Model và giới hạn sử dụng cần được kiểm tra lại trong tài khoản Groq trước khi mở chức năng AI công khai. Xem [Groq Quickstart](https://console.groq.com/docs/quickstart) và [Rate Limits](https://console.groq.com/docs/rate-limits).

## Chạy và kiểm chứng shop mẫu

Tại thư mục gốc repo, cài các thư viện của ứng dụng và chạy server:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload
```

Mở `http://127.0.0.1:8000`. Trang giải thích bốn bước kiểm thử trước khi chạy. Tình huống mặc định là **thiếu chữ ký**. Bấm **Tạo hai đơn và kiểm thử**: cả hai đơn bắt đầu ở `PENDING`; bản lỗi chuyển sang `PAID`, bản sửa vẫn `PENDING`. Trang hiển thị điều kiện an toàn mong đợi, dữ liệu IPN mô phỏng, quyết định của từng hàm, trạng thái đơn đã lưu và đoạn mã thực tế của hai hàm với dòng quyết định được đánh dấu. Chọn **Chữ ký hợp lệ nhưng số tiền không khớp** hoặc **Chữ ký hợp lệ nhưng mã đơn không khớp** và chạy lại để thấy lỗi đối chiếu dữ liệu đơn. Tải lại trang: kết quả lần thử gần nhất được đọc lại từ SQLite trên server. Mã đơn trong hai cột phải khác nhau. Đoạn mã hiển thị là phiên bản hiện đang chạy; nếu ứng dụng được cập nhật sau một lần thử cũ thì mã hiện tại có thể khác mã đã chạy khi đó.

Có thể xem trạng thái một đơn trực tiếp tại `GET /api/orders/{order_id}`. Chạy bộ kiểm thử bằng:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -p "test_*.py" -v
```

File `data/payguard.sqlite3` là dữ liệu chạy cục bộ và được Git bỏ qua. Nếu triển khai trên dịch vụ có ổ đĩa tạm, dữ liệu có thể mất sau khi khởi động lại hoặc triển khai lại; cần cấu hình nơi lưu bền vững cho bản demo trực tuyến. Không gửi IPN đến hệ thống bên ngoài: chữ ký mô phỏng ở đây không phải định dạng chữ ký MoMo. Demo hiện chỉ xử lý `resultCode = 0`; mã `9000` chưa được mô phỏng vì [cách xử lý phụ thuộc `autoCapture`](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/resultcode/).

## Thông tin cần hoàn thiện trước khi nộp

Trước khi nộp bài cho [MoMo Tech Contest](https://techday.momo.vn/topic.html), nhóm cần cập nhật công nghệ và lệnh chạy của ứng dụng thực tế, các tài sản có sẵn từ trước, thư viện mã nguồn mở, công cụ AI và nguồn dữ liệu đã dùng. Phần thử kết nối đã dùng Python, `groq`, `python-dotenv` và model `openai/gpt-oss-20b`; kết quả được ghi tại [docs/a5-llm-smoke.md](docs/a5-llm-smoke.md).

Xem [kế hoạch kiểm thử](tests/README.md) và [chỉ mục tài liệu](docs/README.md) để theo dõi việc triển khai.
