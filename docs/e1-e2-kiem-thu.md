# E1–E2 — Biên bản kiểm thử (Hà)

Ngày thử: 02/12/2026 · Bản thử: nhánh `kiem-thu` (prompt của Thuận + khung JSON, sửa lỗi che nhầm, sửa lõi phân tích và sửa giao diện sau E2 ngày 03/12; 31/31 kiểm thử tự động đạt) · Web công khai: https://payguard-ctok.onrender.com/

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

Lần thử ngày 02/12, khi web **chưa** deploy bản sửa lõi: đúng 2/6 ca. Bảng này giữ làm bằng chứng trước khi sửa; kết quả sau khi deploy ở bảng tiếp theo.

| Ca | Web trả về (quy tắc · dòng · mức chắc chắn) hoặc thông báo lỗi | Đúng đáp án? | Ghi chú giao diện |
|---|---|---|---|
| case_01 | Lỗi: "AI trả kết quả không đúng hợp đồng B4: limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1" | Không (không có kết quả) | Báo lỗi rõ, có chỉ sang Cửa hàng Mây; câu "Cửa hàng Mây bên dưới vẫn dùng được." dính liền sau lỗi, nên tách dòng |
| case_02 | Lỗi: "limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1; Nhận định sai cấu trúc: F2" | Không (không có kết quả) | Như case_01 |
| case_03 | Không có nhận định; "Không thấy dấu hiệu thiếu kiểm tra theo R1–R6 trong phạm vi đoạn mã" | Đúng | Rõ nhãn "Phân tích tĩnh", mục Giới hạn, lời nhắc người phát triển kiểm tra |
| case_04 | Lỗi: "limitations thiếu câu 'chưa chạy thử'" | Không (không có kết quả) | Như case_01 |
| case_05 | R6_RESULTCODE · dòng 27 · high | Đúng | Thẻ nhận định đủ quy tắc, dòng, mức, trích dẫn, lý do, gợi ý. Gợi ý so với chuỗi "0"/"9000", cần người dùng tự kiểm tra kiểu dữ liệu |
| case_06 | Lỗi: "limitations thiếu câu 'chưa chạy thử'; Nhận định sai cấu trúc: F1" | Không (không có kết quả) | Như case_01 |

**Sau khi deploy bản sửa (03/12), mỗi ca 1 lần: đúng 6/6, không ca nào báo lỗi.** Đã kiểm tra web chạy bản mới bằng cách tìm `test(reason)` trong mã nguồn trang.

| Ca | Web trả về (quy tắc · dòng · mức chắc chắn) | Đúng đáp án? | Ghi chú |
|---|---|---|---|
| case_01 | R2_SIGNATURE · dòng 22 · medium | Đúng | Trích dẫn là dòng gán PAID, lý do "không có bước kiểm tra chữ ký nào trước đó" |
| case_02 | R4_PARTNER · dòng 20 · high; R5_AMOUNT · dòng 24 · high | Đúng | Trích dẫn của R4 là dòng lấy đơn, chưa phải dòng nói về đối tác |
| case_03 | Không có nhận định | Đúng | Không báo nhầm |
| case_04 | R6_RESULTCODE · dòng 11 · medium | Đúng | Tóm tắt nêu rõ không thấy chi tiết hàm `verify_notification`, không kết luận chắc |
| case_05 | R6_RESULTCODE · dòng 27 · high | Đúng | Gợi ý dùng `int(payload.get("resultCode", -1)) in (0, 9000)` |
| case_06 | R2_SIGNATURE · dòng 14 · high; R1_FIELDS · dòng 22 · medium | Đúng (R2) | R2 nêu đúng chữ ký thiếu thì bỏ qua xác minh; R1 là nhận định thừa, ngoài đáp án (lỗi #3) |

Giao diện: mọi ca đều hiện nhãn "Phân tích tĩnh", mục Giới hạn có câu "chưa chạy thử chương trình" và lời nhắc người phát triển kiểm tra.

### E1.4 CLI

Lệnh: `python -m app.cli scan --root b5_b6\cases --file case_01.py --file case_03.py --output b5_b6\results_e1\cli_scan.json`

Trước sửa lõi (02/12): `PayGuard: case_01.py: invalid_response` (mã thoát 2). CLI dừng ngay ở case_01 nên chưa quét tới case_03.

Sau sửa lõi (03/12): quét đủ hai file, đúng đáp án cả hai. Báo cáo lưu ở `b5_b6/results_e1/cli_scan.json`.

```
PayGuard: case_01.py: 1 phát hiện; chỉ phân tích tĩnh, chưa chạy thử.
  R2_SIGNATURE · dòng 22 · high
PayGuard: case_03.py: 0 phát hiện; chỉ phân tích tĩnh, chưa chạy thử.
```

### E1.5 Lỗi phát hiện và tình trạng

| # | Mô tả lỗi | Cách tái hiện | Mức độ | Tình trạng |
|---|---|---|---|---|
| 1 | Lõi trả `invalid_response` dù nhận định của AI đúng: 2/3 lượt case_01 ở E1.2, lần chạy CLI và 4/6 ca trên web (E1.3). Nguyên nhân: (a) khi Groq báo lỗi schema ở lần đầu, `_request_review` thử lại ở chế độ `json_object` nhưng không đưa schema vào prompt, nên AI tự đặt tên trường; (b) chỉ cần AI viết lệch câu giới hạn "chưa chạy thử" là cả báo cáo bị từ chối. | Bảng E1.2 trước sửa, E1.3 | Chặn demo | **Đã sửa** trong `app/analyzer.py`: lần thử lại gửi kèm schema; chương trình tự thêm câu giới hạn phân tích tĩnh nếu AI bỏ sót. Thêm 2 test (30/30 đạt). Sau sửa: 16/18, 0 lỗi cấu trúc. Đã deploy: web đúng 6/6 ca (E1.3) |
| 2 | CLI dừng ở file lỗi đầu tiên, các file sau không được quét | Lệnh CLI ở E1.4 trước sửa | Nên sửa | **Thuận đã sửa** (commit `259b42e`): khi một file lỗi, CLI vẫn ghi lỗi đó vào báo cáo và quét tiếp các file còn lại |
| 3 | AI đôi khi gán nhầm R1 hoặc chỉ sai dòng (sau sửa: case_03 1/3 báo nhầm R1, case_06 1/3 chỉ dòng 30; trên web case_06 có thêm R1 thừa) | Bảng E1.2 | Ghi nhận | Nêu trung thực trên slide |
| 4 | Câu "Cửa hàng Mây bên dưới vẫn dùng được." dính liền sau thông báo lỗi | E1.3 | Nên sửa | **Đã sửa** trong `app/demo_page.html`: thêm dấu chấm khi thông báo lỗi chưa có dấu kết câu |
| 5 | Sáu chỗ giám khảo dễ khựng lại trên trang (mục 1–6 ở E2) | E2 | Nên sửa | **Đã sửa** ngày 03/12, xem phần "Đã sửa sau E2"; cần kiểm tra lại trên web sau khi deploy |

## E2. Dùng thử như giám khảo

### E2.1 Lần thử của người dùng

Ngày thử: 03/12/2026, sau khi deploy bản sửa lõi. Người thử chỉ dùng link và nội dung trên trang, không hỏi nhóm.

| Bước | Việc giám khảo làm | Máy tính (khung rộng) | Giả lập điện thoại 375×812 |
|---|---|---|---|
| 1 | Mở link, trang hiện trong vòng 1 phút | Đạt: hiện ngay. Máy chủ đang chạy sẵn nên chưa thử trường hợp Render khởi động nguội | Đạt |
| 2 | Hiểu trang có hai phần: nhận định AI và Cửa hàng Mây | Đạt: mục "Hai nguồn bằng chứng riêng" nêu rõ hai phần, có liên kết tới từng phần | Đạt: hai thẻ xếp dọc, dễ đọc |
| 3 | Chạy một tình huống Cửa hàng Mây, đọc được bản lỗi PAID, bản sửa PENDING | Đạt: tình huống "Thiếu chữ ký", bản lỗi PENDING → PAID, bản sửa PENDING → PENDING | Đạt: tình huống "Số tiền không khớp", bản sửa từ chối vì dữ liệu đơn không khớp |
| 4 | Dán một đoạn mã, bấm Phân tích code, đọc được nhận định | Đạt: khoảng 20 giây. Đoạn mã thử không xác minh chữ ký, đối tác, số tiền; AI nêu R2, R4, R5 và R1, không nêu R6 vì mã có kiểm tra resultCode | Đạt: cùng kết quả, thẻ nhận định không tràn ngang |
| 5 | Thấy thông báo mã được gửi tới Groq và nhãn "phân tích tĩnh" | Đạt: câu "Máy chủ che các mẫu khóa… rồi gửi nội dung tới Groq" ở đầu mục AI; kết quả có nhãn "Phân tích tĩnh" và mục Giới hạn | Đạt |

Trang không bị tràn ngang ở khung điện thoại (độ rộng nội dung bằng độ rộng màn hình, 375 px).

**Chỗ phải đoán hoặc khó hiểu khi vào trang lần đầu:**

1. Phần giới thiệu dùng nhiều từ kỹ thuật mà không giải thích: IPN, CLI, repository, fixture, SQLite. Giám khảo không làm kỹ thuật có thể không hiểu sản phẩm làm gì.
2. Mã quy tắc R1_FIELDS, R2_SIGNATURE… xuất hiện trong kết quả nhưng trang không có chỗ nào giải thích R1–R6 là gì.
3. Ô mã nguồn để trống, không có mã mẫu. Giám khảo không có sẵn mã xử lý IPN sẽ không biết dán gì để thử.
4. Ở Cửa hàng Mây, dòng "Bản lỗi: không đạt" có nhãn đỏ dễ bị đọc thành sản phẩm thất bại, trong khi đây là kết quả mong đợi (bản lỗi cố ý bị lừa).
5. Trạng thái đơn ghi hai kiểu: "Chờ thanh toán" ở mục 2 nhưng PENDING / PAID ở mục 3.
6. Liên kết "Lần CI kiểm thử fixture nội bộ" trỏ tới repo private; trang đã ghi chú, nhưng giám khảo bấm vào vẫn không mở được.
7. Bốn nhận định của đoạn mã thử đều chỉ cùng dòng 6, người đọc có thể thắc mắc vì sao.

**Đã sửa sau E2 (03/12, trong `app/demo_page.html`, `app/main.py`; thêm 1 test, 31/31 đạt):**

- Mục 1: viết lại đoạn giới thiệu, giải thích IPN và CLI; bỏ các chữ "repository", "fixture"; ghi rõ SQLite là cơ sở dữ liệu của máy chủ.
- Mục 2: thêm phần bấm mở "Các mã R1–R6 nghĩa là gì?" dưới kết quả AI, nội dung theo định nghĩa trong prompt.
- Mục 3: thêm ô "Chưa có mã? Chọn một mã mẫu" với 3 mẫu (thiếu xác minh chữ ký; thiếu đối chiếu số tiền và mã đối tác; mã đã kiểm tra đủ). Máy chủ chỉ trả đúng 3 file cố định trong `b5_b6/cases`.
- Mục 4: kết luận nêu bản đã sửa trước; nhãn của bản lỗi cố ý đổi thành "Bị lừa · đúng dự kiến" màu cam khi nó chấp nhận IPN không hợp lệ.
- Mục 5: trạng thái ghi thống nhất "Chờ thanh toán (PENDING)", "Đã thanh toán (PAID)".
- Mục 6: Thuận đã chuyển kho mã sang công khai nên giữ liên kết tới lần chạy CI; câu được viết lại cho dễ hiểu (giải thích CLI và CI, bỏ chữ "fixture") và ghi kho mã đang để công khai trên GitHub.
- Mục 7: chưa sửa, do cách AI chọn dòng trích dẫn; ghi nhận cùng lỗi #3 ở E1.5.

Đã chạy thử trang trên máy chủ thử ở khung 375×812: chọn mẫu nạp đúng file, kết luận và nhãn hiển thị như trên, không lỗi JavaScript, không tràn ngang. Cần kiểm tra lại trên web công khai sau khi deploy.

**Kết luận E2.1:** đi được đủ 5 bước trên cả hai khung hình chỉ với link, không cần hỏi nhóm. Các điểm khó hiểu ở trên không chặn việc dùng thử nhưng có thể làm giám khảo hiểu sai kết quả.

### E2.2 Thử lại trên trang cuối (03/12/2026)

Bản thử: web công khai sau khi deploy giao diện mới và sau khi Thuận đổi khóa Groq (`main` tại commit `e904be3`). Người thử, trình duyệt và khung hình như E2.1.

Giao diện đổi sau E1/E2 chỉ ở chữ hiển thị và ô mã mẫu; logic shop và lõi AI không đổi nên kết quả E1 vẫn áp dụng.

| Bước | Máy tính (khung rộng) | Giả lập điện thoại 375×812 |
|---|---|---|
| 1 | Đạt: máy chủ đang chạy, trang hiện ngay | Đạt, có chờ: máy chủ đang ngủ, lần mở đầu hiện trang "Application loading" của Render (HTTP 503), khoảng 20 giây sau tự vào trang PayGuard |
| 2 | Đạt: đoạn giới thiệu mới giải thích IPN và CLI | Đạt; không tràn ngang (375 px) |
| 3 | Đạt: tình huống "Thiếu chữ ký": bản đã sửa "Đạt", bản lỗi cố ý "Bị lừa · đúng dự kiến"; trạng thái ghi "Chờ thanh toán (PENDING) → Đã thanh toán (PAID)" | Đạt: tình huống "Mã đơn không khớp": bản đã sửa từ chối vì dữ liệu đơn không khớp, vẫn "Chờ thanh toán (PENDING)" |
| 4 | Chọn Mẫu 1 nạp đúng `case_01.py`. Ba lần bấm đầu (Mẫu 1 hai lần, Mẫu 3 một lần) báo "Không gọi được dịch vụ AI lúc này" (HTTP 503); nhiều khả năng do nhóm đang đổi khóa Groq cùng ngày, chưa xem log Render để xác nhận. Sau khi đổi khóa xong: Mẫu 1 → R2_SIGNATURE · dòng 22 · high, đúng đáp án | Mẫu 2 → R4_PARTNER · dòng 18 · high và R5_AMOUNT · dòng 25 · high. Đúng hai quy tắc; riêng R4 chỉ dòng 18 (dòng xác minh chữ ký), ngoài khoảng 20–27 của đáp án nên theo cách chấm E1 là chưa đạt về vị trí (lỗi #3) |
| 5 | Đạt | Đạt; mục "Các mã R1–R6 nghĩa là gì?" mở được và đọc rõ |

**Sáu chỗ khó hiểu của E2.1 trên trang mới:** mục 1–5 đã hết (giới thiệu dễ hiểu, có chú giải R1–R6, có mã mẫu, nhãn "Bị lừa · đúng dự kiến", tên trạng thái thống nhất). Mục 6: liên kết "xem lần chạy CI" mở được khi chưa đăng nhập GitHub. Mục 7 vẫn còn (lỗi #3).

**Chỗ mới cần lưu ý:** lần mở đầu sau khi máy chủ ngủ phải chờ khoảng 20 giây ở trang "Application loading"; nên ghi trong hướng dẫn 1 trang (F1) để giám khảo không tưởng trang hỏng.

**Kết luận E2.2:** trang cuối đi được đủ 5 bước trên cả hai khung hình chỉ với link. Phần AI phụ thuộc dịch vụ Groq: có lúc báo lỗi tạm thời, và vị trí dòng có lúc lệch như đã ghi ở lỗi #3.
