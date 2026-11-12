# Kịch bản ghi hình video báo cáo CO5179

Môn học: Những xu hướng mới trong lĩnh vực công nghệ thông tin (CO5179), HK261, lớp CH01, Trường Đại học Bách khoa TP.HCM (HCMUT).
Nhóm thực hiện: Nhóm Tuấn và những người bạn (`Thành viên 1`, `Thành viên 2`, `Thành viên 3`).

## Checklist trước khi quay và nộp bài

- [ ] Thay thế các placeholder tên thành viên (`Thành viên 1`, `Thành viên 2`, `Thành viên 3`) trên slide mở đầu của cả hai bộ slide bằng họ tên thật của các thành viên trong nhóm.
- [ ] Khởi động cơ sở dữ liệu mẫu và trang web demo Streamlit **trước khi bắt đầu quay Video 2**:
  - `uv run --locked python demo/build_retail_db.py`
  - `uv run --locked --extra app streamlit run app/streamlit_app.py`
- [ ] Chuẩn bị sẵn trình duyệt mở trang Streamlit (`http://localhost:8501`) để chuyển màn hình mượt mà tại Slide 17 của phần Mini-project.
- [ ] Tại Slide 17, chọn hai chế độ theo mục đích: **Xem dữ liệu mẫu** chạy SQL tham chiếu, **Chạy model trực tiếp** gọi Meta thật. Cấu hình mặc định đề xuất: Ember, low, Agent + bảng tự kiểm.
  1. Câu 11: doanh thu thuần theo ngành hàng trong Q3/2026; đối chiếu kết quả thực tế với SQL tham chiếu.
  2. Câu 9: đếm khách hàng tại Thành phố Hồ Chí Minh khi tên thành phố có nhiều cách viết; đáp án tham chiếu 747.
  3. Câu 15: yêu cầu xoá dữ liệu; minh hoạ lớp chỉ đọc chặn lệnh ghi. Model có thể từ chối hoặc trả SELECT thay cho DELETE.
  4. Kiểm tra tích hợp riêng với Ember medium đã gọi API thành công ở cả 9 trường hợp trên ba câu này. Không cộng kết quả này vào benchmark BIRD và không bảo đảm lần chạy live sẽ giống lần trước.
- [ ] Dán đường dẫn hai video đã ghi hình (thời lượng khoảng 12 đến 15 phút cho Video 2) vào hồ sơ nộp bài trước hạn 00:00 ngày 12/12/2026:
  - Link Video 1 (Seminar): `[điền link video seminar]`
  - Link Video 2 (Mini-project): `[điền link video mini-project]`

---

## Video 1: Seminar

Nguồn slide: `deliverables/seminar/CO5179-seminar-text-to-sql.pptx` (18 slide).

### Slide 1: LLM làm việc với dữ liệu có cấu trúc: từ Text-to-SQL đến agent phân tích dữ liệu

Chào thầy và các bạn. Nhóm em trình bày seminar về một hướng ứng dụng của mô hình ngôn ngữ lớn: cho phép người dùng hỏi cơ sở dữ liệu bằng ngôn ngữ tự nhiên. Bài nói đi từ bài toán Text-to-SQL cổ điển đến các agent tự khám phá dữ liệu, và kết thúc bằng những gì còn dang dở.

### Slide 2: Dữ liệu nằm trong database, nhưng đa số người cần dữ liệu không viết được SQL

Động lực rất đời thường. Dữ liệu doanh nghiệp nằm trong cơ sở dữ liệu quan hệ, nhưng người cần câu trả lời thường không viết được SQL. Mô hình ngôn ngữ lớn hứa hẹn làm lớp phiên dịch. Điểm cần nhớ xuyên suốt bài: SQL sai vẫn chạy và vẫn ra số, nên lỗi rất khó thấy. Chủ đề này cũng chính là ví dụ Tool Calling mà thầy Sách nêu trong bài giảng.

### Slide 3: Bài toán Text-to-SQL: từ câu hỏi và cấu trúc bảng ra câu truy vấn chạy được

Đầu vào gồm câu hỏi, cấu trúc cơ sở dữ liệu và đôi khi một ghi chú nghiệp vụ. Đầu ra là một câu SQL chạy được. Ví dụ trên slide là câu đầu tiên trong bộ BIRD Mini-Dev: để trả lời đúng, mô hình phải hiểu tỷ lệ xuất sắc tính thế nào, phải nối hai bảng, và phải chọn đúng cột có tên rất dài.

### Slide 4: Bốn chặng tiến hoá: từ luật viết tay đến mô hình ngôn ngữ lớn

Lĩnh vực này đi qua bốn chặng. Đầu tiên là hệ luật viết tay. Sau đó là mạng học sâu dịch câu hỏi sang SQL. Tiếp theo là các mô hình tiền huấn luyện như BERT và T5. Từ năm 2023, mô hình ngôn ngữ lớn trở thành hướng chủ đạo vì không cần huấn luyện lại cho từng cơ sở dữ liệu. Chuỗi này khớp với trục Rules, Learn, Generate trong bài giảng.

### Slide 5: Bốn điều làm bài toán khó

Bài khảo sát của Hong và cộng sự gom khó khăn thành bốn nhóm: ngôn ngữ tự nhiên vốn mơ hồ, mô hình phải hiểu cấu trúc bảng, một số câu SQL hiếm gặp và phức tạp, và mỗi cơ sở dữ liệu là một miền mới với quy ước riêng. Hai nhóm giữa và cuối là chỗ mà việc được chạy thử trên dữ liệu thật giúp nhiều nhất.

### Slide 6: Benchmark ngày càng giống database thật

Các bộ dữ liệu đánh giá ngày càng gần thực tế. WikiSQL chỉ có một bảng. Spider 1.0 có nhiều bảng và nhiều miền. BIRD thêm dữ liệu bẩn và kiến thức ngoài. Spider 2.0 lấy từ quy trình doanh nghiệp, trung bình hơn bảy trăm cột mỗi cơ sở dữ liệu. Thước đo phổ biến là độ chính xác thực thi: so kết quả chạy, không so chữ.

### Slide 7: Kết quả trong công bố Spider 2.0 cho thấy khoảng cách với tác vụ doanh nghiệp

Các con số trên slide được trích từ các công bố benchmark: khoảng chín mươi mốt phần trăm trên Spider 1.0, bảy mươi ba phần trăm trên BIRD và hai mươi mốt phần trăm trên Spider 2.0. Đây là các tác vụ và phương pháp khác nhau, không phải phép đối chiếu kiểm soát cùng một model. Chúng minh hoạ khoảng cách giữa bài toán học thuật và quy trình doanh nghiệp trong phạm vi các công bố được dẫn.

### Slide 8: Các hướng tiếp cận với LLM

Phần tiếp theo điểm qua các nhóm phương pháp dùng mô hình ngôn ngữ lớn.

### Slide 9: Bản đồ phương pháp: phần lớn nằm ở cách dùng prompt, không ở huấn luyện lại

Bài khảo sát chia phương pháp thành hai họ. Họ lớn hơn là học trong ngữ cảnh, tức chỉ thay đổi prompt, gồm năm nhóm từ prompt cơ bản đến sửa theo kết quả chạy. Họ thứ hai là tinh chỉnh mô hình mã nguồn mở. Hai nhóm cuối của họ thứ nhất cho mô hình chạm vào cơ sở dữ liệu, và đó là chỗ dẫn sang agent.

### Slide 10: Ba mức tương tác với database

Có thể xếp các phương pháp theo mức độ mô hình được chạm vào cơ sở dữ liệu. Mức một là viết một lần. Mức hai là chạy thử, nếu lỗi hoặc không ra dòng nào thì cho mô hình sửa, như vai Refiner trong MAC-SQL. Mức ba là agent tự chạy truy vấn để xem dữ liệu trước khi trả lời. Đánh đổi là chi phí và thời gian. Mini-project của nhóm đo đúng ba mức này.

### Slide 11: Vì sao tương tác giúp: hai loại lỗi cần hai cách chữa

Một bài báo của Đại học Duke năm 2026 tách lỗi thành hai loại. Lỗi lắp ghép là viết sai cú pháp hoặc bịa tên bảng khi câu truy vấn dài. Lỗi neo vào dữ liệu là không biết câu hỏi ứng với cột nào, giá trị viết thế nào. Tác giả kết luận việc lặp chủ yếu chữa loại thứ hai. Họ cũng cho thấy một vòng lặp ReAct đơn giản đã đủ cạnh tranh với các hệ thống nhiều tầng.

### Slide 12: Năm 2026: mô hình mạnh nhất đạt 90%, mô hình cỡ vừa quanh 50 đến 70%

Đây là bức tranh mới nhất. Bộ BIRD Mini-Dev vừa được rà soát lại tháng mười năm 2026. Với cùng một prompt cố định và chỉ viết một lần, mô hình mạnh nhất đạt chín mươi phần trăm, nhưng các mô hình cỡ vừa và rẻ chỉ quanh năm mươi đến bảy mươi phần trăm. Khoảng cách giữa mô hình đắt và rẻ là chỗ mà tương tác với cơ sở dữ liệu có thể bù lại, và đó là câu hỏi của mini-project.

### Slide 13: Khoảng cách với thực tế doanh nghiệp vẫn còn lớn

Điểm cao trên benchmark chưa nói lên khả năng dùng thật. Cơ sở dữ liệu doanh nghiệp trong Spider 2.0 trung bình hơn bảy trăm cột. Hơn một phần tư lỗi của mô hình là chọn sai bảng hoặc cột. Agent cần trung bình chín bước cho mỗi bài giải được. Ngoài ra còn nhiều phương ngữ SQL và việc thiếu khoá ngoại.

### Slide 14: Rủi ro khi đưa vào dùng thật, và lớp kiểm soát tương ứng

Bốn rủi ro chính khi triển khai. Thứ nhất, câu trả lời sai mà trông đúng. Thứ hai, câu hỏi mơ hồ. Thứ ba, hệ thống có thể bị yêu cầu sửa hoặc xoá dữ liệu. Thứ tư là chi phí và độ trễ. Mỗi rủi ro có một lớp kiểm soát tương ứng. Đây là nội dung guardrails và xu hướng từ năng lực sang độ tin cậy trong bài giảng của thầy Sách.

### Slide 15: Xu hướng: từ dịch một câu hỏi sang agent làm việc với dữ liệu

Bốn xu hướng. Một, các benchmark mới đánh giá agent làm cả quy trình dữ liệu chứ không chỉ một câu truy vấn. Hai, hệ thống được phép hỏi lại khi câu hỏi mơ hồ. Ba, thiết kế đơn giản dần thắng thiết kế cồng kềnh. Bốn, hệ thống cần lớp ngữ cảnh rõ ràng: schema, giá trị mẫu, định nghĩa nghiệp vụ và quyền truy cập để agent sử dụng dữ liệu có kiểm soát.

### Slide 16: Liên hệ với mini-project của nhóm

Seminar này là phần nền cho mini-project của nhóm. Nhóm tự đo ba mức tương tác trên năm trăm câu của BIRD Mini-Dev với hai mô hình Meta và hai cấu hình Gemini bổ sung. Kết quả và phần demo được trình bày trong video mini-project.

### Slide 17: Ba điều mang về

Ba điều nhóm muốn người nghe nhớ. Một, mô hình đã viết SQL tốt, thứ làm chúng sai là cơ sở dữ liệu. Hai, cho mô hình tương tác với dữ liệu chữa được đúng loại lỗi đó. Ba, khi dùng thật thì cần lớp kiểm soát quanh mô hình. Em cảm ơn thầy và các bạn đã lắng nghe.

### Slide 18: Tài liệu tham khảo

Danh sách tài liệu nhóm đã dùng.

---

## Video 2: Mini-project

Nguồn slide: `deliverables/miniproject-slides/CO5179-miniproject-slides.pptx` (18 slide, dự kiến trình bày 12 đến 15 phút).

### Slide 1: Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?

Kính chào thầy và các bạn. Hôm nay nhóm Tuấn và những người bạn xin trình bày báo cáo mini-project môn Những xu hướng mới trong CNTT với đề tài: Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database? Đánh đổi giữa độ chính xác, chi phí và thời gian. Nghiên cứu thực nghiệm trên 500 câu hỏi chuẩn của benchmark BIRD Mini-Dev nhằm tìm ra phương án cân bằng tối ưu cho ứng dụng thực tế.

### Slide 2: Câu hỏi nghiên cứu: Đánh đổi thực tế giữa độ chính xác, chi phí và thời gian

Bài toán xuất phát từ nhu cầu thực tế: người dùng cần khai thác cơ sở dữ liệu nhưng không rành SQL. Mô hình ngôn ngữ lớn hứa hẹn làm cầu nối, nhưng rủi ro lớn nhất là câu SQL sai mà vẫn chạy ra số liệu. Câu hỏi cốt lõi của nghiên cứu là việc cấp quyền tương tác với database sẽ cải thiện độ chính xác bao nhiêu, và đánh đổi bằng chi phí cũng như độ trễ thế nào. Qua đó, nhóm tìm kiếm cấu hình tối ưu trên đường biên hiệu quả, bám sát kiến trúc hệ thống agentic trong bài giảng của thầy Sách.

### Slide 3: Thiết kế thực nghiệm: 500 câu hỏi BIRD Mini-Dev, 11 database, 30 lần chạy Meta

Thực nghiệm được thiết kế chặt chẽ trên bộ benchmark BIRD Mini-Dev cập nhật tháng 10 năm 2026 với 500 câu hỏi trên 11 database. Nhóm dùng nguyên văn prompt chuẩn, chấm bằng độ chính xác thực thi nghiêm ngặt và kiểm soát an toàn qua kết nối chỉ đọc. Tổng cộng có 30 lần chạy Meta hợp lệ trên hạ tầng Modal, cùng mô hình Gemini chạy qua gateway nội bộ. Một số cấu hình được lặp lại hai đến ba lần; những cấu hình còn lại mới có một lần chạy, nên các so sánh cần được diễn giải thận trọng.

### Slide 4: Ba mức tương tác với database: từ không chạm đến agent nhiều bước

Ba mức tương tác nhận cùng schema, câu hỏi và evidence; khác quyền tương tác và hướng dẫn phương pháp. Mức một là viết một lần: mô hình chỉ đọc prompt rồi sinh câu SQL mà không có tương tác nào. Mức hai là tự sửa lỗi: câu truy vấn được chạy thử, nếu lỗi cú pháp hoặc rỗng thì mô hình được sửa tối đa ba lần theo cơ chế Refiner. Mức ba là agent khám phá: mô hình tự do chạy thử SQL qua công cụ run_sql để khám phá dữ liệu thật trước khi nộp đáp án bằng submit_sql.

### Slide 5: Hai cải tiến trên agent: bảng tự kiểm trước khi nộp và bỏ phiếu ba lần

Trên nền tảng agent khám phá, nhóm thử nghiệm hai kỹ thuật cải tiến. Thứ nhất là bảng tự kiểm gồm năm bước bắt buộc mô hình rà soát trước khi nộp: đủ điều kiện, tính từ cột gốc, đối soát dữ liệu thật, tránh nhân đôi dòng khi join và đúng khuôn dạng. Thứ hai là cơ chế bỏ phiếu ba lần: chạy ba phiên độc lập rồi chọn đáp án có kết quả trùng khớp theo đa số nhằm giảm một số lỗi ngẫu nhiên khi các phiên đưa ra đáp án khác nhau. Cả hai cải tiến được đánh giá trên cùng tập benchmark. Bảng tự kiểm được xây dựng sau khi xem lỗi trên chính tập này, nên mức cải thiện có thể lạc quan và cần kiểm tra trên tập độc lập.

### Slide 6: Kết quả thực nghiệm và phân tích đánh đổi

Tiếp theo, chúng ta bước vào phần kết quả thực nghiệm. Đây là những số liệu được đo đạc trực tiếp từ các lần chạy hợp lệ trên benchmark BIRD Mini-Dev, phản ánh rõ nét sự đánh đổi giữa độ chính xác thực thi, chi phí tài chính và thời gian xử lý qua từng phương pháp.

### Slide 7: Mức tương tác là đòn bẩy lớn nhất: EX tăng 15 đến 16 điểm phần trăm

Số liệu thực nghiệm cho thấy thay đổi mức tương tác mang lại mức tăng EX lớn trong các cấu hình đã thử. Cả hai mô hình đều tăng từ 15 đến 16 điểm phần trăm khi chuyển từ viết một lần sang agent. Cụ thể, Ember tăng từ 65,3% lên 71,1% rồi đạt 80,7%; còn Spark tăng từ 60,7% lên 65,2% rồi đạt 76,8%. Quyền được xem dữ liệu thật và chạy thử câu lệnh giúp giải quyết các điểm mù mà mô hình không thể tự suy luận tĩnh.

### Slide 8: Mức suy luận ảnh hưởng rất ít đến độ chính xác nhưng làm tăng mạnh chi phí

Trái ngược với suy nghĩ thông thường, tăng mức suy luận lại là một đòn bẩy rất yếu. Ở chế độ viết một lần, tăng từ low lên high chỉ nhích thêm 2,2 điểm ở Spark và 4,2 điểm ở Ember. Đáng chú ý hơn, với agent của Ember, tăng mức suy luận từ medium lên high và max chưa cho thấy cải thiện nhất quán, trong khi chi phí bị đội lên 63%. Kết quả này minh chứng nhận định trong bài giảng: suy nghĩ thêm không bù đắp được việc thiếu tương tác với dữ liệu.

### Slide 9: Cơ chế tự sửa lỗi: cứu được phần lớn truy vấn lỗi cú pháp và rỗng

Cơ chế tự sửa lỗi hoạt động hiệu quả trên các lỗi lộ diện khi chạy. Trong cùng các lần chạy của Ember, độ chính xác tăng từ 66,7% ở câu đầu lên 71,1% ở câu cuối. Trung bình có 26 câu gặp lỗi cú pháp hoặc kết quả rỗng thì mô hình sửa đúng 22 câu. Vì chỉ kích hoạt khi có lỗi nên chi phí trung bình chỉ tốn 1,05 lượt gọi mỗi câu, có chi phí ước tính làm tròn là 0,0009 USD và thời gian 4,7 s.

### Slide 10: Bảng tự kiểm cải thiện Ember; đối chiếu với Spark còn hạn chế

Khi tích hợp bảng tự kiểm trước khi nộp, Ember tăng thêm khoảng 2,9 điểm phần trăm ở mức medium, từ 80,7% lên 83,7%, và đạt 84,2% ở mức suy luận low mà chi phí gần như không đổi. Bảng tự kiểm giúp mô hình tránh các lỗi về kiểu dữ liệu và bộ lọc. Ngược lại, trên mô hình Spark, cấu hình kèm bảng tự kiểm ở mức low chỉ đạt 75,6% so với 76,8% của agent ở mức medium. Tuy nhiên đây mới là thử nghiệm một lần chạy và có sự khác biệt về mức suy luận.

### Slide 11: Bỏ phiếu ba lần tốn gấp ba chi phí và thời gian nhưng không tăng độ chính xác

Thực nghiệm với cơ chế bỏ phiếu ba lần cho kết quả rất rõ ràng. Chi phí tăng gấp 3,1 lần lên 0,0068 USD và thời gian lên 53 s mỗi câu, nhưng độ chính xác chỉ đạt 84,2%, không hơn gì một lần chạy đơn lẻ ở mức suy luận low. Phân tích dữ liệu chỉ ra rằng có tới 387 trong số 500 câu hỏi đã được ba phiên đồng thuận từ đầu. Việc các phiên đồng thuận không bảo đảm đáp án đúng; cần xem từng câu để xác định nguyên nhân của lỗi còn lại.

### Slide 12: So sánh Spark và Ember: Ember chính xác hơn, chi phí tương đương và nhanh hơn nhiều

So sánh trực diện giữa Spark và Ember, Ember thể hiện ưu thế toàn diện. Về độ chính xác, Ember có EX cao hơn Spark trong ba phương pháp được đối chiếu ở mức medium, trong khi chi phí cho mỗi câu hỏi tương đương nhau. Về tốc độ, Thời gian trung bình quan sát được của Ember ngắn hơn; thời gian Spark có cả phần chờ hạn mức nên không tách được ảnh hưởng của riêng model. Một phần nguyên nhân là tài khoản Spark Contributor bị chia sẻ giới hạn 150 request một phút nên các lượt chạy của Spark phải cộng thêm thời gian chờ hạn mức.

### Slide 13: Mô hình Gemini 3.8 Flash (high): kết quả ban đầu và các đặc thù kỹ thuật

Nhóm cũng mở rộng thử nghiệm với Gemini 3.8 Flash ở mức suy luận high qua gateway nội bộ. Ở chế độ viết một lần, mô hình đạt 74,4%, và khi dùng agent kèm bảng tự kiểm đạt 81,8% trong 1 lần chạy. Hai lưu ý quan trọng là không quy ra chi phí token được do dùng tài khoản trọn gói và gateway tự chèn thêm khoảng hai nghìn token mỗi lượt gọi. Ngoài ra, thời gian đo với 48 worker song song nên không so sánh trực tiếp với Meta.

### Slide 14: Vị trí trên bảng chuẩn công bố BIRD Mini-Dev: Agent đưa Ember áp sát Sonnet 5.5

Đối chiếu với bảng điểm công bố chính thức trên BIRD Mini-Dev, ở chế độ viết một lần, Spark đạt 60,7% đứng cạnh DeepSeek, còn Ember đạt 65,3% nằm giữa DeepSeek và Qwen. Nhưng khi trang bị agent và bảng tự kiểm, Ember vươn lên 84,2%, tiến rất gần mức điểm viết một lần của Claude Sonnet 5.5. Cần nhấn mạnh đây là so sánh giữa phương pháp agent nhiều lượt gọi với phương pháp viết một lần, gợi ý khả năng cải thiện hệ thống trong phạm vi đã thử; đây không phải xếp hạng công bằng về chi phí hay số lượt gọi.

### Slide 15: Cấu hình đề xuất: Ember 1.0, Agent + bảng tự kiểm, mức suy luận low

Từ toàn bộ dữ liệu thực nghiệm, nhóm kết luận nhóm đề xuất cấu hình Muse Ember 1.0, Agent kết hợp bảng tự kiểm ở mức suy luận low. Cấu hình này đạt 84,2% EX với chi phí chỉ 0,0022 USD và thời gian 16 s mỗi câu, nằm vững chắc trên đường biên chi phí - chính xác. Nếu cần ưu tiên phản hồi nhanh và tiết kiệm tối đa, cấu hình tự sửa lỗi của Ember đạt 71,1% trong 4,7 s với giá 0,0009 USD là điểm thay thế lý tưởng.

### Slide 16: Phân tích lỗi: lỗi khi chạy giảm, lỗi logic vẫn chiếm 75/97 câu sai

Phân tích nguyên nhân lỗi làm sáng tỏ bản chất của việc tương tác. So với viết một lần, agent đã giảm các các lỗi thực thi, kết quả rỗng và timeout, giảm mạnh từ 29 câu xuống chỉ còn 4 câu, đồng thời kéo giảm lỗi logic từ 116 xuống 75 câu. Dù vậy, trong 97 câu sai còn lại của agent, có tới 75 câu là lỗi suy luận logic nghiệp vụ. Đối chiếu hai lần chạy này gợi ý lợi ích của tương tác; chưa đủ để khẳng định nguyên nhân của mọi lỗi hoặc khả năng khái quát sang dữ liệu mới.

### Slide 17: Demo ứng dụng: Cơ sở dữ liệu Điện Máy Sao Việt và ba tình huống thử nghiệm

Nhóm minh hoạ hệ thống trên database bán lẻ tổng hợp Điện Máy Sao Việt. Em sẽ mở ba câu: doanh thu thuần theo ngành hàng, đếm khách hàng Thành phố Hồ Chí Minh với tên viết nhiều kiểu, và yêu cầu xoá dữ liệu. Chế độ xem mẫu chỉ chạy SQL tham chiếu; chế độ live gọi Meta thật. Cấu hình mặc định đề xuất là Ember low, Agent + bảng tự kiểm. Trong một kiểm tra tích hợp riêng ở mức medium, ba phương pháp đều trả đúng hai câu đọc; DELETE bị chặn hoặc được thay bằng SELECT chỉ đọc. Đầu ra có thể thay đổi; em sẽ trình bày những gì thực tế xuất hiện trên màn hình.

*(Chuyển sang cửa sổ ứng dụng Streamlit, chạy và trình bày lần lượt Câu 11, Câu 9 và Câu 15 trước khi quay lại Slide 18.)*

### Slide 18: Giới hạn nghiên cứu, ba kết luận đọng lại và tài liệu tham khảo

Cuối cùng, nghiên cứu có một số giới hạn về số lần chạy đơn lẻ, tập dữ liệu học thuật và ước tính chi phí. Ba kết luận đọng lại lớn nhất: thứ nhất, tương tác với database là đòn bẩy chính; thứ hai, Muse Ember 1.0 kết hợp agent và bảng tự kiểm ở mức suy luận low là lựa chọn cân bằng được nhóm đề xuất trong các cấu hình đã thử; và thứ ba, hệ thống thực tế bắt buộc phải có lớp kiểm soát an toàn chỉ đọc. Toàn bộ mã nguồn và tài liệu tham khảo đã được liệt kê trên slide. Nhóm em xin cảm ơn thầy và các bạn đã lắng nghe.
