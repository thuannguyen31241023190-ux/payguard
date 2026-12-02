# Tích hợp PayGuard vào dự án của bạn

PayGuard rà **mã xử lý IPN của chính dự án bạn**, dù dự án viết bằng Python, TypeScript, Java, Go, PHP, C# hoặc ngôn ngữ khác. Bạn không cần chạy Cửa hàng Mây. Công cụ đọc file như văn bản, không import hay thực thi file được quét và không gửi request tới URL có trong file. Đây là phân tích tĩnh; hãy kiểm tra lại từng nhận xét và viết test cho bản sửa. PayGuard tự viết bằng Python nhưng ứng dụng của bạn không cần dùng Python.

## Chạy trên máy của lập trình viên

1. Nếu dùng CLI, tạo môi trường Python 3.11+ **riêng cho PayGuard**, không thêm Python vào dự án của bạn. Clone [repository công khai](https://github.com/thuannguyen31241023190-ux/payguard) rồi chạy `python -m pip install <đường-dẫn-đến-payguard>`. Có thể cài wheel `payguard_ipn-0.2.0-py3-none-any.whl` do nhóm cung cấp bằng `python -m pip install <đường-dẫn-wheel>`. Nhóm chưa xuất bản lên PyPI.
2. Đặt `GROQ_API_KEY` trong biến môi trường của máy chạy. Đừng đưa khóa vào mã hoặc Git. PayGuard gửi nội dung file sau bước che mẫu bí mật tới Groq; chỉ chọn mã được phép chia sẻ.
3. Từ thư mục gốc của **dự án của bạn**, chạy `payguard scan --file src/payment/momo_ipn.ts` hoặc đường dẫn file thật của bạn. Có thể lặp `--file` để quét nhiều file. PayGuard nhận diện ngôn ngữ theo đuôi file; nếu đuôi lạ, thêm `--language "Tên ngôn ngữ"`. Chỉ truyền file mã nguồn UTF-8 và đường dẫn tương đối nằm trong dự án; công cụ từ chối file ngoài thư mục gốc, kể cả liên kết tượng trưng trỏ ra ngoài.
4. Đọc quy tắc R1–R6, số dòng và mức tin cậy trên terminal. Muốn giữ báo cáo JSON đầy đủ, thêm `--output payguard-report.json` rồi giữ file này ở nơi riêng tư: báo cáo có thể chứa trích đoạn mã. Thêm `--fail-on-findings` nếu muốn CI trả mã 1 khi có phát hiện. Mã 2 là lỗi đọc file hoặc phân tích; không nên diễn giải là “không có lỗi”.

Ví dụ Windows PowerShell:

```powershell
$env:GROQ_API_KEY = "<khóa-của-bạn>"
payguard scan --root . --file src/payment/momo_ipn.ts --output payguard-report.json
```

Tên file được lấy từ chính đường dẫn mà CLI đọc. Kết quả gắn lại đường dẫn tương đối của dự án. File người dùng không được chạy; Groq chỉ nhận văn bản đã che theo các mẫu hiện hỗ trợ. Bước che không bảo đảm loại hết mọi bí mật.

PayGuard dùng model 20B cho Python theo bộ ca đã có, và model 120B cho các ngôn ngữ khác. Đây là lựa chọn kỹ thuật hiện tại, không phải bằng chứng chất lượng đồng đều. Bản thử thực tế đã nhận báo cáo hợp lệ cho ví dụ JavaScript, TypeScript, Go, Java, C# và PHP; đây chỉ là phép thử đường chạy với đoạn mã nhỏ, chưa đo độ đúng của từng nhận định hay mọi framework. Groq có thể trả lỗi hạn mức hoặc không tạo được báo cáo hợp lệ; khi đó CLI trả mã 2 và không công bố phát hiện.

## Dùng API mà không cài Python vào dự án

Trên máy có Docker, từ repository PayGuard chạy `docker build -t payguard .` rồi `docker run --rm -p 8000:8000 --env-file .env payguard`. Máy chạy PayGuard cần khóa Groq trong `.env`; `.dockerignore` không chép file này vào image. Dự án của bạn gọi HTTP `POST http://localhost:8000/api/analyze`, gửi JSON gồm `file_name`, `code` và tùy chọn `language`. Ví dụ:

```json
{"file_name":"momo_ipn.ts","language":"TypeScript","code":"order.status = 'PAID';"}
```

Mọi ngôn ngữ có thể gửi HTTP đều dùng được API này. `language` có thể bỏ trống để tự nhận diện theo đuôi file. File đuôi lạ nên có nhãn ngôn ngữ cụ thể. **API demo công khai hiện chưa có xác thực người dùng**; rate limit trong bộ nhớ không thay thế xác thực hay hạn mức theo tài khoản. Không dùng bản demo như dịch vụ production cho mã riêng tư. Nếu tự triển khai, đặt sau cổng xác thực và chỉ cho phép người được ủy quyền truy cập. Dockerfile đã được thêm nhưng chưa kiểm thử build image trên máy này vì chưa cài Docker.

## Chạy trên nhánh tin cậy bằng GitHub Actions

Tạo `.github/workflows/payguard.yml` trong repository của **bạn**. Ví dụ bên dưới pin phiên bản đa ngôn ngữ ở commit `1df84d72c6c44373858bcc725932fc321f056bf1`. Thay `src/payment/momo_ipn.ts` bằng file thật. Tạo repository secret `GROQ_API_KEY` trong repository của bạn. PayGuard hiện là repo công khai nên không cần token đọc repo riêng.

```yaml
name: PayGuard project scan
on:
  workflow_dispatch:
  push:
    branches: [main]
permissions:
  contents: read
jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
        with:
          persist-credentials: false
      - uses: actions/setup-python@v6
        with:
          python-version: '3.13'
      - uses: actions/checkout@v6
        with:
          repository: thuannguyen31241023190-ux/payguard
          ref: 1df84d72c6c44373858bcc725932fc321f056bf1
          path: .payguard-tool
          persist-credentials: false
      - run: python -m pip install ./.payguard-tool
      - name: Review project IPN file
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
        run: payguard scan --root . --file src/payment/momo_ipn.ts --fail-on-findings
```

Mẫu này quét file trong repository đang chạy workflow, không phải fixture của PayGuard. Chỉ dùng trên nhánh có người quản lý tin cậy: workflow có secret và cài công cụ bằng `pip`. Không dùng `pull_request_target` để chạy mã từ pull request bên ngoài. Chưa có dịch vụ SaaS hay cơ chế tự động nhận xét trên pull request. Workflow `project-scan.yml` trong repo PayGuard dùng chính cách quét file đã chọn để nhóm tự kiểm chứng CLI.

## Thuật ngữ

- **CLI**: lệnh chạy từ terminal; ở đây là `payguard scan`.
- **Phân tích tĩnh**: đọc mã để tìm dấu hiệu lỗi mà không chạy chương trình.
- **IPN**: thông báo kết quả thanh toán gửi từ MoMo tới máy chủ của cửa hàng.
- **Fixture**: dữ liệu thử do nhóm tạo; chỉ dùng trong demo và kiểm thử nội bộ.
- **GitHub Actions Secret**: nơi lưu khóa cho workflow, không đưa giá trị vào YAML.

PR minh họa: [kết quả quét sáu ca B6](https://github.com/thuannguyen31241023190-ux/payguard/pull/4). Báo cáo CI là gợi ý rà mã tĩnh; cần đối chiếu bằng kiểm thử.
