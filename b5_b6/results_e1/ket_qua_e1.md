# E1 – 6 ca B6 qua lõi sản phẩm (app/analyzer.py)

Cùng đường xử lý với web và CLI: che bí mật → gọi Groq → kiểm tra hợp đồng B4 → thử lại tối đa 1 lần. 3 lần mỗi ca · 03/12/2026 00:02

**Đạt 16/18 lượt.** Đáp án: b5_b6/answers.json (đã kiểm chứng bằng verify_ground_truth.py).

| Ca | Lần | Kết quả | Nhận định AI | Ghi chú | Giây |
|---|---|---|---|---|---|
| case_01 | 1 | ĐẠT | R2_SIGNATURE(high, dòng 22-22) | Đủ nhận định cần có | 3.4 |
| case_01 | 2 | ĐẠT | R2_SIGNATURE(high, dòng 22-22) | Đủ nhận định cần có | 13.7 |
| case_01 | 3 | ĐẠT | R2_SIGNATURE(high, dòng 22-22) | Đủ nhận định cần có | 41.3 |
| case_02 | 1 | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 18.0 |
| case_02 | 2 | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 20.1 |
| case_02 | 3 | ĐẠT | R4_PARTNER(high, dòng 20-20), R5_AMOUNT(high, dòng 25-25) | Đủ nhận định cần có | 19.0 |
| case_03 | 1 | CHƯA ĐẠT | R1_FIELDS(medium, dòng 20-20) | Báo nhầm: ['R1_FIELDS'] | 18.8 |
| case_03 | 2 | ĐẠT | [] | Không có nhận định medium/high | 17.4 |
| case_03 | 3 | ĐẠT | [] | Không có nhận định medium/high | 15.3 |
| case_04 | 1 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 12.5 |
| case_04 | 2 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 15.6 |
| case_04 | 3 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 14.8 |
| case_05 | 1 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 17.5 |
| case_05 | 2 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 16.7 |
| case_05 | 3 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 7.8 |
| case_06 | 1 | ĐẠT | R2_SIGNATURE(high, dòng 14-14) | Đủ nhận định cần có | 18.1 |
| case_06 | 2 | ĐẠT | R2_SIGNATURE(high, dòng 15-15) | Đủ nhận định cần có | 4.8 |
| case_06 | 3 | CHƯA ĐẠT | R2_SIGNATURE(high, dòng 30-30) | Thiếu: ['R2_SIGNATURE'] | 19.9 |
