# Tiến độ mini-project CO5179 (cập nhật tối 12/11/2026)

Hạn nộp trên LMS: trước 00:00 ngày 12/12/2026 (tức phải xong trong ngày 11/12).

## Đã xong

- **Thực nghiệm:** 32 lần chạy hợp lệ trên 500 câu BIRD Mini-Dev (bản 10/2026, SQLite), 19 cấu hình, ba model: Muse Spark 1.3 Contributor, Muse Ember 1.0, Gemini 3.8 Flash high (qua cổng 9router trên máy). Bảng tổng hợp: `experiments/results_table.md`.
- **Lựa chọn:** Muse Ember 1.0, agent + bảng tự kiểm, mức suy luận low: 84,2% EX (2 lần chạy), khoảng 0,0022 USD và 16 giây mỗi câu. Phương án rẻ: Ember tự sửa lỗi, 71,1%, 0,0009 USD, 5 giây.
- **Source code:** harness (`src/t2s`), phân tích (`analysis/`), demo (`demo/`, `app/`). Nhánh `main` và `demo-app` trên GitHub là bản đầy đủ.
- **Báo cáo:** `deliverables/report/CO5179-miniproject-report.docx` và `.pdf` (14 trang, 4 bảng, 3 hình, 2 phụ lục). Đã soát ngày 12/11: số khớp `experiments/results_table.csv`; đã sửa thứ tự đánh số hình, đánh số mục, câu mô tả cách phân loại lỗi (tự động, không phải thủ công) và các câu nói quá. Dựng lại bằng `deliverables/report/build_report.py`.
- **Slide seminar:** `deliverables/seminar/CO5179-seminar-text-to-sql.pptx` và `.pdf` (18 trang, có ghi chú người nói). Đã soát.
- **Slide mini-project:** `deliverables/miniproject-slides/CO5179-miniproject-slides.pptx` và `.pdf` (18 trang, có ghi chú người nói). Đã soát hai lần.
- **Kịch bản hai video:** `deliverables/video-scripts/kich-ban-video.md`. Đã đọc lại; lời nói khớp với tiêu đề và ghi chú trên slide.
- **Tờ dữ kiện:** `deliverables/FACTS.md` là nguồn sự thật cho mọi câu chữ trong báo cáo và slide.

## Còn lại (việc của nhóm)

1. Điền tên ba thành viên thay cho "Thành viên 1, 2, 3": trang bìa báo cáo (sửa trong `build_report.py` rồi dựng lại, hoặc sửa thẳng file Word), trang đầu hai bộ slide, kịch bản video.
2. Quay hai video theo kịch bản; điền hai link vào chỗ `[điền link video ...]` (báo cáo mục 7.4 và kịch bản).
3. Hỏi thầy về tỷ trọng mini-project (trang nộp ghi 40%, đề cương ghi 70%).
4. Tạo lại API key của Meta và key của cổng 9router: cả hai đã lộ trong lịch sử chat.
5. Nộp lên LMS: báo cáo, source code, slide mini-project, link video mini-project; slide seminar và link video seminar.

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
