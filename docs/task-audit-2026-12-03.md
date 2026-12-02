# Đối chiếu checklist — 03/12/2026

## Cập nhật sau lần rà đầu

Theo quyết định của nhóm ngày 03/12, A0 và E2 được chấp nhận hoàn thành dù chưa đối chiếu email BTC và chưa có biên bản thử trên điện thoại thật, máy khác hoặc cửa sổ ẩn danh. Xác nhận nội bộ của hai thành viên được chấp nhận cho A2, A3, A4, A8, B4 và E1. A5 đã được kiểm tra trên Groq Console: tài khoản đang ở gói Free $0, chưa bật gói trả phí. Checklist đã ghi trạng thái mới và giới hạn chứng cứ trong các ô báo cáo liên quan. Phần dưới đây là lịch sử kiểm tra trước quyết định này, không phải trạng thái hiện hành của các mục vừa nêu.

Sau đó, CLI có thêm báo cáo Markdown gồm file, dòng, nhận định, trích đoạn, lý do và mức tin cậy; khi một file lỗi, báo cáo vẫn ghi lỗi và tiếp tục các file còn lại. Workflow PR chỉ đọc sáu file B6 như văn bản. PR minh họa [#4](https://github.com/thuannguyen31241023190-ux/payguard/pull/4) đã mở; những lượt CI đầu chưa đạt do fixture bị sửa và trích dẫn AI sai. Chưa tính C8 hoàn thành trước khi có Job Summary lưu được. Kiểm thử cục bộ mới nhất đạt 33/33 trên commit `259b42e`.

Nguồn đối chiếu: Checklist PayGuard, thể lệ cuộc thi 10 trang, tài liệu yêu cầu nộp bài, `main` sau PR #3, mã nguồn và 31 bài `unittest`. “Có mã/test” không tự chứng minh tiêu chí cần xác nhận của con người hoặc kết quả AI trên bản triển khai. Không thay kết quả của nhóm bằng giả định.

| Task | Bằng chứng hiện có | Phần còn thiếu để xác nhận đủ tiêu chí |
| --- | --- | --- |
| A0 | Thể lệ Điều 7 yêu cầu BTC gửi email xác nhận đăng ký | Email xác nhận đăng ký hợp lệ chưa được cung cấp để đối chiếu. Trạng thái đã chuyển sang “Chưa xong” ngày 03/12. |
| A1 | Tài liệu YÊU CẦU NỘP BÀI ghi các mốc, định dạng và giới hạn, kèm ký hiệu nguồn A–D và liên kết; thể lệ PDF 10 trang đã được đọc trực tiếp | Đủ điều kiện ghi chú có nguồn của checklist. Câu lưu ý cũ về bản tóm tắt đã được sửa; A1 đã trả về “Đã xong”. |
| A2 | Mô tả MVP trong checklist và tài liệu nhóm | Chưa có bằng chứng cả hai thành viên chốt cùng một phiên bản phạm vi. |
| A3 | Repo, cấu trúc và `.gitignore` có thật | Repo hiện công khai, khác chữ “private” của task; chưa xác minh cả hai quyền truy cập. |
| A4 | Thư mục chung tồn tại trên Drive; Hà là chủ sở hữu; người có liên kết có thể chỉnh sửa | Chưa xác minh riêng hai tài khoản dự định dùng của Hà và Thuận đều truy cập được. Trạng thái đã chuyển sang “Chưa xong”. |
| A5 | `docs/a5-llm-smoke.md` ghi phản hồi Groq thử | Chưa có bằng chứng cài giới hạn chi tiêu; tài khoản Free Tier không tự là giới hạn chi tiêu đã thiết lập. |
| A6 | BÀI LÀM có bảng trường, chuỗi ký IPN, thứ tự kiểm tra và phân biệt `ipnUrl` với `redirectUrl`; C3/C4 triển khai các ca mô phỏng liên quan | Đặc tả chọn `autoCapture=true` và mô tả `9000` theo luồng này; shop mẫu hiện chỉ chạy `resultCode=0`, nên không dùng demo để xác nhận toàn bộ đặc tả đã được triển khai. |
| B1 | Thẻ B1 trong BÀI LÀM đã viết vấn đề, người dùng mục tiêu và ranh giới giữa quy tắc, lỗ hổng ở sản phẩm khác, giả định và kết quả demo | Các nguồn MoMo, OWASP và GHSA được gom cuối thẻ; chưa gắn nguồn trực tiếp cho từng nhận định và chưa đối chiếu lại từng thông báo trước khi dùng trên slide. Trạng thái đã chuyển sang “Chưa xong”. |
| B2 | `app/ipn_demo.py`, `evidence/c3-results.json` | Có đầu vào và trạng thái trước/sau cho các ca chữ ký. |
| B3 | `app/ipn_demo.py`, `evidence/c4-results.json` | Có ca mismatch với chữ ký mô phỏng hợp lệ; cần giữ lời giải thích không giả định kẻ ngoài biết secret. |
| B4 | `b5_b6/ai_output_schema.json`, `b5_b6/run_b5.py`, test analyzer | Ô báo cáo gộp B4–B6 chưa nêu riêng ví dụ JSON web/CI và xác nhận đọc của Thuận. |
| B5 | Prompt trong `b5_b6/`, báo cáo E1 | 16/18 lượt AI đạt; một lượt báo nhầm và một lượt sai vị trí. |
| B6 | Sáu fixture và `answers.json`; `verify_ground_truth.py` | Ngày 03/12, một lệnh CLI quét đủ sáu file, mã thoát 0. Case_06 trả 0 finding ở lượt đó dù đáp án có R2; điều kiện chạy được đạt, chất lượng AI vẫn biến thiên. |
| B7 | Thẻ B7 có bảng câu chữ chung, nhãn cho web và mẫu Job Summary | Đoạn mẫu vẫn ghi 11/11 bài kiểm thử và chỗ trống `{x}/18`, trong khi lần kiểm tra hiện tại là 31/31 unit test và E1 ghi 16/18 lượt AI. Cần cập nhật tài liệu dùng chung rồi rà slide/video; trạng thái đã chuyển sang “Chưa xong”. |
| C1 | Web, `/health`, `/openapi.json` công khai trả 200 | Chưa có phép thử từ trình duyệt ẩn danh trên máy khác. |
| C2 | Shop, SQLite và test shop | Đủ bằng chứng kỹ thuật về đơn lưu phía server và trạng thái trước/sau. |
| C3 | `evidence/c3-results.json` | Ba ca chữ ký cho bản lỗi PAID, bản sửa PENDING. |
| C4 | `evidence/c4-results.json` | Hai ca mismatch cho bản lỗi PAID, bản sửa PENDING. |
| C5a | Lõi web/API, test JSON/trích dẫn, E1 16/18 | Ngày 03/12 đã thao tác chọn file và phân tích đủ sáu ca trên web công khai: báo cáo phù hợp rubric ở cả sáu lượt. Unit test không đo độ đúng AI; một lượt CLI case_06 cùng ngày lại bỏ sót R2. |
| C6 | Web tách nhận định AI và kết quả Cửa hàng Mây | Đủ bằng chứng kỹ thuật cho cách trình bày hai nguồn. |
| C7 | Code giới hạn chờ và kiểm thử lỗi | Có kiểm thử trang/shop vẫn hoạt động khi lỗi AI. |
| S1 | `tests/test_safety.py`, API không nhận URL đích | Có kiểm thử không gửi IPN tới URL trong mã. |
| S2 | `tests/test_safety.py`, CLI đọc văn bản | Có kiểm thử không thực thi mã dán. |
| S3 | Test che khóa giả và thông báo Groq | Che theo mẫu, chưa bảo đảm mọi dạng bí mật. |
| S4 | Khóa đã được thay và khóa cũ thu hồi; API, CLI, CI hoạt động; file Git theo dõi và log CI đã rà | F5 chưa có gói `.zip` cuối cùng để xác nhận file nộp không chứa khóa theo tiêu chí sheet. Trạng thái đã chuyển lại “Chưa xong”. |
| S5 | `app/ai_limit.py`, test giới hạn và log | Giới hạn trong bộ nhớ từng tiến trình, cần kho chung nếu mở rộng nhiều tiến trình. |
| E1 | Biên bản `docs/e1-e2-kiem-thu.md` ghi sáu tình huống shop đạt và AI 16/18 lượt; có hai lỗi cụ thể | Chưa có dấu bàn giao bảng kết quả và lỗi cho Thuận theo điều kiện của task. Trạng thái đã chuyển lại “Chưa xong”. |
| E2 | Biên bản ghi thử trên máy tính và khung điện thoại giả lập 375×812 | Chưa thấy phép thử trên máy khác, điện thoại thật và trình duyệt ẩn danh. Trạng thái đã chuyển lại “Chưa xong”. |

Phần xoay khóa của S4 đã hoàn tất ngày 03/12: khóa cũ đã thu hồi; khóa mới hoạt động trên máy cục bộ, GitHub Actions và Render. API công khai, CLI và CI đã chạy thành công; quét file Git theo dõi cùng log CI không thấy khóa mới. Trạng thái toàn task chờ kiểm tra gói nộp cuối của F5. Bằng chứng và giới hạn kiểm tra ở `docs/s1-s5-safety.md`.

Đối chiếu lại checklist ngày 03/12: A0, A2, A3, A4, A5, B1, B4, B7, C1, S4, E1 và E2 được chuyển từ “Đã xong” sang “Chưa xong” vì chưa đủ bằng chứng cho toàn bộ điều kiện hoàn thành. A1 đã được trả về “Đã xong” sau khi đọc đủ ghi chú nguồn và đối chiếu trực tiếp thể lệ. Việc này không phủ nhận phần sản phẩm đã chạy; từng ô Báo cáo ghi rõ phần đã có và phần cần bổ sung. Thể lệ Điều 28 khoản 4 yêu cầu khai báo công cụ AI đã dùng khi BTC yêu cầu; nội dung trình bày cần tự nhiên nhưng không được che giấu thông tin bắt buộc.

Kết quả kiểm tra lại ngày 03/12: `python -m unittest discover -s tests -p 'test_*.py' -q` đạt 31/31 trên `main` sau PR #3. API công khai `POST /api/analyze` trả 200 và đạt rubric cho đủ sáu ca B6 (mỗi ca một lượt thành công). Case_05 gặp lỗi dịch vụ ở lượt đầu, lượt thử sát sau đó bị giới hạn cục bộ 429, rồi trả 200 và đạt khi thử lại. Đây là 6/6 qua API sau retry, chưa phải sáu lượt thành công liên tiếp. Trên giao diện web, chọn từng file rồi phân tích đạt 6/6 lượt. Một lệnh CLI quét đủ sáu file, nhưng case_06 không có finding trong lượt đó; cần công bố rõ giới hạn độ ổn định của mô hình.

Lần rà tiếp ngày 03/12: `main` cục bộ và `origin/main` cùng commit `a3f7012`; 31/31 kiểm thử cục bộ đạt. Trang chính, `/health` và `/openapi.json` của bản công khai đều trả HTTP 200. Các test trong `test_shop.py` đọc lại trạng thái hai đơn độc lập qua SQLite cho sáu tình huống; `test_ipn_demo.py` kiểm tra riêng chữ ký sai, dữ liệu đơn không khớp và đơn đã thanh toán. `test_safety.py` kiểm tra mã dán không được chạy hoặc dùng URL có trong mã làm đích yêu cầu, khóa giả được che trong payload gửi AI, giới hạn 6/30 lượt và shop vẫn dùng được khi API phân tích bị giới hạn. Những phép thử này xác nhận hành vi theo đúng ca đã viết; không đại diện cho mọi mã nguồn hoặc mọi cấu hình triển khai.
