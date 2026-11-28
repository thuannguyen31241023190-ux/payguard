# Kết quả thử kết nối LLM (A5)

Ngày ghi nhận: 28/11/2026.

- Cách tái hiện: chạy `app.llm_smoke` bằng Python trong môi trường ảo như [README chính](../README.md) hướng dẫn.
- Nhà cung cấp: Groq; model: `openai/gpt-oss-20b`.
- Phản hồi hiển thị: `Kết nối thành công.`
- Token theo kết quả terminal: 94 đầu vào, 121 đầu ra, tổng 215; trong số token đầu ra có 106 token suy luận.
- Bằng chứng: ảnh chụp terminal do thành viên nhóm cung cấp ngày 28/11/2026. Ảnh không hiển thị khóa API.
- Thành viên nhóm xác nhận tài khoản Groq đang ở Free Tier và chưa bật thanh toán. Hạn mức cụ thể cần kiểm tra trong trang Limits của tài khoản; vượt hạn mức có thể nhận lỗi `429` theo [tài liệu Groq](https://console.groq.com/docs/rate-limits).

Script chỉ gửi câu thử do nhóm viết. Kết quả này xác nhận kết nối API, chưa đánh giá khả năng phân tích mã và chưa chứng minh ứng dụng PayGuard đã chạy được.
