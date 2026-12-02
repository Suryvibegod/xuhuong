# Chạy demo CO5179

## Khởi động trên mọi máy

| Máy | Cách mở |
|---|---|
| Windows | Nháy đúp `run_demo.cmd` |
| macOS, Linux | `sh run_demo.sh` trong thư mục dự án |

Trình duyệt tự mở trang demo; nếu không, mở địa chỉ `http://localhost:...` in trong cửa sổ.

Bản khởi động tự chọn cách cài:

- Có `uv`: dùng môi trường khoá phiên bản trong `uv.lock`; `uv` tự tải Python nếu máy chưa có.
- Không có `uv`: dùng Python 3.11 trở lên có sẵn và cài thư viện từ `requirements-demo.txt`
  (xuất từ `uv.lock`, có mã băm). Trên Windows, môi trường nằm ở `%LOCALAPPDATA%\co5179-demo`
  để tránh giới hạn độ dài đường dẫn; trên macOS/Linux nằm ở `.venv-demo/`.
- Windows chặn `python.exe` trong `.venv` (Smart App Control): tự chuyển sang Python gốc của uv.

Lần đầu cần mạng để tải thư viện. Database demo được tạo tự động. Chế độ xem mẫu và phát lại
không cần API key hay mạng sau khi đã cài.

CI GitHub (`.github/workflows/demo-portability.yml`) khởi động demo bằng đúng hai file trên,
trên Windows, macOS và Ubuntu, với cả `uv` lẫn pip.

## Trước giờ demo

Chạy `check_demo.cmd` (Windows) hoặc `python scripts/preflight_demo.py`. Script kiểm tra thư viện,
database, 14 SQL tham chiếu, lớp chỉ đọc, bản ghi phát lại, `META_API_KEY` và một lần gọi Meta
("Reply with OK", chi phí không đáng kể). Nếu có `ANTHROPIC_API_KEY`, script gọi thử Claude Sonnet 5.5
thêm một lần. Không in giá trị key.
`run_demo.cmd --check` / `sh run_demo.sh --check` kiểm tra offline và khởi động thử web server.

## Ba chế độ

1. **Xem dữ liệu mẫu**: mở mặc định, chạy SQL tham chiếu có sẵn, không cần key. Không mô phỏng
   câu trả lời hay kết quả thực nghiệm của model. Câu 15 minh hoạ lớp chỉ đọc chặn DELETE.
   Có 14 câu với SQL tham chiếu và 1 câu an toàn.
2. **Chạy model trực tiếp**: gọi Meta thật, ba phương pháp song song. Mặc định theo `project.json`:
   Ember, mức low; Agent bật bảng tự kiểm. Một phương pháp gặp lỗi tạm thời được thử lại một lần.
3. **Phát lại lần gọi Meta đã ghi**: dùng khi mất mạng. Hiện đúng đầu ra thật ghi ngày 14/11/2026
   cho câu 9, 11, 15 (`verification/live-meta-low-20261114.json`) và chạy lại SQL đó trên database.
   Trang ghi rõ đây là bản ghi, không phải lần gọi lúc trình bày.

Ô **Cho model hỏi lại khi câu hỏi mơ hồ** (thanh bên, tắt mặc định) thêm một lượt gọi model trước khi
chạy. Nếu câu hỏi có nhiều cách hiểu, trang hiện câu hỏi lại và các lựa chọn; lựa chọn của người dùng được
thêm vào ghi chú nghiệp vụ mà cả ba phương pháp nhận, và đáp án tham chiếu không còn được dùng để chấm.
Thử với Meta thật (`verification/live-clarify.json`): câu tự nhập "Cửa hàng nào bán tốt nhất trong tháng
9/2026?" được hỏi lại với bốn cách hiểu (doanh thu, số lượng, số đơn, doanh thu ròng); câu 1 và câu 11 không
bị hỏi thừa.

Tiến trình web cần nhận `META_API_KEY` từ environment; có thể đặt `META_BASE_URL` nếu dùng endpoint
khác. Ứng dụng cũng đọc file riêng `~/.config/co5179-text2sql/.env`. Không đưa key vào repo hoặc
nội dung báo cáo.

**Claude Sonnet 5.5** (tuỳ chọn): đặt `ANTHROPIC_API_KEY` trong environment hoặc file `.env` trên, rồi chọn
model "Claude Sonnet 5.5 (Anthropic)" ở thanh bên. Ứng dụng gọi Anthropic Messages API; mức "minimal" được
đổi thành low vì Claude không có mức này. Thử với câu 9, 11, 15 ở mức high
(`verification/live-claude-high-20261202.json`): cả ba phương pháp đúng câu 9 và 11, câu 15 bị chặn, tổng khoảng
0,24 USD cho chín lần chạy. Trên Windows, đặt repo ở đường dẫn ngắn (ví dụ `D:\Xu hướng`): thư viện
`anthropic` có tên file dài, đường dẫn quá 260 ký tự sẽ làm `import anthropic` thất bại.

Khi quay, chọn lần lượt câu 11, 9, 15. Đầu ra model có thể khác giữa các lần gọi; lần ghi ngày
14/11 có phương pháp viết một lần sai câu 9. Đổi câu hỏi, ghi chú nghiệp vụ, model hoặc mức suy luận
sẽ ẩn kết quả cũ. Nếu sửa câu hỏi hay ghi chú, đáp án tham chiếu cũ không còn được dùng để chấm.

## Kiểm tra

```sh
uv run --locked --all-extras python -m unittest discover -s tests -v
```

Chín bài kiểm tra dùng database thật và giao diện Streamlit. Các cuộc gọi model được thay bằng
client kiểm thử, không dùng key và không tính phí API. Bộ kiểm tra không chứng nhận kết nối Meta
thật hoặc EX trên benchmark BIRD.

Kiểm tra kết nối Meta thật với ba phương pháp trên câu 9, 11 và 15:

```sh
uv run --locked python scripts/check_demo_live.py --output results/demo-live-check.json
```

Lệnh dùng cấu hình đề xuất; `--effort medium --no-checklist` cho phép kiểm tra cấu hình khác.
Lệnh gọi API có tính phí và lưu SQL cùng kết quả. Kết quả này không cộng vào số liệu benchmark.

## Dựng báo cáo

```sh
uv run --locked --extra report python deliverables/report/build_report.py
```

Thêm `--output-dir <thư mục>` để chọn nơi xuất. Dữ liệu mặc định nằm trong `experiments/`; có thể
thay bằng `--data-dir <thư mục>`. Word trên Windows được dùng để xuất PDF. Nếu máy không có Word,
dùng `--skip-pdf` để tạo DOCX và hình, rồi xuất PDF bằng phần mềm soạn thảo. Tên ba thành viên đã được
điền ngày 26/11; link video cần điền sau khi quay.
