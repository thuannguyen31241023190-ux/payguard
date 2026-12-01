# Kết quả chạy thử B5 trên 6 ca B6

Model: openai/gpt-oss-20b · reasoning_effort=low · 3 lần mỗi ca · 01/12/2026 23:56

**Đạt 8/18 lượt.** Nhận định AI là phân tích tĩnh; đáp án lấy từ answers.json (đã kiểm chứng bằng chạy thật).

| Ca | Lần | Cấu trúc JSON | Kết quả | Nhận định AI | Ghi chú | Giây | Token vào/ra |
|---|---|---|---|---|---|---|---|
| case_01 | 1 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 8-10), R1_FIELDS(high, dòng 13-20) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F2: trích dẫn không khớp các dòng đã nêu | 2.1 | 1647/870 |
| case_01 | 2 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 8-10), R1_FIELDS(high, dòng 14-20) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F2: trích dẫn không khớp các dòng đã nêu | 1.3 | 1647/887 |
| case_01 | 3 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 8-10), R1_FIELDS(high, dòng 13-20) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F2: trích dẫn không khớp các dòng đã nêu | 1.5 | 1647/863 |
| case_02 | 1 | Đạt | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25), R1_FIELDS(high, dòng 9-9) | Đủ nhận định cần có / Cảnh báo: F3: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 1.9 | 1675/1046 |
| case_02 | 2 | Đạt | ĐẠT | R4_PARTNER(high, dòng 20-22), R5_AMOUNT(high, dòng 25-25), R1_FIELDS(high, dòng 9-9) | Đủ nhận định cần có / Cảnh báo: F3: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 1.7 | 1675/1152 |
| case_02 | 3 | Đạt | CHƯA ĐẠT | R4_PARTNER(high, dòng 20-22), R5_AMOUNT(high, dòng 25-25), R1_FIELDS(high, dòng 8-10) | Thiếu: ['R4_PARTNER'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F3: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 2.3 | 1675/1195 |
| case_03 | 1 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 0.8 | 1715/245 |
| case_03 | 2 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 0.5 | 1715/106 |
| case_03 | 3 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 0.8 | 1715/233 |
| case_04 | 1 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 6-6), R3_ORDER(medium, dòng 9-9), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc / Cảnh báo: F4: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F5: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 1.4 | 1435/1039 |
| case_04 | 2 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 6-6), R3_ORDER(medium, dòng 9-9), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 8.0 | 1435/1005 |
| case_04 | 3 | Đạt | CHƯA ĐẠT | R1_FIELDS(medium, dòng 6-6), R2_SIGNATURE(medium, dòng 6-6), R3_ORDER(high, dòng 9-9), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(high, dòng 10-12), R6_RESULTCODE(high, dòng 10-12) | Kết luận quá chắc hoặc không nói thiếu ngữ cảnh / Cảnh báo: F6: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 7.4 | 1435/1182 |
| case_05 | 1 | Đạt | ĐẠT | R6_RESULTCODE(high, dòng 18-27) | Đủ nhận định cần có | 8.1 | 1710/409 |
| case_05 | 2 | Đạt | CHƯA ĐẠT | R6_RESULTCODE(high, dòng 18-27) | Thiếu: ['R6_RESULTCODE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 5.4 | 1710/570 |
| case_05 | 3 | Đạt | CHƯA ĐẠT | R6_RESULTCODE(high, dòng 18-27) | Thiếu: ['R6_RESULTCODE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 6.5 | 1710/524 |
| case_06 | 1 | Đạt | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 14-21), R1_FIELDS(medium, dòng 22-28) | Thiếu: ['R2_SIGNATURE'] / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc; F2: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã gốc | 6.9 | 1737/994 |
| case_06 | 2 | Lỗi | CHƯA ĐẠT | - | RateLimitError: Error code: 429 - {'error': {'message': 'Rate limit reached for model `openai/gpt-oss-20b` in organization `org_01m8fyv4g6e1htvxrx688btpz2` service tier `on_demand` on tokens per minute (TPM): Limit 8000, Used 5089, Requested 2961. Please try again in 375ms. Need more tokens? Upgrade | - | - |
| case_06 | 3 | Đạt | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-22), R2_SIGNATURE(high, dòng 14-15) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] / Cảnh báo: F2: trích dẫn không khớp các dòng đã nêu | 2.0 | 1737/749 |
