# Tích hợp PayGuard vào dự án Python

PayGuard rà **mã xử lý IPN của chính dự án bạn**. Bạn không cần chạy Cửa hàng Mây. Công cụ đọc file như văn bản, không import hay thực thi file được quét và không gửi request tới URL có trong file. Đây là phân tích tĩnh; hãy kiểm tra lại từng nhận xét và viết test cho bản sửa.

## Chạy trên máy của lập trình viên

1. Tạo môi trường Python 3.11+ riêng cho công cụ. Nếu có quyền đọc repository nhóm, clone PayGuard rồi chạy `python -m pip install <đường-dẫn-đến-payguard>`. Có thể cài wheel `payguard_ipn-0.1.0-py3-none-any.whl` do nhóm cung cấp bằng `python -m pip install <đường-dẫn-wheel>`. Repository hiện là private và nhóm chưa xuất bản lên PyPI.
2. Đặt `GROQ_API_KEY` trong biến môi trường của máy chạy. Đừng đưa khóa vào mã hoặc Git. PayGuard gửi nội dung file sau bước che mẫu bí mật tới Groq; chỉ chọn mã được phép chia sẻ.
3. Từ thư mục gốc của **dự án của bạn**, chạy `payguard scan --file src/payment/momo_ipn.py`. Có thể lặp `--file` để quét nhiều file. Chỉ truyền đường dẫn tương đối nằm trong dự án; công cụ từ chối file ngoài thư mục gốc, kể cả liên kết tượng trưng trỏ ra ngoài.
4. Đọc quy tắc R1–R6, số dòng và mức tin cậy trên terminal. Muốn giữ báo cáo JSON đầy đủ, thêm `--output payguard-report.json` rồi giữ file này ở nơi riêng tư: báo cáo có thể chứa trích đoạn mã. Thêm `--fail-on-findings` nếu muốn CI trả mã 1 khi có phát hiện. Mã 2 là lỗi đọc file hoặc phân tích; không nên diễn giải là “không có lỗi”.

Ví dụ Windows PowerShell:

```powershell
$env:GROQ_API_KEY = "<khóa-của-bạn>"
payguard scan --root . --file src/payment/momo_ipn.py --output payguard-report.json
```

Tên file được lấy từ chính đường dẫn mà CLI đọc. Kết quả gắn lại đường dẫn tương đối của dự án. File người dùng không được chạy; Groq chỉ nhận văn bản đã che theo các mẫu hiện hỗ trợ. Bước che không bảo đảm loại hết mọi bí mật.

## Chạy trên nhánh tin cậy bằng GitHub Actions

Tạo `.github/workflows/payguard.yml` trong repository của **bạn**. Ví dụ pin phiên bản CLI đã kiểm thử ở commit `32422c3349935adfd406c24840c53bcf3fb5f823`; thay `src/payment/momo_ipn.py` bằng file thật. Tạo repository secrets `GROQ_API_KEY` và `PAYGUARD_READ_TOKEN` trong repository của bạn. Token thứ hai chỉ cần quyền đọc repository PayGuard private. Nếu nhóm phát hành wheel ở nơi runner có quyền tải, có thể cài wheel và bỏ token này.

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
          ref: 32422c3349935adfd406c24840c53bcf3fb5f823
          path: .payguard-tool
          token: ${{ secrets.PAYGUARD_READ_TOKEN }}
          persist-credentials: false
      - run: python -m pip install ./.payguard-tool
      - name: Review project IPN file
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
        run: payguard scan --root . --file src/payment/momo_ipn.py --fail-on-findings
```

Mẫu này quét file trong repository đang chạy workflow, không phải fixture của PayGuard. Chỉ dùng trên nhánh có người quản lý tin cậy: workflow có secret và cài công cụ bằng `pip`. Không dùng `pull_request_target` để chạy mã từ pull request bên ngoài. Chưa có dịch vụ SaaS hay cơ chế tự động nhận xét trên pull request. Workflow `project-scan.yml` trong repo PayGuard dùng chính cách quét file đã chọn để nhóm tự kiểm chứng CLI.

## Thuật ngữ

- **CLI**: lệnh chạy từ terminal; ở đây là `payguard scan`.
- **Phân tích tĩnh**: đọc mã để tìm dấu hiệu lỗi mà không chạy chương trình.
- **IPN**: thông báo kết quả thanh toán gửi từ MoMo tới máy chủ của cửa hàng.
- **Fixture**: dữ liệu thử do nhóm tạo; chỉ dùng trong demo và kiểm thử nội bộ.
- **GitHub Actions Secret**: nơi lưu khóa cho workflow, không đưa giá trị vào YAML.
