# Kiểm tra bàn giao

- `live-meta-medium.json`: 9 trường hợp kiểm tra tích hợp Ember ở mức medium, ba phương pháp, trên câu 9/11/15. Sáu câu đọc trùng đáp án tham chiếu; DELETE bị chặn hoặc model trả SELECT.
- `live-meta-low-first-attempt.json`: lần kiểm tra đầu với mặc định mới gặp lỗi kết nối/timeout ở 5 trường hợp. Giữ bản này để không che lỗi mạng.
- `live-meta-low-checklist.json`: lần kiểm tra lại với timeout 90 giây, tối đa 2 lần thử lại và 2 worker. Ember low, Agent bật bảng tự kiểm; 9 trường hợp gọi API thành công, sáu câu đọc trùng tham chiếu; lệnh ghi bị chặn hoặc model trả SELECT.
- `demo-tests.log`: 8 bài kiểm tra offline qua. Client model chỉ được thay bằng client kiểm thử trong các bài kiểm tra giao diện.

Đây là kiểm tra tích hợp trên dữ liệu bán lẻ tổng hợp, không phải các lần chạy benchmark BIRD. Không cộng vào `experiments/`. Đầu ra live có thể thay đổi; các snapshot này không cam kết mọi lần chạy sẽ giống nhau. Log benchmark gốc chưa được kiểm toán lại trong checkout hiện tại.
