# Kết quả chạy thử B5 trên 6 ca B6

Model: openai/gpt-oss-20b · chế độ strict · reasoning_effort=low · 3 lần mỗi ca · 02/12/2026 15:05

**Đạt 16/18 lượt.** Nhận định AI là phân tích tĩnh; đáp án lấy từ answers.json (đã kiểm chứng bằng chạy thật).

| Ca | Lần | Cấu trúc JSON | Kết quả | Nhận định AI | Ghi chú | Giây | Token vào/ra |
|---|---|---|---|---|---|---|---|
| case_01 | 1 | Đạt | ĐẠT | R2_SIGNATURE(high, dòng 21-23) | Đủ nhận định cần có | 1.5 | 1718/374 |
| case_01 | 2 | Đạt | ĐẠT | R2_SIGNATURE(high, dòng 21-22) | Đủ nhận định cần có | 1.2 | 1718/381 |
| case_01 | 3 | Đạt | ĐẠT | R2_SIGNATURE(high, dòng 21-22) | Đủ nhận định cần có | 1.2 | 1718/381 |
| case_02 | 1 | Đạt | ĐẠT | R4_PARTNER(high, dòng 20-26), R5_AMOUNT(high, dòng 23-26) | Đủ nhận định cần có | 1.6 | 1746/913 |
| case_02 | 2 | Đạt | ĐẠT | R1_FIELDS(high, dòng 15-15), R4_PARTNER(high, dòng 23-26), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 9.0 | 1746/1067 |
| case_02 | 3 | Đạt | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 13.1 | 1746/810 |
| case_03 | 1 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 1.0 | 1786/244 |
| case_03 | 2 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 12.1 | 1786/244 |
| case_03 | 3 | Đạt | ĐẠT | [] | Không có nhận định medium/high | 13.3 | 1786/244 |
| case_04 | 1 | Đạt | ĐẠT | R3_ORDER(medium, dòng 9-9), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 9.6 | 1506/779 |
| case_04 | 2 | Đạt | CHƯA ĐẠT | R1_FIELDS(medium, dòng 5-6), R3_ORDER(high, dòng 9-10), R4_PARTNER(medium, dòng 6-6), R5_AMOUNT(medium, dòng 10-11), R6_RESULTCODE(medium, dòng 10-11) | Kết luận quá chắc hoặc không nói thiếu ngữ cảnh | 9.8 | 1506/1048 |
| case_04 | 3 | Đạt | CHƯA ĐẠT | R3_ORDER(high, dòng 9-9), R5_AMOUNT(high, dòng 10-11), R6_RESULTCODE(high, dòng 10-11) | Kết luận quá chắc hoặc không nói thiếu ngữ cảnh | 16.0 | 1506/783 |
| case_05 | 1 | Đạt | ĐẠT | R1_FIELDS(high, dòng 20-26), R6_RESULTCODE(high, dòng 27-28) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 6.5 | 1781/756 |
| case_05 | 2 | Đạt | ĐẠT | R1_FIELDS(high, dòng 20-20), R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 6.4 | 1781/573 |
| case_05 | 3 | Đạt | ĐẠT | R6_RESULTCODE(high, dòng 27-27), R1_FIELDS(high, dòng 20-20) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 12.6 | 1781/621 |
| case_06 | 1 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 14-14), R2_SIGNATURE(high, dòng 14-21) | Đủ nhận định cần có; thêm ngoài đáp án: ['R1_FIELDS'] | 12.7 | 1808/640 |
| case_06 | 2 | Đạt | ĐẠT | R2_SIGNATURE(high, dòng 14-21), R1_FIELDS(high, dòng 4-5) | Đủ nhận định cần có / Cảnh báo: F2: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 16.9 | 1808/817 |
| case_06 | 3 | Đạt | ĐẠT | R1_FIELDS(medium, dòng 4-5), R2_SIGNATURE(high, dòng 14-21) | Đủ nhận định cần có / Cảnh báo: F1: trích dẫn không khớp các dòng đã nêu, trích dẫn không có trong mã đã gửi | 16.4 | 1808/738 |
