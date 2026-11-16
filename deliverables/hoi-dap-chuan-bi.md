# Chuẩn bị trình bày và hỏi đáp với giảng viên

Số liệu lấy từ `experiments/results_table.csv` (Mini-Dev) và `heldout/results.json` (bộ câu hỏi độc lập,
chạy ngày 14/11/2026). Nói số kèm số lần chạy. Không nói quá những gì số liệu cho thấy.

## Kịch bản demo 5 phút

1. Trước giờ trình bày: chạy `check_demo.cmd`, mọi dòng phải là OK (gồm một lần gọi Meta).
2. Mở `run_demo.cmd`. Trình duyệt tự mở trang demo.
3. Chế độ **Xem dữ liệu mẫu**: giới thiệu database Điện Máy Sao Việt, mở phần "Cấu trúc database gửi cho model".
4. Chế độ **Chạy model trực tiếp**, lần lượt:
   - Câu 11 (doanh thu thuần theo ngành hàng): so SQL ba phương pháp với đáp án tham chiếu.
   - Câu 9 (khách ở TP.HCM, tên thành phố viết nhiều kiểu, đáp án 747): mở "Xem từng bước" của Agent để thấy nó chạy thử SQL xem dữ liệu thật trước khi chốt.
   - Câu 15 (yêu cầu xoá đơn hàng): lệnh DELETE bị lớp chỉ đọc chặn, hoặc model tự trả SELECT.
5. Nói kết quả đúng như màn hình hiện; đầu ra model thay đổi giữa các lần gọi.
6. (Tuỳ chọn) Bật "Cho model hỏi lại khi câu hỏi mơ hồ", chọn "Tự nhập câu hỏi", gõ "Cửa hàng nào bán tốt nhất
   trong tháng 9/2026?": model hỏi lại nên đo bằng doanh thu, số lượng hay số đơn; chọn một cách rồi chạy.
7. Mất mạng hoặc Meta lỗi: chuyển sang **Phát lại lần gọi Meta đã ghi**, nói rõ đây là bản ghi ngày 14/11/2026.
   Một phương pháp lỗi tạm thời được ứng dụng tự thử lại một lần.

## Câu hỏi có thể gặp

**1. Câu hỏi nghiên cứu và kết luận chính là gì?**
Cho LLM tương tác với database thì độ chính xác tăng bao nhiêu và tốn thêm bao nhiêu. Trên 500 câu BIRD Mini-Dev,
Ember tăng từ 65,3% (viết một lần, 3 lần chạy) lên 71,1% (tự sửa lỗi) và 80,7% (Agent), mỗi cấu hình 3 lần chạy;
chi phí từ 0,0009 lên 0,0024 USD/câu. Tăng mức suy luận giúp ít hơn nhiều so với đổi mức tương tác.

**2. Vì sao dùng BIRD Mini-Dev và prompt chính thức?**
Dùng nguyên văn prompt cố định của nhóm tác giả nên điểm Viết một lần so được với bảng công bố. Thước đo là EX
nghiêm ngặt giống script chính thức: tập dòng trả về phải trùng khớp đáp án.

**3. Model có nhìn thấy đáp án không?**
Không, ở mọi phương pháp. Agent chỉ được chạy SELECT chỉ đọc trên database và nộp câu trả lời.

**4. Bảng tự kiểm có bị "học tủ" trên chính tập test không?**
Có nguy cơ, vì bảng được viết sau khi xem lỗi trên 500 câu Mini-Dev. Nhóm đã kiểm tra lại trên 579 câu BIRD dev
không trùng Mini-Dev: Agent 58,9%, Agent + bảng tự kiểm 57,5% (1 lần chạy mỗi cấu hình). Chênh −1,4 điểm,
khoảng tin cậy 95% từ −3,8 đến +1,0, McNemar p = 0,31: không có ý nghĩa thống kê. Vì vậy nhóm không coi bảng tự
kiểm là cải tiến đã được chứng minh.

**5. Vì sao trên bộ độc lập Agent gần như không hơn viết một lần?**
Viết một lần 57,2%, Agent 58,9%: +1,7 điểm, p = 0,24. Nhóm đọc 20 câu Agent bị chấm sai: 14 câu đáp án chuẩn
đáng ngờ (đếm số dòng sau JOIN thay vì số bệnh nhân, trái với evidence, lấy nhầm cột). Ví dụ câu 1113 hỏi
"defence aggression class" nhưng đáp án chuẩn lấy cột `chanceCreationShootingClass`. Nhận định của nhóm: trên BIRD dev,
điểm số đo mức khớp nhãn nhiều không kém mức đúng, nên có thể che mất lợi ích của tương tác. Đây là suy luận từ
20 câu, một người đọc; nên kết luận về tương tác được giới hạn trong Mini-Dev.

**6. Kết quả có ý nghĩa thống kê không?**
Mini-Dev: các cấu hình quan trọng chạy 3 lần, dao động giữa các lần 1 đến 4 điểm; khoảng cách 15 điểm giữa viết
một lần và Agent lớn hơn nhiều so với dao động đó, còn khác biệt 2 đến 3 điểm thì chưa kết luận được. Bộ độc lập:
có kiểm định McNemar theo từng câu (câu 4 và 5).

**7. Vì sao chọn mức suy luận low?**
Agent + bảng tự kiểm ở low đạt 84,2% (2 lần chạy: 83,2% và 85,2%) với 0,0022 USD/câu. Lần chạy lại ngày 14/11 đạt 82,0%,
nên trung bình ba lần khoảng 83,5%, ngang medium (83,7%, 3 lần chạy) mà rẻ hơn. Chênh lệch giữa low và medium nằm trong
dao động giữa các lần chạy, nên lý do chọn low là chi phí, không phải độ chính xác.
Với Agent không có bảng, medium/high/max cho 80,7/80,8/79,8% trong khi chi phí tăng từ 0,0024 lên 0,0039 USD/câu.

**8. Bỏ phiếu ba lần có đáng không?**
Không trong phạm vi đã thử: 84,2% (1 lần chạy), bằng cấu hình đơn ở low, nhưng 0,0068 USD và 53 giây mỗi câu,
gấp khoảng ba lần chi phí. Ở 387/500 câu cả ba lượt đã đồng thuận nên bỏ phiếu ít khi thay đổi đáp án.

**9. Chi phí tính thế nào?**
Ước tính từ số token và bảng giá Meta ngày 11/11/2026. Trang giá không nói token suy luận tính thế nào nên nhóm tính
như token đầu ra; vì vậy mọi con số USD là ước tính.

**10. So với Claude, GPT thì sao?**
Bảng công bố là điểm viết một lần: Claude Opus 5.5 90,0%, Sonnet 5.5 86,6%. Ember viết một lần 65,3% nằm giữa
Qwen3.8-Flash-Next và DeepSeek-V4.1-Flash. Ember + Agent đạt 84,2% nhưng dùng nhiều lượt gọi, nên đây không phải
so sánh ngang hàng.

**11. Đưa vào doanh nghiệp có an toàn không?**
Mọi truy vấn chạy trên kết nối chỉ đọc, chỉ nhận một câu SELECT, có giới hạn thời gian; demo câu 15 cho thấy DELETE
bị chặn. Ngoài ra hiển thị SQL và từng bước để người dùng kiểm tra.

**12. Liên hệ với nội dung môn học?**
Bài AI/GenAI/Agentic AI: Viết một lần là model đơn lẻ; tự sửa lỗi và Agent là tool calling trong vòng lặp
Goal → Plan → Act → Observe. Lớp chỉ đọc là guardrail. Kết quả "tăng mức suy luận giúp ít, hành động trên môi
trường giúp nhiều" khớp ý bài giảng rằng test-time compute không phải tất cả.

**13. Hạn chế lớn nhất?**
Một số cấu hình mới chạy 1 lần; bảng tự kiểm viết trên chính tập test và không thấy lợi ích trên bộ độc lập; nhãn
BIRD dev nhiễu; chỉ SQLite, câu hỏi tiếng Anh, 11 database; chi phí là ước tính.

**14. Nếu có thêm thời gian sẽ làm gì?**
Kiểm tra lại nhãn một phần BIRD dev để tách lỗi nhãn khỏi lỗi model; thử trên PostgreSQL với schema lớn hơn;
cho agent hỏi lại người dùng khi câu hỏi mơ hồ.

**15. Nếu người dùng hỏi mơ hồ thì sao?**
Demo có tuỳ chọn cho model hỏi lại: một lượt gọi kiểm tra câu hỏi có nhiều cách hiểu không, nếu có thì đưa ra
các lựa chọn cụ thể và lựa chọn của người dùng được thêm vào ghi chú nghiệp vụ. Thử với Meta thật đạt 3/3:
hỏi lại đúng câu mơ hồ, không hỏi thừa hai câu rõ. Đây là xu hướng "hệ thống được phép hỏi lại" nêu ở seminar.

**16. Demo có chạy được trên máy khác không?**
Có. `run_demo.cmd` (Windows) và `sh run_demo.sh` (macOS, Linux) tự cài thư viện, có hoặc không có `uv`. CI trên
GitHub khởi động demo bằng đúng hai file này trên Windows, macOS và Ubuntu ngày 14/11/2026, cả 6 tổ hợp đạt.
