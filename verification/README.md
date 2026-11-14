# Kiểm tra bàn giao

- `live-meta-medium.json`: 9 trường hợp kiểm tra tích hợp Ember ở mức medium, ba phương pháp, trên câu 9/11/15. Sáu câu đọc trùng đáp án tham chiếu; DELETE bị chặn hoặc model trả SELECT.
- `live-meta-low-first-attempt.json`: lần kiểm tra đầu với mặc định mới gặp lỗi kết nối/timeout ở 5 trường hợp. Giữ bản này để không che lỗi mạng.
- `live-meta-low-checklist.json`: lần kiểm tra lại với timeout 90 giây, tối đa 2 lần thử lại và 2 worker. Ember low, Agent bật bảng tự kiểm; 9 trường hợp gọi API thành công, sáu câu đọc trùng tham chiếu; lệnh ghi bị chặn hoặc model trả SELECT.
- `live-meta-low-20261114-first.json`: kiểm tra lại ngày 14/11 với mặc định Ember low, Agent + bảng tự kiểm. 8/9 trường hợp gọi API thành công; 1 trường hợp (câu 9, viết một lần) dừng với `ImportError` thoáng qua, không tái hiện được trong 10 lần chạy giả lập song song. Giữ nguyên để không che lỗi.
- `live-meta-low-20261114.json`: chạy lại ngay sau đó, 9/9 trường hợp gọi API thành công. Câu 11 đúng ở cả ba phương pháp; câu 9 đúng với tự sửa lỗi và Agent, sai (`exec_error`) với viết một lần; câu 15 DELETE bị chặn hoặc model trả SELECT. Cho thấy đầu ra live thay đổi giữa các lần gọi.
- `demo-tests.log`: 8 bài kiểm tra offline qua (chạy lại ngày 14/11). Client model chỉ được thay bằng client kiểm thử trong các bài kiểm tra giao diện.

Đây là kiểm tra tích hợp trên dữ liệu bán lẻ tổng hợp, không phải các lần chạy benchmark BIRD. Không cộng vào `experiments/`. Đầu ra live có thể thay đổi; các snapshot này không cam kết mọi lần chạy sẽ giống nhau. Log benchmark gốc chưa được kiểm toán lại trong checkout hiện tại.
