# PayGuard

PayGuard là công cụ rà tĩnh mã xử lý thông báo thanh toán (IPN) của MoMo trong dự án người dùng, không phụ thuộc ngôn ngữ của dự án. Bản thân dịch vụ PayGuard viết bằng Python; ứng dụng được rà có thể dùng Python, JavaScript, TypeScript, Java, Go, PHP, C#, Ruby, Rust, Kotlin, Swift và các ngôn ngữ khác. Nhóm dùng một cửa hàng mẫu để minh họa riêng; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng 02/12/2026:** sản phẩm chính là công cụ rà tĩnh mã xử lý IPN trong repository của người dùng qua CLI `payguard scan`, web hoặc API `POST /api/analyze`. Các luồng này đọc mã như văn bản và truyền nhãn ngôn ngữ cho mô hình AI. Người dùng không phải viết dự án bằng Python; Dockerfile cho phép chạy PayGuard tách khỏi ứng dụng nhưng chưa được build thử trên máy này. Cửa hàng Mây là môi trường minh họa riêng. API demo công khai hiện chưa có xác thực người dùng, nên không dùng cho mã riêng tư như dịch vụ production. [Hướng dẫn tích hợp](docs/integration.md) nêu cách cài và sử dụng. [Báo cáo demo C2–C4](docs/bao-cao-demo-ipn-c2-c4.md) và [đánh giá C5a](docs/c5a-evaluation.md) là bằng chứng lịch sử cho các giai đoạn trước.

**Luồng sản phẩm:** lập trình viên chọn file xử lý IPN trong repo của họ → PayGuard đọc file như văn bản → nhận diện ngôn ngữ hoặc dùng nhãn được chỉ định → che các mẫu bí mật → gửi mã đã che cho Groq → kiểm tra cấu trúc và trích dẫn → trả quy tắc, dòng mã và mức tin cậy. Có thể ghi JSON đầy đủ khi người dùng chủ động chọn. Kết quả này không chứng nhận mã an toàn và không thay thế test thanh toán.

## Bài toán

Theo [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), bên nhận cần kiểm tra chữ ký và đối chiếu `partnerCode`, `orderId`, `amount` với dữ liệu đã lưu. MoMo dùng [HMAC-SHA256](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) để tạo chữ ký. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) khuyến nghị thêm việc kiểm tra trạng thái thanh toán và tránh xử lý lặp một đơn hàng.

Các lỗi trong bản mô phỏng không phản ánh tình trạng của bất kỳ cửa hàng hoặc hệ thống thanh toán thực tế nào.

## Phạm vi sản phẩm

1. **Cửa hàng mẫu (đã có):** server tạo đơn với giá cố định, lưu trạng thái vào SQLite và hiển thị trạng thái trước/sau IPN mô phỏng cho hai bản xử lý.
2. **Hai tình huống lỗi (đã có trong demo nội bộ):** IPN sai chữ ký; IPN được ký hợp lệ bằng khóa giả lập nhưng số tiền không khớp đơn đã lưu. Bản cố ý mắc lỗi xác nhận đơn; bản sửa từ chối.
3. **Rà soát mã bằng AI:** CLI nhận file mã nguồn của dự án người dùng; web/API nhận file hoặc đoạn mã dán. Cả ba dùng cùng lõi che mẫu bí mật, đánh số dòng, gọi Groq và kiểm tra trích dẫn. Hỗ trợ đọc file UTF-8 của nhiều ngôn ngữ, nhưng chất lượng nhận xét theo từng ngôn ngữ cần được đo riêng. Nhận xét là gợi ý cần kiểm chứng, không phải kết quả kiểm thử động.
4. **Trình bày bằng chứng (đang hoàn thiện):** tách nhận xét AI khỏi kết quả chạy thử shop mẫu. Một bản sửa chỉ được gọi là đã kiểm chứng sau khi chạy lại bài kiểm thử phù hợp.

Kiểm tra IPN lặp và xuất PDF nằm ngoài hai tình huống lỗi chính. Workflow của nhóm đã chạy thành công trên fixture nội bộ; chưa có bằng chứng workflow quét một repository người dùng thật hoặc tạo nhận xét trên pull request.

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
| `app/cli.py`, `app/languages.py` | CLI quét file mã nguồn được chọn và nhận diện ngôn ngữ. |
| `Dockerfile` | Chạy web/API PayGuard như một dịch vụ riêng, không cần Python trong dự án được rà. |
| `.github/workflows/trusted-static-smoke.yml` | Workflow thủ công của nhóm, chỉ quét fixture nội bộ. |
| `.github/workflows/project-scan.yml` | Workflow thủ công quét file được chọn trong repo nhóm; lỗi CLI làm job thất bại. Chưa có pull request demo đạt tiêu chí C8. |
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

Mở `http://127.0.0.1:8000/`. Để báo cáo mang tên file, chọn file mã nguồn: trang lấy tên và nội dung từ cùng file, khóa ô mã rồi mới phân tích. Để dán thủ công, bấm **Dán đoạn mã không có file**, chọn ngôn ngữ: báo cáo dùng nhãn `snippet.txt`, không gán một tên file chưa kiểm chứng. API là `POST /api/analyze` với JSON `{"file_name":"handler.ts","language":"TypeScript","code":"..."}`; trường `language` có thể bỏ qua để tự nhận diện. Với tên ca B6 Python, server còn đối chiếu nội dung với fixture tương ứng và trả HTTP 400 nếu không khớp. API nhận tên và code do client gửi nên không thể tự chứng minh một file tùy ý trên máy người dùng có tên đó; ràng buộc cùng nguồn được thực hiện ở giao diện chọn file. Nếu chưa có khóa, API báo chưa cấu hình. Mã được gửi tới Groq sau bước che mẫu bí mật; không đưa mã hoặc khóa thật vào dữ liệu thử công khai. Khi AI trích sai, server thử thêm một lần và vẫn chặn nếu phản hồi không hợp lệ; trang giữ kết quả hợp lệ cho cùng nội dung trong phiên đang mở. Xem [đánh giá C5a](docs/c5a-evaluation.md).

Trên Render, đặt `GROQ_API_KEY` trong **Environment Variables** của chính Web Service `payguard`, rồi chọn lưu và triển khai lại. `.env` cục bộ và GitHub Actions Secret chỉ dùng trong môi trường tương ứng; chúng không tự cấu hình dịch vụ Render. Ngày 02/12/2026, sau khi cấu hình Render, API và nút phân tích trên web công khai đã trả báo cáo cho `case_03.py`. Xem [nhật ký kiểm tra C5a](docs/c5a-evaluation.md#kiểm-tra-dịch-vụ-render-ngày-02122026).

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
