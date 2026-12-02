# Đối chiếu các task đã đánh dấu hoàn thành — 03/12/2026

Nguồn đối chiếu: Checklist PayGuard, `main` sau PR #2, mã nguồn và 30 bài `unittest`. “Có mã/test” không tự chứng minh tiêu chí cần xác nhận của con người hoặc kết quả AI trên bản triển khai. Không thay kết quả của nhóm bằng giả định.

| Task | Bằng chứng hiện có | Phần còn thiếu để xác nhận đủ tiêu chí |
| --- | --- | --- |
| A0 | Checklist đánh dấu xong | Email xác nhận đăng ký hợp lệ chưa được cung cấp để đối chiếu. |
| A1 | Checklist đánh dấu xong | Ghi chú kèm nguồn trực tiếp cho từng yêu cầu thể lệ chưa được xác minh. |
| A2 | Mô tả MVP trong checklist và tài liệu nhóm | Chưa có bằng chứng cả hai thành viên chốt cùng một phiên bản phạm vi. |
| A3 | Repo, cấu trúc và `.gitignore` có thật | Repo hiện công khai, khác chữ “private” của task; chưa xác minh cả hai quyền truy cập. |
| A4 | Checklist đánh dấu xong | Chưa có bằng chứng thư mục chung và quyền truy cập của cả hai. |
| A5 | `docs/a5-llm-smoke.md` ghi phản hồi Groq thử | Chưa có bằng chứng cài giới hạn chi tiêu; tài khoản Free Tier không tự là giới hạn chi tiêu đã thiết lập. |
| A6 | Checklist nói có đặc tả A6 trong tài liệu nhóm | Cần đối chiếu trực tiếp bảng trường và quy tắc với tài liệu nguồn đang dùng. |
| B1 | Checklist đánh dấu xong | Chưa có bảng dẫn nguồn trực tiếp cho từng nhận định thực tế. |
| B2 | `app/ipn_demo.py`, `evidence/c3-results.json` | Có đầu vào và trạng thái trước/sau cho các ca chữ ký. |
| B3 | `app/ipn_demo.py`, `evidence/c4-results.json` | Có ca mismatch với chữ ký mô phỏng hợp lệ; cần giữ lời giải thích không giả định kẻ ngoài biết secret. |
| B4 | `b5_b6/ai_output_schema.json`, `b5_b6/run_b5.py`, test analyzer | Ô báo cáo gộp B4–B6 chưa nêu riêng ví dụ JSON web/CI và xác nhận đọc của Thuận. |
| B5 | Prompt trong `b5_b6/`, báo cáo E1 | 16/18 lượt AI đạt; một lượt báo nhầm và một lượt sai vị trí. |
| B6 | Sáu fixture và `answers.json`; `verify_ground_truth.py` | Ngày 03/12, một lệnh CLI quét đủ sáu file, mã thoát 0. Case_06 trả 0 finding ở lượt đó dù đáp án có R2; điều kiện chạy được đạt, chất lượng AI vẫn biến thiên. |
| B7 | Câu chữ giới hạn phạm vi trong tài liệu | Cần so từng tuyên bố trình bày với bảng “Nên nói/Không nói”. |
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
| S5 | `app/ai_limit.py`, test giới hạn và log | Giới hạn trong bộ nhớ từng tiến trình, cần kho chung nếu mở rộng nhiều tiến trình. |

S4 đã hoàn tất ngày 03/12: khóa cũ đã thu hồi; khóa mới hoạt động trên máy cục bộ, GitHub Actions và Render. API công khai, CLI và CI đã chạy thành công; quét file Git theo dõi cùng log CI không thấy khóa mới. Bằng chứng và giới hạn kiểm tra ở `docs/s1-s5-safety.md`.

Kết quả kiểm tra lại ngày 03/12: `python -m unittest discover -s tests -p 'test_*.py' -q` đạt 31/31 trên `main` sau PR #3. API công khai `POST /api/analyze` trả 200 và đạt rubric cho đủ sáu ca B6 (mỗi ca một lượt thành công). Case_05 gặp lỗi dịch vụ ở lượt đầu, lượt thử sát sau đó bị giới hạn cục bộ 429, rồi trả 200 và đạt khi thử lại. Đây là 6/6 qua API sau retry, chưa phải sáu lượt thành công liên tiếp. Trên giao diện web, chọn từng file rồi phân tích đạt 6/6 lượt. Một lệnh CLI quét đủ sáu file, nhưng case_06 không có finding trong lượt đó; cần công bố rõ giới hạn độ ổn định của mô hình.
