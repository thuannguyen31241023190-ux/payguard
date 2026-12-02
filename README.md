# PayGuard

PayGuard là công cụ rà tĩnh mã xử lý thông báo thanh toán (IPN) của MoMo trong dự án người dùng, không phụ thuộc ngôn ngữ của dự án. Bản thân dịch vụ PayGuard viết bằng Python; ứng dụng được rà có thể dùng Python, JavaScript, TypeScript, Java, Go, PHP, C#, Ruby, Rust, Kotlin, Swift và các ngôn ngữ khác. Nhóm dùng một cửa hàng mẫu để minh họa riêng; PayGuard không phải sản phẩm của MoMo.

**Hiện trạng 03/12/2026:** sản phẩm chính là công cụ rà tĩnh mã xử lý IPN trong repository của người dùng qua CLI `payguard scan`, web hoặc API `POST /api/analyze`. Người dùng không phải viết dự án bằng Python. Dockerfile cho phép chạy PayGuard tách khỏi ứng dụng được rà, nhưng nhóm chưa xác nhận build image trên Docker. Cửa hàng Mây là môi trường minh họa riêng. API demo công khai chưa có xác thực người dùng, nên chỉ dùng với mã được phép chia sẻ. [Hướng dẫn tích hợp](docs/integration.md), [báo cáo demo C2–C4](docs/bao-cao-demo-ipn-c2-c4.md) và [đánh giá C5a](docs/c5a-evaluation.md) ghi cách dùng cùng giới hạn kiểm chứng.

**Luồng sản phẩm:** lập trình viên chọn file xử lý IPN trong repo của họ → PayGuard đọc file như văn bản → nhận diện ngôn ngữ hoặc dùng nhãn được chỉ định → che các mẫu bí mật → gửi mã đã che cho Groq → kiểm tra cấu trúc và trích dẫn → trả quy tắc, dòng mã và mức tin cậy. Có thể ghi JSON đầy đủ khi người dùng chủ động chọn. Kết quả này không chứng nhận mã an toàn và không thay thế test thanh toán.

## Bài toán

Theo [tài liệu IPN của MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), bên nhận cần kiểm tra chữ ký và đối chiếu `partnerCode`, `orderId`, `amount` với dữ liệu đã lưu. MoMo dùng [HMAC-SHA256](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/) để tạo chữ ký. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) khuyến nghị thêm việc kiểm tra trạng thái thanh toán và tránh xử lý lặp một đơn hàng.

Các lỗi trong bản mô phỏng không phản ánh tình trạng của bất kỳ cửa hàng hoặc hệ thống thanh toán thực tế nào.

## Phạm vi sản phẩm

1. **Cửa hàng mẫu (đã có):** server tạo đơn với giá cố định, lưu trạng thái vào SQLite và hiển thị trạng thái trước/sau IPN mô phỏng cho hai bản xử lý.
2. **Hai tình huống lỗi (đã có trong demo nội bộ):** IPN sai chữ ký; IPN được ký hợp lệ bằng khóa giả lập nhưng số tiền không khớp đơn đã lưu. Bản cố ý mắc lỗi xác nhận đơn; bản sửa từ chối.
3. **Rà soát mã bằng AI:** CLI nhận file mã nguồn của dự án người dùng; web/API nhận file hoặc đoạn mã dán. Cả ba dùng cùng lõi che mẫu bí mật, đánh số dòng, gọi Groq và kiểm tra trích dẫn. Hỗ trợ đọc file UTF-8 của nhiều ngôn ngữ, nhưng chất lượng nhận xét theo từng ngôn ngữ cần được đo riêng. Nhận xét là gợi ý cần kiểm chứng, không phải kết quả kiểm thử động.
4. **Trình bày bằng chứng:** giao diện tách nhận xét AI khỏi kết quả chạy thử shop mẫu. Một bản sửa chỉ được gọi là đã kiểm chứng sau khi chạy lại bài kiểm thử phù hợp.

Kiểm tra IPN lặp và xuất PDF nằm ngoài hai tình huống lỗi chính. Workflow của nhóm đọc sáu ca B6 trong PR minh họa [#4](https://github.com/thuannguyen31241023190-ux/payguard/pull/4); kết quả CI phụ thuộc phản hồi Groq và có thể báo lỗi khi trích dẫn không hợp lệ. Chưa có chức năng tự đăng nhận xét lên PR.

## Cách xử lý mã và dữ liệu

- Phần mô phỏng chỉ chạy mã do nhóm tự viết. Mã người dùng dán vào chỉ được phân tích, không được thực thi. PayGuard không gửi yêu cầu kiểm thử đến URL do người dùng cung cấp.
- PayGuard che các mẫu bí mật đã nhận diện rồi **gửi nội dung mã nguồn đã che tới Groq** để phân tích. Bước che không bảo đảm phát hiện mọi bí mật; chỉ dùng mã được phép gửi cho dịch vụ ngoài. Khóa API đặt ở phía máy chủ qua biến môi trường hoặc trong GitHub Actions Secret nếu làm CI; không đưa khóa lên Git, frontend hay log.
- Workflow đề xuất chỉ đọc file như văn bản, không chạy code từ repo được quét; không dùng `pull_request_target` cho pull request không tin cậy.
- `.env.example` chứa giá trị mẫu cho `GROQ_API_KEY`. Tệp `.env` được `.gitignore` loại khỏi Git.
- Script thử kết nối gửi một câu do nhóm viết tới Groq. Luồng rà mã gửi tên file, nhãn ngôn ngữ, nội dung đã che và số dòng; không gửi `answers.json` của bộ kiểm thử B6.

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
| `.github/workflows/project-scan.yml` | Workflow thủ công quét file được chọn hoặc quét sáu ca B6 trên PR cùng repository; ghi Markdown vào Job Summary. Lỗi phân tích làm job thất bại và được ghi trong tóm tắt. |
| `tests/` | Kiểm thử logic IPN và API shop mẫu. |
| `docs/README.md` | Nguồn tham khảo và tài liệu cần bổ sung. |
| `.env.example` | Tên biến `GROQ_API_KEY` với giá trị mẫu. |
| `.gitignore` | Các tệp môi trường, cache và đầu ra cục bộ không đưa vào Git. |

## Chạy web và API trên máy

Yêu cầu Python 3.11 trở lên. Tạo môi trường ảo, tạo `.env` từ `.env.example`, điền `GROQ_API_KEY` ở máy chạy PayGuard, rồi cài thư viện và khởi động:

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --reload --env-file .env
```

Mở `http://127.0.0.1:8000/`. Để báo cáo mang tên file, chọn file mã nguồn: trang lấy tên và nội dung từ cùng file, khóa ô mã rồi mới phân tích. Để dán thủ công, bấm **Dán đoạn mã không có file**, chọn ngôn ngữ: báo cáo dùng nhãn `snippet.txt`, không gán một tên file chưa kiểm chứng. API là `POST /api/analyze` với JSON `{"file_name":"handler.ts","language":"TypeScript","code":"..."}`; trường `language` có thể bỏ qua để tự nhận diện. Với tên ca B6 Python, server còn đối chiếu nội dung với fixture tương ứng và trả HTTP 400 nếu không khớp. API nhận tên và code do client gửi nên không thể tự chứng minh một file tùy ý trên máy người dùng có tên đó; ràng buộc cùng nguồn được thực hiện ở giao diện chọn file. Nếu chưa có khóa, API báo chưa cấu hình. Mã được gửi tới Groq sau bước che mẫu bí mật; không đưa mã hoặc khóa thật vào dữ liệu thử công khai. Khi AI trích sai, server thử thêm một lần và vẫn chặn nếu phản hồi không hợp lệ; trang giữ kết quả hợp lệ cho cùng nội dung trong phiên đang mở. Xem [đánh giá C5a](docs/c5a-evaluation.md).

Trên Render, đặt `GROQ_API_KEY` trong **Environment Variables** của chính Web Service `payguard`, rồi chọn lưu và triển khai lại. `.env` cục bộ và GitHub Actions Secret chỉ dùng trong môi trường tương ứng; chúng không tự cấu hình dịch vụ Render. Ngày 02/12/2026, sau khi cấu hình Render, API và nút phân tích trên web công khai đã trả báo cáo cho `case_03.py`. Xem [nhật ký kiểm tra C5a](docs/c5a-evaluation.md#kiểm-tra-dịch-vụ-render-ngày-02122026).

## Chạy CLI và workflow

Cài gói từ thư mục repo bằng `python -m pip install .`, rồi chạy `payguard scan --root <thư-mục-dự-án> --file <đường-dẫn-tương-đối>`; lặp `--file` để rà nhiều file. CLI chỉ đọc file UTF-8 nằm trong thư mục dự án và từ chối liên kết tượng trưng trỏ ra ngoài. Với phần mở rộng không nhận diện được, thêm `--language`. Ví dụ trên PowerShell:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install .
& ".\.venv\Scripts\payguard.exe" scan --root . --file b5_b6/cases/case_01.py --summary payguard-summary.md
```

`--summary` ghi Markdown gồm file, dòng, nhận định, trích đoạn, lý do, mức tin cậy và lỗi của từng file; `--output` ghi JSON đầy đủ. Cả hai loại báo cáo có thể chứa mã nguồn, nên giữ ở nơi phù hợp với quyền truy cập của dự án. Mã thoát 2 nghĩa là có file không đọc hoặc không phân tích được; mã 1 khi dùng `--fail-on-findings` và có phát hiện. Không diễn giải báo cáo trống là xác nhận an toàn. Workflow mẫu cho repository khác nằm trong [hướng dẫn tích hợp](docs/integration.md); workflow của nhóm đặt khóa tại GitHub Secret `GROQ_API_KEY`, dùng quyền `contents: read` và không dùng `pull_request_target`.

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

## Công nghệ, tài sản và nguồn dữ liệu

| Thành phần | Cách dùng và nguồn |
| --- | --- |
| Ngôn ngữ và hạ tầng | Python 3.11+; web/API dùng FastAPI và Uvicorn; lưu đơn mô phỏng bằng SQLite trong thư viện chuẩn Python; giao diện là HTML, CSS và JavaScript thuần; GitHub Actions chạy CLI; Render phục vụ bản web công khai. Dockerfile dùng `python:3.13-slim` nhưng chưa được build kiểm chứng. |
| Thư viện mã nguồn mở | `fastapi`, `uvicorn`, `httpx`, `groq` và `python-dotenv` trong `requirements.txt`; `pydantic` được FastAPI sử dụng cho dữ liệu API. Phiên bản cụ thể được môi trường cài đặt giải quyết khi chạy; repository hiện chưa khóa phiên bản bằng lockfile. |
| Công cụ AI | Groq API chạy `openai/gpt-oss-20b` cho Python và `openai/gpt-oss-120b` cho ngôn ngữ khác. Nhóm cũng dùng OpenAI Codex để hỗ trợ viết và rà mã, tài liệu; kết quả được nhóm kiểm tra bằng test và các ca mô phỏng. Các nhận định do mô hình tạo ra trên mã người dùng luôn phải được kiểm tra lại. |
| Tài sản có sẵn và nguồn tham khảo | Không có ảnh, bộ mã nền hoặc dữ liệu giao dịch của BTC trong repository. Tài liệu [MoMo IPN](https://developers.momo.vn/v3/vi/docs/payment/api/result-handling/notification/), [chữ ký MoMo](https://developers.momo.vn/v3/vi/docs/payment/api/other/signature/), [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Third_Party_Payment_Gateway_Integration_Cheat_Sheet.html) và [Groq](https://console.groq.com/docs/overview) được dùng làm nguồn tham khảo, không được sao chép thành dữ liệu sản phẩm. |
| Dữ liệu demo và kiểm thử | Cửa hàng Mây, đơn hàng, IPN, khóa ký mô phỏng và sáu file B6 do nhóm tạo để thử. SQLite chỉ lưu các đơn demo tại máy chủ đang chạy. `answers.json` là đáp án nội bộ của nhóm và không gửi cho Groq. Không dùng thông tin thanh toán hoặc mã nguồn của khách hàng thật. |

Mã nguồn chọn để rà được gửi tới Groq sau bước che mẫu bí mật, kèm tên file và số dòng. Người dùng cần tự xác nhận quyền chia sẻ mã đó; không nhập khóa thật hoặc dữ liệu nhạy cảm vào bản web công khai. Khóa Groq chỉ đặt trong biến môi trường/secret, `.env` bị Git và Docker bỏ qua. [Báo cáo S1–S5](docs/s1-s5-safety.md) ghi các phép kiểm tra về khóa và giới hạn của bước che.

Xem [kế hoạch kiểm thử](tests/README.md) và [chỉ mục tài liệu](docs/README.md) để theo dõi việc triển khai.
