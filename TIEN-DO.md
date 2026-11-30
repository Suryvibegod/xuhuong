# Trạng thái bàn giao CO5179

Hướng chung: đo lợi ích và chi phí của tương tác với database; đề xuất trong phạm vi cấu hình đã thử và nêu rõ giới hạn. `project.json` là cấu hình chung.

## Đã hoàn thiện

- Số liệu benchmark lịch sử ở `experiments/`: 32 lượt hợp lệ, 19 cấu hình; mỗi lượt đủ 500 câu. Không cộng kiểm tra demo vào các bảng này.
- Cấu hình đề xuất: Ember, Agent + bảng tự kiểm, low. `configs/run.yaml` và demo dùng cùng mặc định. Phương án thay thế là Ember tự sửa lỗi ở medium.
- Tối 12/11: soát lại báo cáo, slide mini-project và kịch bản. Hình trong báo cáo được đánh số theo thứ tự xuất hiện (Hình 2 là mức suy luận, Hình 3 là chi phí), mục được đánh số lại từ 1, Bảng 3 ghi đúng là phân loại lỗi tự động (không phải kiểm tra thủ công), bỏ các câu nói quá. Đã dựng lại bằng `scripts/build_deliverables.ps1`; kiểm tra nhất quán và 8 bài test đều qua.
- Báo cáo DOCX/PDF, hai bộ slide PPTX/PDF, dữ kiện và kịch bản được đồng bộ về cách diễn giải số lần lặp, chi phí ước tính, thời gian trung bình, giới hạn bảng tự kiểm và các tình huống demo.
- Speaker notes của cả hai bộ slide được dựng trực tiếp từ `deliverables/video-scripts/kich-ban-video.md`.
- Mã dựng slide dùng đường dẫn tương đối, thư viện dùng chung trong `deliverables/shared/`, dependency khóa trong `package-lock.json`. Dependency Python khóa trong `uv.lock`.
- Demo có chế độ xem SQL tham chiếu và chế độ gọi Meta; không trình bày SQL tham chiếu như đầu ra model.
- Tám bài kiểm tra offline bao gồm 14 SQL tham chiếu, chặn ghi dữ liệu, timeout, database lỗi, đầu vào thay đổi, kết quả cũ và luồng giao diện với client kiểm thử.
- Đã kiểm tra Meta thật với Ember medium: 9 lượt kiểm tra gọi API thành công trên câu 9/11/15 và ba phương pháp; sáu câu đọc đúng tham chiếu. DELETE bị chặn, hoặc model trả SELECT chỉ đọc. Các quan sát này là kiểm tra tích hợp riêng trên database tổng hợp, không bảo đảm đầu ra lần sau.
- Đã kiểm tra thêm mặc định mới: Ember low, Agent bật bảng tự kiểm; cả 9 lượt kiểm tra API thành công, sáu câu đọc trùng tham chiếu, lệnh ghi bị chặn hoặc chuyển thành SELECT. Một lượt trước đó có lỗi mạng/timeout, được giữ riêng trong nhật ký. Demo giới hạn timeout và số lần thử lại để hiển thị lỗi thay vì chờ vô hạn.

- 14/11: chạy lại toàn luồng. Kiểm tra nhất quán (cả bản đã dựng) và 8 bài test offline qua; demo khởi động và trả trang; Meta thật với mặc định: lần đầu 8/9 (1 `ImportError` thoáng qua), lần lại 9/9, câu 9 viết một lần sai. Chi tiết trong `verification/`.
- 14/11: kiểm tra trên 579 câu BIRD dev không trùng Mini-Dev (`heldout/`): viết một lần 57,2%, Agent 58,9%, Agent + bảng tự kiểm 57,5% (Ember low, 1 lần chạy mỗi cấu hình); các chênh lệch không có ý nghĩa thống kê. 14/20 câu Agent sai có SQL chuẩn đáng ngờ. Báo cáo mục 4.9, slide mini-project 10/15/17/18, kịch bản và README đã cập nhật.
- 14/11: demo chạy trên mọi máy: `run_demo.cmd` / `sh run_demo.sh` (có hoặc không có uv), `check_demo.cmd` kiểm tra trước giờ demo, chế độ phát lại khi mất mạng. CI GitHub khởi động demo trên Windows, macOS, Ubuntu; 6/6 tổ hợp đạt. 9 bài test offline.
- Tài liệu chuẩn bị gặp giảng viên: `deliverables/hoi-dap-chuan-bi.md`.
- 16-17/11: khai thác thêm. Mini-Dev ở mức low: Agent không bảng 79,4%, có bảng 82,0% và 82,4% (bảng tự kiểm +2,8 điểm). Bộ độc lập: viết một lần lần 2 55,3%, Agent + bảng lần 2 57,5%; Agent hơn viết một lần +2,7 điểm khi mới có 1 lượt Agent. Kiểm tra mù SQL chuẩn (Claude Sonnet 5.5, `heldout/audit/`): sai 30% ở bộ độc lập so với 1% ở Mini-Dev. Cách chấm nới lỏng chỉ thêm vài câu mỗi lần chạy (`heldout/lenient.json`). Demo có thêm tuỳ chọn hỏi lại khi câu hỏi mơ hồ (Meta thật 3/3). Hai lần chạy lặp bị Meta trả 404 khi khởi động (không tốn phí).
- 17-20/11: chạy lại hai lượt lặp. Tập độc lập, Agent lần 2: 57,5%; với 2 lượt mỗi cấu hình, Agent hơn viết một lần +2,0 điểm (KTC 95% −0,2 đến +4,1, chưa chắc chắn), bảng tự kiểm −0,7 (−2,4 đến +1,2). Lượt Mini-Dev Agent không bảng lần 2 chạy xong trên Modal nhưng log chỉ lấy được 363/500 câu (máy ngủ giữa chừng), nên không dùng. Câu chữ trong báo cáo và slide về bộ độc lập giờ sinh tự động từ khoảng tin cậy.

- 26/11: điền tên và mã số ba thành viên vào báo cáo, hai bộ slide, kịch bản và `project.json`. Kịch bản hai video được viết lại thành lời đọc, chia cho ba người (Tuấn, Hoàng, Nam), kèm thời lượng ước tính và chỉ dẫn cách nói từng slide: seminar khoảng 11 phút 30 giây, mini-project khoảng 19 phút 30 giây gồm 4 phút demo. Ghi chú người nói trong hai bộ slide được dựng lại từ kịch bản này; kiểm tra nhất quán và 11 bài test qua.

- 26/11 (tối): rút gọn chữ trên hai bộ slide theo yêu cầu của nhóm: mỗi slide chỉ còn ý chính và con số (bảng, ô số lớn, gạch đầu dòng ngắn), cỡ chữ lớn hơn; toàn bộ lời nói nằm trong ghi chú người nói. Tiêu đề slide trong kịch bản được đồng bộ lại.

- 28-29/11: kịch bản viết để đọc nguyên văn và chia đều cho ba người (mỗi người khoảng 10 phút cho cả hai video; seminar: Tuấn slide 1-5, Hoàng 6-11, Nam 12-18; mini-project, chia lại ngày 29/11 để mỗi người một đoạn liền mạch: Hoàng 1-8, Nam 9-15, Tuấn 16-18 gồm demo). Phần demo có dòng "Bấm" và "Đọc" cho từng bước. Mỗi người tự quay phần mình rồi ghép; hướng dẫn quay, đặt tên file và ghép nằm ở đầu kịch bản.

- 30/11: trang đầu hai bộ slide theo bố cục nhóm tự sửa (tên nhóm và ba thành viên căn giữa, mỗi người một dòng; bỏ dòng phụ đề). Tiêu đề và nhãn trên slide đổi sang cách viết bình thường, bỏ kiểu khẩu hiệu ("đòn bẩy", "ba điều mang về", "cái giá"...); lời đọc sửa theo ở những chỗ nhắc tới các nhãn đó.

- 01/12: viết lại toàn bộ lời đọc của hai video theo giọng nói bình thường của người thuyết trình (câu đầy đủ, bỏ kiểu câu khẩu hiệu và dấu hai chấm để "chốt ý"); số liệu và phân công không đổi. Thời lượng ước tính mới: seminar khoảng 13 phút 30 giây, mini-project khoảng 21 phút.

## Còn cần trước khi nộp

1. Điền link hai video sau khi quay. Tên và mã số ba thành viên đã điền ngày 26/11 (báo cáo, hai bộ slide, kịch bản, `project.json`).
2. Quay hai video, trình bày đầu ra thực tế; không hứa một phương pháp nhất định sẽ thất bại.
3. Xác nhận với giảng viên tỷ trọng mini-project (đề cương 70%, trang nộp 40%).
4. Log thực nghiệm gốc chưa được kiểm toán lại trong checkout này. Báo cáo đang dùng bảng tổng hợp lịch sử có sẵn.

Hạn trong bản chụp LMS: trước 00:00 ngày 12/12/2026, tức hoàn tất trong ngày 11/12. Trạng thái LMS hiện tại chưa được kiểm tra lại.

## Tái tạo

Xem README và DEMO.md. Chạy `python scripts/check_consistency.py` trước khi dựng; `npm ci && npm run slides` dựng hai bộ slide, `uv run --locked --extra report python deliverables/report/build_report.py` dựng báo cáo. API key chỉ nằm trong environment hoặc cấu hình riêng ngoài repo.
