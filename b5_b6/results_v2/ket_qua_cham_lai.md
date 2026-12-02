# Kết quả chạy thử B5 trên 6 ca B6

Model: openai/gpt-oss-20b · chế độ strict · reasoning_effort=low · 3 lần mỗi ca · 02/12/2026 15:01

**Đạt 12/18 lượt.** Nhận định AI là phân tích tĩnh; đáp án lấy từ answers.json (đã kiểm chứng bằng chạy thật).

| Ca | Lần | Cấu trúc JSON | Kết quả | Nhận định AI | Ghi chú | Giây | Token vào/ra |
|---|---|---|---|---|---|---|---|
| case_01 | 1 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 9-10), R1_FIELDS(high, dòng 13-24) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_01 | 2 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 8-10) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_01 | 3 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 8-10) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_02 | 1 | Đạt | ĐẠT | R4_PARTNER(high, dòng 24-24), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 0.0 | - |
| case_02 | 2 | Đạt | ĐẠT | R4_PARTNER(high, dòng 13-27), R5_AMOUNT(high, dòng 13-27) | Đủ nhận định cần có | 0.0 | - |
| case_02 | 3 | Đạt | ĐẠT | R4_PARTNER(high, dòng 24-24), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 0.0 | - |
| case_03 | 1 | Đạt | CHƯA ĐẠT | R1_FIELDS(medium, dòng 20-20) | Báo nhầm: ['R1_FIELDS'] | 0.0 | - |
| case_03 | 2 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 8-10) | Không có nhận định medium/high / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_03 | 3 | Đạt | CHƯA ĐẠT | R1_FIELDS(high, dòng 20-20) | Báo nhầm: ['R1_FIELDS'] | 0.0 | - |
| case_04 | 1 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 5-5), R3_ORDER(medium, dòng 9-9), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-10) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 0.0 | - |
| case_04 | 2 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 5-5), R3_ORDER(medium, dòng 9-9), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(medium, dòng 10-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 0.0 | - |
| case_04 | 3 | Đạt | ĐẠT | R3_ORDER(medium, dòng 9-9), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 0.0 | - |
| case_05 | 1 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 8-10), R6_RESULTCODE(high, dòng 25-27) | Đủ nhận định cần có / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_05 | 2 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 20-26), R6_RESULTCODE(high, dòng 27-28) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 0.0 | - |
| case_05 | 3 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 8-10), R6_RESULTCODE(high, dòng 25-27) | Đủ nhận định cần có / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 0.0 | - |
| case_06 | 1 | Đạt | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-28), R2_SIGNATURE(high, dòng 15-21) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] / Cảnh báo: F2: trích dẫn không khớp các dòng đã nêu | 0.0 | - |
| case_06 | 2 | Đạt | ĐẠT | R1_FIELDS(high, dòng 22-22), R2_SIGNATURE(high, dòng 15-21) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 0.0 | - |
| case_06 | 3 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 13-13), R2_SIGNATURE(high, dòng 14-21) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 0.0 | - |
