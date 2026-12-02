# E1 – 6 ca B6 qua lõi sản phẩm (app/analyzer.py)

Cùng đường xử lý với web và CLI: che bí mật → gọi Groq → kiểm tra hợp đồng B4 → thử lại tối đa 1 lần. 3 lần mỗi ca · 02/12/2026 19:56

**Đạt 13/18 lượt.** Đáp án: b5_b6/answers.json (đã kiểm chứng bằng verify_ground_truth.py).

| Ca | Lần | Kết quả | Nhận định AI | Ghi chú | Giây |
|---|---|---|---|---|---|
| case_01 | 1 | CHƯA ĐẠT | - | Web sẽ báo lỗi invalid_response: AI trả kết quả không đúng hợp đồng B4: Nhận định sai cấu trúc: F1 | 3.7 |
| case_01 | 2 | CHƯA ĐẠT | - | Web sẽ báo lỗi invalid_response: AI trả kết quả không đúng hợp đồng B4: Nhận định sai cấu trúc: F1 | 7.2 |
| case_01 | 3 | ĐẠT | R2_SIGNATURE(medium, dòng 21-23) | Đủ nhận định cần có | 19.2 |
| case_02 | 1 | ĐẠT | R4_PARTNER(high, dòng 24-24), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 8.2 |
| case_02 | 2 | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 5.9 |
| case_02 | 3 | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 19.9 |
| case_03 | 1 | ĐẠT | [] | Không có nhận định medium/high | 19.5 |
| case_03 | 2 | CHƯA ĐẠT | R1_FIELDS(medium, dòng 20-20) | Báo nhầm: ['R1_FIELDS'] | 14.0 |
| case_03 | 3 | ĐẠT | [] | Không có nhận định medium/high | 18.3 |
| case_04 | 1 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 9.7 |
| case_04 | 2 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 4.4 |
| case_04 | 3 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 13.9 |
| case_05 | 1 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 17.4 |
| case_05 | 2 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 3.6 |
| case_05 | 3 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 17.6 |
| case_06 | 1 | ĐẠT | R2_SIGNATURE(high, dòng 15-15) | Đủ nhận định cần có | 4.0 |
| case_06 | 2 | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-22) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] | 7.3 |
| case_06 | 3 | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-22) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] | 19.0 |
