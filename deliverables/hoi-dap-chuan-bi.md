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
Có dấu hiệu như vậy. Bảng được viết sau khi xem lỗi trên 500 câu Mini-Dev. Ở cùng mức low trên Mini-Dev, Agent
không bảng đạt 79,4%, hai lần có bảng đạt 82,0% và 82,4%: tăng khoảng 2,8 điểm (khoảng tin cậy 95% từ 0,0 đến
+5,6). Trên 579 câu BIRD dev không trùng Mini-Dev, Agent 58,9% và 57,5%, Agent + bảng 57,5% hai lần: −0,7 điểm
(từ −2,4 đến +1,2), và vẫn không giúp sau khi bỏ các câu có đáp án chuẩn sai. Vì vậy nhóm nói rõ: lợi ích của bảng
tự kiểm chỉ thấy trên bộ câu hỏi đã dùng để viết nó.

**5. Trên câu hỏi mới, tương tác với database còn giúp không?**
Có xu hướng giúp, nhưng ít và chưa chắc chắn. Trên 579 câu độc lập, viết một lần đạt 57,2% và 55,3%, Agent đạt
58,9% và 57,5% (mỗi cấu hình 2 lần chạy): Agent hơn khoảng 2,0 điểm, khoảng tin cậy 95% từ −0,2 đến +4,1, tức là
còn chạm 0. Trên Mini-Dev mức tăng khoảng 15 điểm. Một lý do: một mô hình khác (Claude Sonnet 5.5) đánh giá mù
SQL chuẩn và thấy 30/100 câu ngẫu nhiên của bộ độc lập sai, so với 1/100 ở Mini-Dev. Lỗi hay gặp nhất là đếm số dòng
sau JOIN thay vì số bệnh nhân. Ví dụ câu 1113 hỏi "defence aggression class" nhưng đáp án chuẩn lấy cột
`chanceCreationShootingClass`. Khi bỏ các câu có đáp án sai hoặc còn tranh cãi, số câu chỉ Agent đúng so với chỉ
viết một lần đúng là 22 và 11 (p = 0,08, tính trên lần chạy đầu). Đây là đánh giá của một mô hình, không phải chuyên
gia gán nhãn lại. Cách chấm nới lỏng (làm tròn số, bỏ qua thứ tự cột) chỉ thêm 2 đến 4 câu mỗi lần chạy, nên khoảng
cách giữa hai bộ chủ yếu do nhãn, không phải do độ khắt khe của EX.

**6. Kết quả có ý nghĩa thống kê không?**
Mini-Dev: khoảng cách khoảng 15 điểm giữa viết một lần và Agent lớn hơn nhiều so với dao động 1 đến 4 điểm giữa
các lần chạy. Các khác biệt 2 đến 3 điểm được kiểm định theo từng câu (McNemar, bootstrap): bảng tự kiểm trên
Mini-Dev nằm sát ngưỡng (khoảng tin cậy từ 0,0), Agent so với viết một lần trên bộ độc lập chưa đạt (từ −0,2),
bảng tự kiểm trên bộ độc lập không có tác dụng.

**7. Vì sao chọn mức suy luận low?**
Agent + bảng tự kiểm ở low đạt 84,2% (2 lần chạy: 83,2% và 85,2%) với 0,0022 USD/câu. Hai lần chạy lại ngày 14 và
16/11 đạt 82,0% và 82,4%, nên trung bình bốn lần khoảng 83,2%, ngang medium (83,7%, 3 lần chạy) mà rẻ hơn. Chênh lệch
giữa low và medium nằm trong dao động giữa các lần chạy, nên lý do chọn low là chi phí, không phải độ chính xác.
Với Agent không có bảng, medium/high/max cho 80,7/80,8/79,8% trong khi chi phí tăng từ 0,0024 lên 0,0039 USD/câu.

**8. Bỏ phiếu ba lần có đáng không?**
Không trong phạm vi đã thử: 84,2% (1 lần chạy), bằng cấu hình đơn ở low, nhưng 0,0068 USD và 53 giây mỗi câu,
gấp khoảng ba lần chi phí. Ở 387/500 câu cả ba lượt đã đồng thuận nên bỏ phiếu ít khi thay đổi đáp án.

**9. Chi phí tính thế nào?**
Ước tính từ số token và bảng giá Meta ngày 11/11/2026. Trang giá không nói token suy luận tính thế nào nên nhóm tính
như token đầu ra; vì vậy mọi con số USD là ước tính.

**10. So với Claude, GPT thì sao?**
Nhóm đã tự đo thêm **Claude Sonnet 5.5 (mức high)** trên cả 4 phương pháp (mỗi cấu hình 1 lần chạy, 500 câu Mini-Dev, 0 lỗi API): Viết một lần đạt **88,6%** (0,0152 USD/câu), Tự sửa lỗi **90,2%** (0,0153 USD/câu, sửa đúng 5/5 câu lỗi), Agent **90,0%** (0,0336 USD/câu) và Agent + bảng tự kiểm **90,6%** (0,0365 USD/câu). So với bảng công bố của BIRD (Viết một lần: Opus 5.5 90,0%, GPT-6.1 Sol 88,0%, Sonnet 5.5 86,6%), kết quả cho thấy hai ý: (1) ở mô hình đầu bảng, Viết một lần đã rất cao nên lợi ích từ Agent thu hẹp hẳn (chỉ tăng +1,4 đến +2,0 điểm, KTC 95% đều cắt 0) trong khi chi phí tăng hơn gấp đôi, nên Tự sửa lỗi (90,2%) hợp lý hơn Agent; (2) Ember + Agent + bảng tự kiểm (84,2%, 0,0022 USD/câu) vẫn rẻ hơn khoảng 7 lần so với Sonnet tự sửa lỗi và 16 lần so với Sonnet Agent.

**11. Đưa vào doanh nghiệp có an toàn không?**
Mọi truy vấn chạy trên kết nối chỉ đọc, chỉ nhận một câu SELECT, có giới hạn thời gian; demo câu 15 cho thấy DELETE
bị chặn. Ngoài ra hiển thị SQL và từng bước để người dùng kiểm tra.

**12. Liên hệ với nội dung môn học?**
Bài AI/GenAI/Agentic AI: Viết một lần là model đơn lẻ; tự sửa lỗi và Agent là tool calling trong vòng lặp
Goal → Plan → Act → Observe. Lớp chỉ đọc là guardrail. Kết quả "tăng mức suy luận giúp ít, hành động trên môi
trường giúp nhiều" khớp ý bài giảng rằng test-time compute không phải tất cả.

**13. Hạn chế lớn nhất?**
Một số cấu hình mới chạy 1 lần; bảng tự kiểm viết trên chính tập test và không giúp trên bộ độc lập; khoảng 30%
nhãn của BIRD dev sai theo đánh giá mù của một mô hình (chưa phải chuyên gia); chỉ SQLite, câu hỏi tiếng Anh,
11 database; chi phí là ước tính.

**14. Nếu có thêm thời gian sẽ làm gì?**
Nhờ chuyên gia gán nhãn lại các câu bị đánh giá sai để đo lại trên nhãn sạch; viết bảng tự kiểm từ một bộ câu hỏi
riêng rồi đánh giá trên bộ khác; thử trên PostgreSQL với schema lớn hơn; đưa bước hỏi lại người dùng (đã có trong
demo) vào thực nghiệm.

**15. Nếu người dùng hỏi mơ hồ thì sao?**
Demo có tuỳ chọn cho model hỏi lại: một lượt gọi kiểm tra câu hỏi có nhiều cách hiểu không, nếu có thì đưa ra
các lựa chọn cụ thể và lựa chọn của người dùng được thêm vào ghi chú nghiệp vụ. Thử với Meta thật đạt 3/3:
hỏi lại đúng câu mơ hồ, không hỏi thừa hai câu rõ. Đây là xu hướng "hệ thống được phép hỏi lại" nêu ở seminar.

**16. Demo có chạy được trên máy khác không?**
Có. `run_demo.cmd` (Windows) và `sh run_demo.sh` (macOS, Linux) tự cài thư viện, có hoặc không có `uv`. CI trên
GitHub khởi động demo bằng đúng hai file này trên Windows, macOS và Ubuntu ngày 14/11/2026, cả 6 tổ hợp đạt.
