# Đánh giá C5a — trạng thái hiện tại và các lần thử lịch sử

## Cập nhật 03/12/2026

Lõi trên `main` có **30/30 kiểm thử tự động đạt**. [Biên bản E1](e1-e2-kiem-thu.md) và `b5_b6/results_e1/` lưu kết quả sáu ca B6, ba lượt mỗi ca: **16/18 lượt đạt**; case_03 có một lượt báo nhầm R1, case_06 có một lượt chỉ sai dòng. Các phép thử này chạy qua lõi `app/analyzer.py`. Ngày 03/12, API công khai `POST /api/analyze` trả 200 và đạt rubric cho đủ sáu ca, mỗi ca một lượt thành công; case_05 cần thử lại sau một lỗi dịch vụ và một lần bị giới hạn 429. Trên giao diện web, chọn và phân tích sáu file B6 trong sáu lượt đều hiển thị báo cáo phù hợp rubric. Một lệnh CLI cùng ngày quét đủ sáu file nhưng case_06 không có finding ở lượt đó, cho thấy độ đúng AI vẫn biến thiên. Tiêu chí chạy sáu ca trên web của C5a đã được kiểm chứng; điều này không chứng minh độ chính xác tuyệt đối hoặc khả năng chạy ổn định ở mọi lượt.

## Trạng thái 02/12/2026

Tại mốc 02/12, nhóm xác nhận các ca B6 còn lại đã đạt và đánh dấu C5a hoàn thành trong Checklist PayGuard. Web có ô chọn file/dán mã nhiều ngôn ngữ, lõi dùng B4/B5, che mẫu bí mật và từ chối phản hồi sai JSON/trích dẫn. Khi đó bộ kiểm thử tự động đạt **28/28**; con số lịch sử này không còn là kết quả hiện tại. Lúc ghi nhận, bảng B6 mới chưa lưu vào repo. Xem bản cập nhật 03/12 ở trên để biết kết quả hiện có và giới hạn của bằng chứng.

Web công khai `https://payguard-ctok.onrender.com/` và `/docs` trả HTTP 200 ngày 02/12; OpenAPI có trường `language` của API phân tích. Việc trang mở được không chứng minh sáu ca B6 đã chạy thành công trên bản deploy. Các phép thử thật với đoạn mã ngắn JavaScript, TypeScript, Go, Java, C# và PHP chỉ xác nhận luồng đa ngôn ngữ tạo được báo cáo hợp lệ, chưa là bộ chấm độ đúng. Xem [hướng dẫn tích hợp](integration.md).

### Kiểm tra dịch vụ Render ngày 02/12/2026

Nút **Phân tích code** từng báo máy chủ chưa cấu hình khóa Groq. Yêu cầu `POST /api/analyze` trên bản công khai trả HTTP 503 với mã `not_configured`. Nguyên nhân là dịch vụ Render chưa có biến môi trường `GROQ_API_KEY`; `.env` trên máy và GitHub Actions Secret không tự được chuyển sang Render. Đã thêm biến vào mục Environment của dịch vụ `payguard`, lưu và triển khai lại trên commit `dc2fc39`.

Sau triển khai, API công khai phân tích `case_03.py` trả HTTP 200, `language=Python`, `findings=[]`. Trên giao diện, chọn cùng file rồi bấm **Phân tích code** hiển thị báo cáo phân tích tĩnh, không còn thông báo thiếu khóa. Một đoạn Python rất ngắn trong phép thử riêng trả HTTP 502 `invalid_response`: khóa đã được nhận nhưng phản hồi AI không qua kiểm tra hợp đồng B4. Hai phép thử này xác nhận đường chạy đã hoạt động; chúng không thay thế việc chấm đủ sáu ca B6 hoặc đo độ đúng trên dự án người dùng.

## Nhật ký thử cũ 01–02/12/2026

## Cập nhật 02/12/2026

Đã bổ sung hướng dẫn cho hàm kiểm tra nằm ngoài đoạn mã và yêu cầu tự so trích dẫn với đúng một dòng nguồn. Sau thay đổi, `case_04` đạt 1 lượt qua lõi C5a. Năm lượt tiếp theo (`case_01` ba lượt, `case_04` hai lượt) gặp Groq 429 nên không có kết quả để đánh giá; không tính là đạt. Bộ kiểm tra cục bộ khi đó 16/16 đạt. Tại mốc này C5a chưa đủ bằng chứng hoàn thành.

Tiếp tục siết prompt R2: phân biệt hàm tạo chữ ký chỉ được định nghĩa với lời gọi xác minh trên đường đi cập nhật đơn; bắt buộc dẫn một dòng hành động rủi ro hoặc điều kiện bỏ qua xác minh. Sáu lượt thử lại `case_01`, `case_04`, `case_06` đều gặp 429, chưa đánh giá được hiệu quả prompt mới. Bộ test cục bộ vẫn 16/16 đạt.

Đã kiểm tra phản hồi 429 trực tiếp: hạn mức Groq theo ngày là 200.000 token, đã dùng 199.312; yêu cầu ca 01 cần 2.736 token và dịch vụ đề nghị đợi khoảng 15 phút. Đây là giới hạn tài khoản, không phải lỗi trích dẫn. Ứng dụng nay hiển thị thời gian thử lại khi Groq cung cấp. Chưa chạy lại B6 sau khi hạn mức mở lại.

Nhóm chạy lại bộ B5/B6 ba lượt mỗi ca: **8/18 lượt đạt** (bảng `b5_b6/results/ket_qua.md`). Trích dẫn nhiều dòng hoặc không đúng nguyên văn làm nhiều nhận định không được tính; `case_06` lần 2 gặp giới hạn Groq 429. Đã siết hướng dẫn `evidence_excerpt` trong prompt B5 và thử một lượt mỗi ca qua lõi C5a: `case_02`, `case_03`, `case_05`, `case_06` đạt; `case_01` bị chặn vì trích dẫn sai; `case_04` kết luận quá chắc khi thiếu ngữ cảnh. Vì vậy **tại mốc thử này C5a chưa nghiệm thu**. Nhóm về sau xác nhận hoàn thành, nhưng bảng mới chưa được lưu vào repo để đối chiếu độc lập.

## Cách thử

Chạy `python -m tests.manual_groq_check` với `GROQ_API_KEY` trong `.env`. Script gửi hai đoạn Python mẫu do nhóm tạo tới Groq qua `app/analyzer.py`; không dùng code người dùng hay khóa thật trong đoạn mẫu. Chạy thêm `python -m unittest discover -s tests -p "test_*.py" -q`.

## Quan sát

| Ca | Kết quả Groq thật | Nhận định |
| --- | --- | --- |
| Cập nhật `PAID` sau khi chỉ kiểm tra `resultCode` trong đoạn được cung cấp | Có một finding R5, dẫn đúng `ipn_handler.py:3`, trích `order["status"] = "PAID"`, gợi ý xác minh chữ ký và đối chiếu đơn. Các trường diễn giải bằng tiếng Việt. | Có ích để người phát triển xem xét; chưa chứng minh toàn bộ hệ thống thiếu bước kiểm tra ở nơi khác. |
| Gọi `ready_to_confirm` nhưng không có thân hàm đó | `findings` rỗng; `limitations` nói không đủ ngữ cảnh để kết luận các bước kiểm tra đã có hay chưa. Các trường diễn giải bằng tiếng Việt. | Hành vi phù hợp với quy tắc không tự kết luận khi thiếu mã. |

Sau chỉnh prompt, bộ kiểm thử cục bộ đạt 15/15. Các test dùng client giả để kiểm tra che bí mật, đầu vào sai, JSON hỏng, trích dẫn sai và endpoint FastAPI; chúng không đo độ chính xác của model. Phản hồi từ Groq có thể thay đổi giữa các lần chạy.

## Bộ B4–B6 đã chốt và kiểm tra ngày 01/12

Nhóm đã thêm `b5_b6/` với schema JSON, prompt, sáu file ca thử và đáp án riêng. Lõi C5a hiện dùng đúng prompt/schema đó. `verify_ground_truth.py` đã chạy tám IPN mô phỏng cho các ca 01, 02, 03, 05, 06 và cho kết quả khớp đáp án. Ca 04 được dành để kiểm tra thiếu ngữ cảnh.

Lần chạy đầu với Groq thật đạt **9/18 lượt** theo bộ chấm của nhóm. Bảng dưới đây là kết quả lịch sử của lần chạy đó; [bảng chi tiết được lưu trong repo](../b5_b6/results/ket_qua.md) là lần chạy sau đạt 8/18 và phản hồi từng lượt ở `b5_b6/results/`.

| Ca | Lượt đạt | Nhận định |
| --- | ---: | --- |
| 01 — thiếu xác minh chữ ký | 1/3 | Hai lượt trích dẫn sai nên không được tính. |
| 02 — thiếu so số tiền và đối tác | 0/3 | Bỏ sót ít nhất một quy tắc; có lượt trích sai. |
| 03 — an toàn trong phạm vi ca | 3/3 | Không báo lỗi mức medium/high. |
| 04 — thiếu ngữ cảnh | 3/3 | Không kết luận chắc, nhưng một số finding vẫn có trích dẫn sai. Bộ chấm cho đạt theo tiêu chí ca 04; web C5a từ chối hiển thị cả phản hồi khi có trích sai. |
| 05 — không xét resultCode | 2/3 | Một lượt bỏ sót quy tắc; có lượt đạt nhưng kèm finding khác bị cảnh báo. |
| 06 — bỏ qua xác minh khi thiếu chữ ký | 0/3 | Bỏ sót R2_SIGNATURE hoặc trích sai. |

Tại thời điểm ghi bảng này, kết quả chưa đủ ổn định để đánh dấu C5a hoàn thành. Bảng chấm của nhóm coi một số ca đạt dù có finding khác bị cảnh báo; điều kiện hiển thị của web nghiêm hơn và từ chối phản hồi có bất kỳ finding không hợp lệ nào. Xem phần trạng thái hiện tại ở đầu tài liệu.
