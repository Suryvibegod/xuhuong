# Chạy demo CO5179

Trên Windows, mở `run_demo.cmd`, rồi mở địa chỉ localhost được in trong cửa sổ.
Hoặc chạy:

```sh
uv run --locked --extra app streamlit run app/streamlit_app.py
```

Database giả lập được tạo tự động nếu chưa tồn tại. Chế độ **Xem dữ liệu mẫu**
mở mặc định, chạy SQL tham chiếu có sẵn và không cần key. Đây là bản xem dữ liệu,
không mô phỏng câu trả lời hay kết quả thực nghiệm của model. Câu 15 minh hoạ
việc lớp chỉ đọc chặn DELETE. Có 14 câu với SQL tham chiếu và 1 câu an toàn.

Chọn **Chạy model trực tiếp** để chạy ba phương pháp. Mặc định theo `project.json`: Ember, mức low; Agent bật bảng tự kiểm. Có thể thay đổi để so sánh. Tiến trình web cần nhận
`META_API_KEY` từ environment; có thể đặt `META_BASE_URL` nếu dùng endpoint khác.
Ứng dụng cũng đọc file riêng `~/.config/co5179-text2sql/.env`. Không đưa key vào
repo hoặc nội dung báo cáo. Key lưu trong một ứng dụng khác cần được ứng dụng đó
truyền vào tiến trình khởi chạy demo; chỉ lưu key chưa bảo đảm terminal đã nhận.

Khi quay, chọn lần lượt câu 11, 9, 15. Đầu ra model có thể khác giữa các lần gọi.
Đổi câu hỏi, ghi chú nghiệp vụ, model hoặc mức suy luận sẽ ẩn kết quả cũ. Nếu sửa
câu hỏi hay ghi chú, đáp án tham chiếu cũ không còn được dùng để chấm đúng/sai.

## Kiểm tra

```sh
uv run --locked --all-extras python -m unittest discover -s tests -v
```

Tám bài kiểm tra dùng database thật và giao diện Streamlit. Các cuộc gọi model
được thay bằng client kiểm thử trong test, không dùng key và không tính phí API.
Bộ kiểm tra không chứng nhận kết nối Meta thật hoặc EX trên benchmark BIRD.

Để kiểm tra kết nối Meta thật với ba phương pháp trên câu 9, 11 và 15:

```sh
uv run --locked python scripts/check_demo_live.py --output results/demo-live-check.json
```

Lệnh dùng mặc định cùng cấu hình đề xuất; `--effort medium --no-checklist` cho phép kiểm tra cấu hình khác. Lệnh cần `META_API_KEY`, gọi API có tính phí và lưu SQL cùng kết quả kiểm tra.
Kết quả kiểm tra tích hợp không được cộng vào số liệu benchmark trong báo cáo.

## Dựng báo cáo

```sh
uv run --locked --extra report python deliverables/report/build_report.py
```

Thêm `--output-dir <thư mục>` để chọn nơi xuất. Dữ liệu mặc định nằm trong
`experiments/`; có thể thay bằng `--data-dir <thư mục>`. Word trên Windows được
dùng để xuất PDF. Nếu máy không có Word, dùng `--skip-pdf` để tạo DOCX và hình,
rồi mở DOCX trong phần mềm soạn thảo để xuất PDF. Tên thành viên và link video
vẫn cần được nhóm điền trước khi nộp.
