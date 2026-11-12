# Tiến độ mini-project CO5179 (ghi lúc dừng, rạng sáng 12/11/2026)

Hạn nộp trên LMS: trước 00:00 ngày 12/12/2026 (tức phải xong trong ngày 11/12).

## Tiếp nối ngày 12/11/2026

- Cập nhật sau khi Environment được truyền vào phiên: đã nhận `META_API_KEY` và kiểm tra Meta thật với Ember medium, ba phương pháp trên câu 9/11/15. Chín lượt kiểm tra đều gọi API thành công; sáu trường hợp đọc dữ liệu trùng đáp án tham chiếu. DELETE của fixed/agent bị chặn; refine trả SELECT chỉ đọc. Bằng chứng ở artifacts `co5179/verification/live-meta.json`. Đây là kiểm tra tích hợp trên dữ liệu demo tổng hợp, không bổ sung vào số liệu benchmark BIRD. Demo đã mở lại ở localhost:8503 và HTTP health đạt 200.

- Bản hoàn thiện mới ở artifacts `co5179/report/`: DOCX và PDF 14 trang, đã xuất lại qua Word và xem bản render. Đã sửa nhận định về mức suy luận, chênh lệch giữa model, lỗi đếm/độ chính xác ngữ nghĩa, diễn giải thời gian trung bình, mô tả demo và bố cục bảng/phụ lục. Đây là bản tiếp nối các bảng tổng hợp trong repo; chưa kiểm toán lại log thực nghiệm gốc.
- Demo đã sửa lỗi `KeyError: vote` khi mở trang, lỗi thiếu key gây văng trang, đáp án chuẩn còn giữ khi sửa evidence, và kết quả cũ còn hiện sau khi đổi đầu vào. Bảng kết quả dùng HTML đã escape để tương thích máy Windows đang chặn DLL Arrow. Thêm chế độ xem SQL tham chiếu không cần API; đây không phải kết quả model giả lập.
- Bộ kiểm tra `tests/test_demo.py`: 8 bài qua, gồm giao diện với client kiểm thử, 14 SQL tham chiếu, chặn ghi/multi-statement, timeout và database không tồn tại. HTTP health của demo đạt. Hướng dẫn ở `DEMO.md`, Windows có `run_demo.cmd`.
- Người dùng xác nhận đã lưu `META_API_KEY` trong Environment, nhưng biến chưa hiện diện trong tiến trình terminal/web của phiên này. Chưa kiểm tra gọi Meta thật. Không có Gemini; không thêm kết quả API mới vào báo cáo.
- Dependency báo cáo/demo được khai báo và khóa trong `pyproject.toml` + `uv.lock`. Kịch bản video đã sửa cách diễn giải và nhắc đầu ra live có thể thay đổi.

### Kiểm tra ban đầu trước bản hoàn thiện

- Đã đồng bộ `Suryvibegod/xuhuong`, nhánh `main`, commit `f53e8314d58818a14296a3ffebc6958ecf005a28` vào worktree phiên này; giữ nguyên thư mục tài liệu học phần `CO5179_HK261/`.
- Đã sửa `deliverables/report/build_report.py` đọc dữ liệu từ `experiments/` thay vì đường dẫn cũ `text2sql/results/`. Kiểm tra hàm `load_data()` đọc được 19 cấu hình ở cả CSV và JSON; kiểm tra cú pháp Python đạt.
- Đã sửa hai đường dẫn slide trong kịch bản video theo bố cục repo hiện tại và xác nhận file đích tồn tại.
- Kiểm tra cấu trúc DOCX: file ZIP hợp lệ, có trang bìa và các mục 2–12, hai phụ lục A/B, ba ảnh và bốn bảng; không có chuỗi `FACTS.md`. Vẫn còn chỗ điền tên thành viên.
- Đối chiếu 19 dòng Bảng 1 trong DOCX với CSV: số lần chạy, EX trung bình, chi phí, thời gian và lượt gọi khớp sau làm tròn. Đây là kiểm tra tính nhất quán tài liệu, chưa xác minh lại dữ liệu từ log chạy gốc.
- Báo cáo **chưa được duyệt hoàn chỉnh**: còn soát câu chữ, toàn bộ số liệu và nguồn trích dẫn, xem bố cục từng trang/hình, rồi chạy lại toàn bộ bộ dựng báo cáo. Các việc cá nhân như tên thành viên và link video vẫn chờ thông tin thật.

## Đã xong

- **Thực nghiệm:** 32 lần chạy hợp lệ trên 500 câu BIRD Mini-Dev (bản 10/2026, SQLite), 19 cấu hình, ba model: Muse Spark 1.3 Contributor, Muse Ember 1.0, Gemini 3.8 Flash high (qua cổng 9router trên máy). Bảng tổng hợp: `experiments/results_table.md`.
- **Lựa chọn:** Muse Ember 1.0, agent + bảng tự kiểm, mức suy luận low: 84,2% EX (2 lần chạy), khoảng 0,0022 USD và 16 giây mỗi câu. Phương án rẻ: Ember tự sửa lỗi, 71,1%, 0,0009 USD, 5 giây.
- **Source code:** harness (`src/t2s`), phân tích (`analysis/`), demo (`demo/`, `app/`). Nhánh `main` và `demo-app` trên GitHub là bản đầy đủ.
- **Slide seminar:** `deliverables/seminar/CO5179-seminar-text-to-sql.pptx` (18 trang, có ghi chú người nói). Đã soát.
- **Slide mini-project:** `deliverables/miniproject-slides/CO5179-miniproject-slides.pptx` (18 trang, có ghi chú người nói; Gemini dựng, đã soát và sửa trục biểu đồ, câu chữ).
- **Kịch bản hai video:** `deliverables/video-scripts/kich-ban-video.md` (chưa đọc lại từng câu).
- **Tờ dữ kiện:** `deliverables/FACTS.md` là nguồn sự thật cho mọi câu chữ trong báo cáo và slide.

## Chưa xong, làm tiếp

1. **Báo cáo (`deliverables/report/`) CHƯA ĐƯỢC SOÁT.** Gemini đã sinh `CO5179-miniproject-report.docx`, `.pdf`, ba hình và `build_report.py`, nhưng phiên làm việc của nó kết thúc bằng lỗi timeout nên chưa có xác nhận hoàn tất. Cần: mở file, kiểm tra đủ 12 mục và 2 phụ lục, đối chiếu số với `experiments/results_table.csv`, xem ba hình có đè chữ không, xoá mọi nhắc tới "FACTS.md" trong văn bản, chạy lại `build_report.py` một lần.
2. Đọc lại kịch bản video; quay hai video; điền hai link vào chỗ `[điền link video ...]`.
3. Điền tên ba thành viên thay cho "Thành viên 1, 2, 3" trong slide, báo cáo, kịch bản.
4. Xuất PDF cho hai bộ slide nếu cần.
5. Hỏi thầy về tỷ trọng mini-project (trang nộp ghi 40%, đề cương ghi 70%).
6. Tạo lại API key của Meta và key của cổng 9router: cả hai đã lộ trong lịch sử chat.

## Chạy lại

```bash
uv run --locked python -m t2s.run --config configs/run.yaml        # một cấu hình, 500 câu
uv run --locked python analysis/collect.py <thư mục log> experiments  # gom kết quả
uv run --locked python analysis/tables.py experiments                 # bảng tổng hợp
uv run --locked python demo/build_retail_db.py && uv run --locked --extra app streamlit run app/streamlit_app.py   # demo
```

Key và đường dẫn dữ liệu nằm ngoài repo, ở `~/.config/co5179-text2sql/.env`. Dữ liệu BIRD trên máy: `D:\datasets\bird`.

## Lưu ý khi đọc số liệu

- Một số cấu hình chỉ có 1 lần chạy (ghi trong bảng). Các lần chạy lặp lại lệch nhau 1 đến 4 điểm.
- Bảng tự kiểm được viết sau khi xem lỗi trên chính 500 câu này, nên mức tăng của nó có thể lạc quan.
- 6 lần chạy bị loại vì API Meta trả 404 cho cả 500 câu; chưa rõ nguyên nhân.
- Gemini không có giá theo token và cổng trung gian tự chèn khoảng 2.000 token mỗi lượt gọi, nên không xếp hạng theo chi phí.
