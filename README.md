# PayGuard

PayGuard là dự án của nhóm 2 thành viên, viết bằng Python. Sản phẩm hướng đến việc giúp lập trình viên kiểm tra cách ứng dụng xử lý thông báo thanh toán (IPN) của MoMo. Nhóm dùng một cửa hàng mẫu và giao dịch mô phỏng để minh họa; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng 01/12/2026:** shop mẫu đã có giao diện, API tạo hai đơn độc lập và lưu trạng thái vào SQLite. Có bản xử lý IPN cố ý mắc lỗi và bản đã sửa để so sánh trên dữ liệu mô phỏng. Web hiển thị đầu vào, điều kiện mong đợi, kết quả, liên kết tới dữ liệu đã lưu và mã của hai hàm xử lý. [Báo cáo demo C2–C4](docs/bao-cao-demo-ipn-c2-c4.md) ghi lại các kết quả đã kiểm chứng. Bản C5a cục bộ có ô dán mã, API và lõi dùng B4/B5 đã chốt; [sáu ca B6 với Groq thật](docs/c5a-evaluation.md) đạt 9/18 lượt, nên chưa đủ điều kiện nghiệm thu. [Kết quả A5](docs/a5-llm-smoke.md) chỉ là phép thử kết nối trước đó.

**Hướng sản phẩm đang được nhóm chốt:** web là nơi giám khảo tự thử ô dán mã và Cửa hàng Mây. Một lõi Python sẽ đọc mã như văn bản, che bí mật, đánh số dòng, gọi AI và kiểm tra JSON. Web dùng lõi này trước; CLI và GitHub Actions sẽ dùng lại cùng lõi để rà soát file xử lý IPN khi có pull request nếu đạt mốc 12:00 ngày 02/12. Phản hồi của Hà đã đồng ý hướng này có điều kiện; A8 trong checklist còn chờ Thuận xác nhận. CLI, workflow và lõi AI **chưa có trong repo hiện tại**.

## Bài toán

Theo [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), bên nhận cần kiểm tra chữ ký và đối chiếu `partnerCode`, `orderId`, `amount` với dữ liệu đã lưu. MoMo dùng [HMAC-SHA256](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) để tạo chữ ký. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) khuyến nghị thêm việc kiểm tra trạng thái thanh toán và tránh xử lý lặp một đơn hàng.

Các lỗi trong bản mô phỏng không phản ánh tình trạng của bất kỳ cửa hàng hoặc hệ thống thanh toán thực tế nào.

## Phạm vi sản phẩm

1. **Cửa hàng mẫu (đã có):** server tạo đơn với giá cố định, lưu trạng thái vào SQLite và hiển thị trạng thái trước/sau IPN mô phỏng cho hai bản xử lý.
2. **Hai tình huống lỗi (đã có trong demo nội bộ):** IPN sai chữ ký; IPN được ký hợp lệ bằng khóa giả lập nhưng số tiền không khớp đơn đã lưu. Bản cố ý mắc lỗi xác nhận đơn; bản sửa từ chối.
3. **Rà soát mã bằng AI (bản cục bộ C5a):** người dùng chọn file Python hoặc dán đoạn mã trên web; server che mẫu bí mật, đánh số dòng, gọi Groq và kiểm tra trích dẫn trong JSON trước khi hiển thị. Sáu ca B6 đã được đánh giá nhưng kết quả còn biến động. Nếu đạt mốc, CLI sẽ đọc file Python trong repo và dùng cùng lõi.
4. **Trình bày bằng chứng (đang hoàn thiện):** tách nhận xét AI khỏi kết quả chạy thử shop mẫu. Một bản sửa chỉ được gọi là đã kiểm chứng sau khi chạy lại bài kiểm thử phù hợp.

Kiểm tra IPN lặp và xuất PDF nằm ngoài hai tình huống lỗi chính. CLI + GitHub Actions là hạng mục có mốc cắt: chỉ giới thiệu là chức năng đã có khi workflow thực sự chạy và lưu được Job Summary trên pull request mẫu.

## Cách xử lý mã và dữ liệu

- Phần mô phỏng chỉ chạy mã do nhóm tự viết. Mã người dùng dán vào chỉ được phân tích, không được thực thi. PayGuard không gửi yêu cầu kiểm thử đến URL do người dùng cung cấp.
- Khóa và dữ liệu nhạy cảm phải được che trước khi gửi mã tới dịch vụ AI. Cần nói rõ cho người dùng rằng mã nguồn được gửi tới Groq. Khóa API đặt ở phía máy chủ qua biến môi trường hoặc trong GitHub Actions Secret nếu làm CI; không đưa khóa lên Git, frontend hay log.
- Workflow đề xuất chỉ đọc file như văn bản, không chạy code từ repo được quét; không dùng `pull_request_target` cho pull request không tin cậy.
- `.env.example` chứa giá trị mẫu cho `GROQ_API_KEY`. Tệp `.env` được `.gitignore` loại khỏi Git.
- Script thử gửi một câu do nhóm viết tới Groq. Khi làm chức năng rà soát mã, nhóm cần ghi rõ dữ liệu nào được gửi tới dịch vụ này và che thông tin nhạy cảm trước khi gửi.

## Cấu trúc hiện có

| Đường dẫn | Nội dung hiện tại |
| --- | --- |
| `app/main.py` | Trang shop mẫu và API chạy tình huống IPN nội bộ. |
| `app/db.py` | Lưu đơn hàng và kết quả chạy trong SQLite. |
| `app/ipn_demo.py` | Hai bản xử lý IPN mô phỏng để so sánh. |
| `app/llm_smoke.py` | Thử gọi model `openai/gpt-oss-20b` qua Groq API. |
| `app/analyzer.py` | Lõi C5a: kiểm tra đầu vào, che mẫu bí mật, gọi Groq và xác minh cấu trúc/trích dẫn của phản hồi. |
| CLI / GitHub Actions | Chưa có. Đây là phần C5b/C8 có điều kiện, triển khai sau lõi AI và web. |
| `tests/` | Kiểm thử logic IPN và API shop mẫu. |
| `docs/README.md` | Nguồn tham khảo và tài liệu cần bổ sung. |
| `.env.example` | Tên biến `GROQ_API_KEY` với giá trị mẫu. |
| `.gitignore` | Các tệp môi trường, cache và đầu ra cục bộ không đưa vào Git. |

## Chạy C5a trên máy

Tạo `.env` từ `.env.example`, điền `GROQ_API_KEY` của nhóm ở máy chủ. Cài thư viện và chạy:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --env-file .env
```

Mở `http://127.0.0.1:8000/`. Để báo cáo mang tên file, chọn file Python: trang lấy tên và nội dung từ cùng file, khóa hai ô rồi mới phân tích. Để dán thủ công, bấm **Dán đoạn mã không có file**: báo cáo dùng nhãn `snippet.py`, không gán một tên file chưa kiểm chứng. API là `POST /api/analyze` với JSON `{"file_name":"snippet.py","code":"..."}`. Với tên ca B6, server còn đối chiếu nội dung với fixture tương ứng và trả HTTP 400 nếu không khớp. API nhận tên và code do client gửi nên không thể tự chứng minh một file tùy ý trên máy người dùng có tên đó; ràng buộc cùng nguồn được thực hiện ở giao diện chọn file. Nếu chưa có khóa, API báo chưa cấu hình. Mã được gửi tới Groq sau bước che mẫu bí mật; không đưa mã hoặc khóa thật vào dữ liệu thử công khai. Khi AI trích sai, server thử thêm một lần và vẫn chặn nếu phản hồi không hợp lệ; trang giữ kết quả hợp lệ cho cùng nội dung trong phiên đang mở. Xem [đánh giá C5a](docs/c5a-evaluation.md).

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
