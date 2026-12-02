# S1–S5 — ranh giới an toàn của PayGuard

## Luồng thao tác

1. Trình duyệt hoặc CLI chỉ gửi mã nguồn UTF-8 đến lõi phân tích dưới dạng văn bản; API nhận `file_name`, `code` và nhãn `language` tùy chọn. Người dùng không nhập URL đích để hệ thống gửi yêu cầu kiểm thử. Các nút của Cửa hàng Mây chỉ gọi endpoint nội bộ và chạy tình huống IPN do nhóm định nghĩa.
2. Máy chủ kiểm tra kích thước đầu vào, che mẫu khóa/bí mật, đánh số dòng rồi mới gửi văn bản mã đã che tới Groq. Mã dán không được `exec`, `eval`, `compile` hay gọi như hàm. Giao diện báo rõ mã nguồn được gửi tới Groq.
3. Trước lời gọi AI, máy chủ giới hạn tối đa **6 lượt/phút cho một địa chỉ máy khách** và **30 lượt/phút cho một tiến trình**. Vượt giới hạn trả HTTP 429 với lời giải thích; Cửa hàng Mây vẫn dùng được. Giới hạn này nằm trong bộ nhớ của từng tiến trình, không phải hạn mức chung của nhiều máy chủ.
4. Log ứng dụng chỉ ghi sự kiện cố định `ai_request accepted` hoặc `ai_request rate_limited`; không ghi nội dung mã, khóa, tên file hay kết quả AI. Dịch vụ Groq vẫn có hạn mức riêng và có thể trả 429.

## Kiểm chứng theo checklist

| Task | Cách kiểm tra | Kết quả/giới hạn |
| --- | --- | --- |
| S1 | Dán mã chứa URL thử nghiệm; client giả ghi lại yêu cầu AI, mock mạng chặn mọi `urlopen`. Rà endpoint web không nhận URL đích. | URL chỉ là văn bản trong mã; không có request tới URL đó. Lời gọi Groq là kết nối ra ngoài có chủ đích. |
| S2 | Dán mã chứa lệnh tạo file; sau phân tích, file không tồn tại. CLI đọc file nguồn như văn bản và từ chối đường dẫn ra ngoài dự án. | Mã người dùng không được chạy. Cửa hàng Mây chỉ chạy mã mô phỏng của nhóm. |
| S3 | Dán khóa giả ở biến `secret_key`, `clientSecret`, phép gán Go `apiKey :=`, header `Bearer` và chuỗi dạng `gsk_`; kiểm tra prompt gửi client giả. Workflow thủ công gọi chính lõi `analyze_code` sau khi đọc fixture nội bộ như văn bản. | Các mẫu thử đã thành `[ĐÃ CHE]` trước lời gọi Groq. [Lần CI xác nhận](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46766441439) chạy thành công; Job Summary ghi 0 phát hiện và xác nhận không thực thi file. Che mẫu không bảo đảm nhận diện mọi định dạng bí mật; chỉ dùng mã có quyền chia sẻ. |
| S4 | So khóa trong `.env` với file Git theo dõi và HTML frontend; rà YAML workflow, Actions Secret và log CI. | Lần rà 02/12 không thấy khóa thật trong file Git theo dõi hoặc frontend. Repository secret `GROQ_API_KEY` đã được tạo và xác nhận có tên trong danh sách; giá trị không được in. YAML chỉ dùng secret ở bước phân tích, `contents: read`, checkout `main`, không có `pull_request_target`. Log của [CI fixture thành công](https://github.com/thuannguyen31241023190-ux/payguard/actions/runs/46766441439) không có khóa thật hoặc mã fixture. `.env` nằm trong `.gitignore` và `.dockerignore`. |
| S5 | Thử 6 lượt/phút một máy khách, lượt thứ 7 bị chặn; thử 30 lượt/phút toàn tiến trình, lượt tiếp theo bị chặn; sau 60 giây được gọi lại. | Test cục bộ đạt; giới hạn trong bộ nhớ cần kho dùng chung nếu chạy nhiều tiến trình. Log chỉ chứa nhãn sự kiện cố định. |

**Trạng thái S4 ngày 02/12/2026:** Trong lúc nhập biến môi trường trên Render, giao diện đã hiển thị giá trị khóa Groq ở nhật ký thao tác của phiên hỗ trợ. Đây là phạm vi khác với log ứng dụng và log CI đã rà ở bảng trên. Checklist tạm chuyển S4 sang **Chưa xong** cho đến khi nhóm tạo khóa Groq mới, cập nhật Render, GitHub Actions Secret và `.env` cục bộ, rồi kiểm tra lại các đường chạy. Không đưa giá trị khóa vào tài liệu hoặc sheet.

**Điều kiện hoàn tất S4:** Chủ tài khoản tạo khóa Groq mới, thay giá trị `GROQ_API_KEY` ở Render, GitHub Actions Secret và `.env` cục bộ, sau đó thu hồi khóa cũ. Kiểm tra tên secret và trạng thái triển khai mà không mở hoặc in giá trị; chạy thử một yêu cầu API, một lượt CLI và workflow CI bằng khóa mới; quét lại file Git theo dõi và log liên quan để xác nhận không lộ khóa. Chỉ chuyển S4 thành **Đã xong** sau khi có bằng chứng cho từng bước này. Nếu khóa từng xuất hiện trong nhật ký phiên hỗ trợ, thu hồi khóa cũ là bắt buộc dù mã nguồn không chứa khóa.

Chạy `python -m unittest discover -s tests -p "test_*.py" -q` để kiểm tra lại. **Fixture** là dữ liệu thử do nhóm tạo. **Payload** là nội dung gửi trong một yêu cầu API. **Redaction** là thay giá trị bí mật bằng `[ĐÃ CHE]`. **Rate limit** là giới hạn số lượt gọi trong một khoảng thời gian. **GitHub Actions Secret** là biến bí mật cấp cho workflow CI mà không ghi vào mã nguồn.

Workflow `trusted-static-smoke.yml` chỉ chạy khi nhóm chủ động bấm **Run workflow** trên GitHub. Nó checkout nhánh `main`, chạy test, đọc `case_03.py` như văn bản, gọi AI qua lõi dùng chung và ghi số phát hiện vào Job Summary. Workflow `project-scan.yml` có thể quét file nguồn được chọn trong repo nhóm; lệnh `set -o pipefail` bảo đảm lỗi CLI không bị `tee` che thành công. Không dùng hai workflow này để quét mã từ pull request ngoài nhóm. Nếu Groq hết hạn mức hoặc phản hồi sai, bước AI báo mã lỗi và không công bố phát hiện.
