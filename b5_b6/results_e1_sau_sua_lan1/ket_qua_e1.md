# E1 – 6 ca B6 qua lõi sản phẩm (app/analyzer.py)

Cùng đường xử lý với web và CLI: che bí mật → gọi Groq → kiểm tra hợp đồng B4 → thử lại tối đa 1 lần. 3 lần mỗi ca · 02/12/2026 23:31

**Đạt 9/18 lượt.** Đáp án: b5_b6/answers.json (đã kiểm chứng bằng verify_ground_truth.py).

| Ca | Lần | Kết quả | Nhận định AI | Ghi chú | Giây |
|---|---|---|---|---|---|
| case_01 | 1 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 23.9 |
| case_01 | 2 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 1.6 |
| case_01 | 3 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 4.9 |
| case_02 | 1 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 7.9 |
| case_02 | 2 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 1.7 |
| case_02 | 3 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 1.7 |
| case_03 | 1 | CHƯA ĐẠT | - | Web sẽ báo lỗi service_error: Không gọi được dịch vụ AI lúc này. | 4.7 |
| case_03 | 2 | ĐẠT | [] | Không có nhận định medium/high | 1.2 |
| case_03 | 3 | ĐẠT | [] | Không có nhận định medium/high | 0.9 |
| case_04 | 1 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 1.6 |
| case_04 | 2 | ĐẠT | R3_ORDER(medium, dòng 9-9), R6_RESULTCODE(medium, dòng 10-10) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 1.5 |
| case_04 | 3 | ĐẠT | R6_RESULTCODE(medium, dòng 11-11) | Nêu rõ thiếu ngữ cảnh, không kết luận chắc | 14.1 |
| case_05 | 1 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 20.1 |
| case_05 | 2 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 16.8 |
| case_05 | 3 | ĐẠT | R6_RESULTCODE(high, dòng 27-27) | Đủ nhận định cần có | 3.9 |
| case_06 | 1 | ĐẠT | R2_SIGNATURE(high, dòng 14-15) | Đủ nhận định cần có | 46.1 |
| case_06 | 2 | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-22) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] | 14.5 |
| case_06 | 3 | CHƯA ĐẠT | R1_FIELDS(high, dòng 22-22) | Thiếu: ['R2_SIGNATURE']; thêm ngoài đáp án: ['R1_FIELDS'] | 21.0 |
