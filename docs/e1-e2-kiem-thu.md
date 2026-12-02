# E1–E2 — Biên bản kiểm thử (Hà)

Ngày thử: 02/12/2026 · Bản thử: nhánh `kiem-thu` (prompt của Thuận + khung JSON, sửa lỗi che nhầm, sửa lõi phân tích ngày 03/12; 30/30 kiểm thử tự động đạt) · Web công khai: https://payguard-ctok.onrender.com/

Đáp án độc lập của 6 ca B6 ở `b5_b6/answers.json`, đã kiểm chứng bằng `python b5_b6\verify_ground_truth.py` (chạy thật 8 IPN mô phỏng; khớp đáp án). Nhận định AI là phân tích tĩnh; kết quả Cửa hàng Mây là kiểm thử động trên mã mô phỏng do nhóm viết.

## E1. Kiểm thử chức năng

### E1.1 Cửa hàng Mây — 6 tình huống trên web công khai

Cách thử: mở trang, mục **Chọn tình huống và chạy thử**, chọn từng dòng trong ô **Dữ liệu IPN cần kiểm tra**, bấm **Tạo hai đơn và kiểm thử**, ghi trạng thái hai đơn ở mục **3. Kết quả thực tế sau khi chạy mã**.

| # | Tình huống | Mong đợi: bản lỗi | Mong đợi: bản sửa | Thực tế bản lỗi | Thực tế bản sửa | Đạt? |
|---|---|---|---|---|---|---|
| 1 | Thiếu chữ ký | PAID | PENDING, từ chối | PAID | PENDING, từ chối | Đạt |
| 2 | Chữ ký sai định dạng | PAID | PENDING, từ chối | PAID | PENDING, từ chối | Đạt |
| 3 | Chữ ký sai giá trị | PAID | PENDING, từ chối | PAID | PENDING, từ chối | Đạt |
| 4 | Chữ ký hợp lệ nhưng số tiền không khớp | PAID | PENDING, từ chối | PAID | PENDING, từ chối | Đạt |
| 5 | Chữ ký hợp lệ nhưng mã đơn không khớp | PAID | PENDING, từ chối | PAID | PENDING, từ chối | Đạt |
| 6 | Chữ ký và dữ liệu đều hợp lệ | PAID | PAID | PAID | PAID, chấp nhận | Đạt |

Tải lại trang sau tình huống 6: kết quả lần thử gần nhất có còn hiển thị (đọc lại từ SQLite)? ☐ Không ☒ Có

### E1.2 Sáu ca B6 qua lõi sản phẩm (tự động)

Lệnh: `python -m b5_b6.run_e1 --runs 3`. Lệnh gọi đúng `app/analyzer.py` (cùng đường với web và CLI), mỗi ca 3 lần, chấm với đáp án.

| Ca | Loại | Trước sửa | Sau sửa | Ghi chú sau sửa |
|---|---|---|---|---|
| case_01 | Thiếu xác minh chữ ký | 1/3 | **3/3** | Trước sửa: 2 lượt lỗi `invalid_response` ("Nhận định sai cấu trúc: F1"). Sau sửa: R2 mức high, dòng 22 |
| case_02 | Thiếu đối chiếu số tiền, đối tác | 3/3 | 3/3 | R4 (dòng 20) và R5 (dòng 25), mức high |
| case_03 | An toàn | 2/3 | 2/3 | 1 lượt báo nhầm R1 (medium, dòng 20); mã đã chặn thiếu trường bằng `try/except KeyError` |
| case_04 | Thiếu ngữ cảnh | 3/3 | 3/3 | Chỉ nêu R6 mức medium kèm thiếu ngữ cảnh, không kết luận chắc |
| case_05 | Thiếu kiểm tra resultCode | 3/3 | 3/3 | R6 đúng dòng 27, mức high |
| case_06 | Lỗi tinh vi về chữ ký | 1/3 | **2/3** | Lượt trượt vẫn nêu R2 nhưng chỉ dòng 30, ngoài khoảng 14–22 của đáp án |
| **Tổng** | | **13/18** | **16/18** | Sau sửa: 0 lỗi cấu trúc, 1 báo nhầm, 1 chỉ sai vị trí |

Kết quả từng lần: `b5_b6/results_e1_truoc_sua/` (13/18, trước sửa), `b5_b6/results_e1_sau_sua_lan1/` (9/18) và `b5_b6/results_e1/` (16/18, kết quả chính thức). Lần chạy giữa có 7 lượt lỗi kết nối tạm thời tới Groq (`service_error`), xảy ra trước khi AI trả lời; chạy riêng case_01 sau đó và chạy lại toàn bộ thì không tái diễn. 11 lượt có câu trả lời của lần đó đạt 9 lượt và không có lỗi cấu trúc. Thời gian mỗi lượt từ 3 đến 41 giây, vẫn dưới mức chờ 60 giây của trang web.

### E1.3 Sáu ca B6 trên web công khai (thủ công, mỗi ca 1 lần)

Cách thử: mục **Nhận định AI trên mã nguồn của bạn** → **Chọn file mã nguồn để phân tích** → chọn `b5_b6/cases/case_0x.py` → **Phân tích code**. So với bảng đáp án trong `answers.json`.

Lần thử ngày 02/12, khi web **chưa** deploy bản sửa lõi: đúng 2/6 ca. Bảng này giữ làm bằng chứng trước khi sửa; sau khi deploy sẽ thử lại 6 ca và thêm bảng mới.

| Ca | Web trả về (quy tắc · dòng · mức chắc chắn) hoặc thông báo lỗi | Đúng đáp án? | Ghi chú giao diện |
|---|---|---|---|
| case_01 | Lỗi: "AI trả kết quả không đúng hợp đồng B4: limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1" | Không (không có kết quả) | Báo lỗi rõ, có chỉ sang Cửa hàng Mây; câu "Cửa hàng Mây bên dưới vẫn dùng được." dính liền sau lỗi, nên tách dòng |
| case_02 | Lỗi: "limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1; Nhận định sai cấu trúc: F2" | Không (không có kết quả) | Như case_01 |
| case_03 | Không có nhận định; "Không thấy dấu hiệu thiếu kiểm tra theo R1–R6 trong phạm vi đoạn mã" | Đúng | Rõ nhãn "Phân tích tĩnh", mục Giới hạn, lời nhắc người phát triển kiểm tra |
| case_04 | Lỗi: "limitations thiếu câu 'chưa chạy thử'" | Không (không có kết quả) | Như case_01 |
| case_05 | R6_RESULTCODE · dòng 27 · high | Đúng | Thẻ nhận định đủ quy tắc, dòng, mức, trích dẫn, lý do, gợi ý. Gợi ý so với chuỗi "0"/"9000", cần người dùng tự kiểm tra kiểu dữ liệu |
| case_06 | Lỗi: "limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1" | Không (không có kết quả) | Như case_01 |

### E1.4 CLI

Lệnh: `python -m app.cli scan --root b5_b6\cases --file case_01.py --file case_03.py --output b5_b6\results_e1\cli_scan.json`

Kết quả in ra: `PayGuard: case_01.py: invalid_response` (mã thoát 2). CLI dừng ngay ở case_01 nên chưa quét tới case_03. Cùng lỗi cấu trúc với 2 lượt case_01 ở E1.2 trước sửa. Chưa chạy lại CLI sau khi sửa lõi.

### E1.5 Lỗi phát hiện và tình trạng

| # | Mô tả lỗi | Cách tái hiện | Mức độ | Tình trạng |
|---|---|---|---|---|
| 1 | Lõi trả `invalid_response` dù nhận định của AI đúng: 2/3 lượt case_01 ở E1.2, lần chạy CLI và 4/6 ca trên web (E1.3). Nguyên nhân: (a) khi Groq báo lỗi schema ở lần đầu, `_request_review` thử lại ở chế độ `json_object` nhưng không đưa schema vào prompt, nên AI tự đặt tên trường; (b) chỉ cần AI viết lệch câu giới hạn "chưa chạy thử" là cả báo cáo bị từ chối. | Bảng E1.2 trước sửa, E1.3 | Chặn demo | **Đã sửa** trong `app/analyzer.py`: lần thử lại gửi kèm schema; chương trình tự thêm câu giới hạn phân tích tĩnh nếu AI bỏ sót. Thêm 2 test (30/30 đạt). Sau sửa: 16/18, 0 lỗi cấu trúc. Web cần deploy lại để áp dụng |
| 2 | CLI dừng ở file lỗi đầu tiên, các file sau không được quét | Lệnh CLI ở E1.4 | Nên sửa | Chưa sửa: nên báo lỗi file đó rồi quét tiếp |
| 3 | AI đôi khi gán nhầm R1 hoặc chỉ sai dòng (sau sửa: case_03 1/3 báo nhầm R1, case_06 1/3 chỉ dòng 30) | Bảng E1.2 | Ghi nhận | Nêu trung thực trên slide |
| 4 | Câu "Cửa hàng Mây bên dưới vẫn dùng được." dính liền sau thông báo lỗi | E1.3 | Nên sửa | **Đã sửa** trong `app/demo_page.html`: thêm dấu chấm khi thông báo lỗi chưa có dấu kết câu |

## E2. Dùng thử như giám khảo

Người thử chỉ được dùng link và hướng dẫn, không hỏi nhóm. Mỗi thiết bị làm đủ 5 bước.

| Bước | Việc giám khảo làm | Máy khác, trình duyệt ẩn danh | Điện thoại |
|---|---|---|---|
| 1 | Mở link, trang hiện trong vòng 1 phút (Render có thể khởi động chậm lần đầu) | ☐ | ☐ |
| 2 | Hiểu trang có hai phần: nhận định AI và Cửa hàng Mây | ☐ | ☐ |
| 3 | Chạy một tình huống Cửa hàng Mây, đọc được bản lỗi PAID, bản sửa PENDING | ☐ | ☐ |
| 4 | Dán một đoạn mã (ví dụ nội dung `case_01.py`), bấm Phân tích code, đọc được nhận định | ☐ | ☐ |
| 5 | Thấy rõ thông báo mã được gửi tới Groq và nhãn "phân tích tĩnh" | ☐ | ☐ |

Thông tin thiết bị: máy khác — _(hệ điều hành, trình duyệt)_; điện thoại — _(máy, trình duyệt)_.

Chỗ phải đoán hoặc khó hiểu (ghi nguyên văn suy nghĩ của người thử):

-

**Kết luận E2:** ☐ Làm được từ link mà không cần hỏi nhóm ☐ Chưa — cần sửa: _(ghi rõ)_
