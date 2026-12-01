# Kịch bản của Lê Đức Hoàng Nam

Tách tự động từ `deliverables/video-scripts/kich-ban-video.md` bằng `scripts/split_script.py`; khi sửa lời thì sửa file chung rồi chạy lại script. Đọc nguyên văn phần lời; dòng "(Cách nói: ...)" và các dòng "Bấm" là chỉ dẫn, không đọc.

## Video 1: Seminar: slide 13 đến 18 (đoạn 3 của 3)

Tên file khi ghi: `seminar-3-nam`. Đoạn này nối ngay sau đoạn của Hoàng; kết thúc video. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 13: Khoảng cách với database doanh nghiệp

[Người nói: Nam · khoảng 45 giây]

Em là Nam, em xin trình bày phần cuối. Điểm cao trên benchmark chưa có nghĩa là dùng được ngay trong thực tế. Trên slide là ba số liệu từ Spider 2.0. Database doanh nghiệp trung bình có hơn 740 cột. Có 27,6% lỗi của mô hình là do chọn sai bảng hoặc sai cột. Agent cần trung bình 9 bước để giải xong một bài. Ngoài ra còn một số khó khăn khác. Mỗi hệ thống dùng một phương ngữ SQL riêng, như BigQuery, Snowflake hay PostgreSQL. Câu truy vấn chuẩn thường dài hơn 100 dòng. Database thật cũng thường không khai báo khoá ngoại, nên mô hình phải tự đoán cách nối các bảng.

(Cách nói: chỉ ba ô số lớn, rồi ba gạch đầu dòng.)

### Slide 14: Rủi ro khi triển khai và cách kiểm soát

[Người nói: Nam · khoảng 1 phút]

Khi triển khai thật, có bốn rủi ro chính, mỗi rủi ro có một cách kiểm soát tương ứng. Rủi ro thứ nhất là kết quả sai nhưng khó phát hiện, như bạn Tuấn đã nói ở đầu bài. Cách kiểm soát là hiển thị câu SQL và các bước thực hiện, và có người kiểm tra lại với những câu hỏi quan trọng. Rủi ro thứ hai là câu hỏi mơ hồ hoặc không trả lời được. Khi đó hệ thống nên hỏi lại hoặc từ chối chứ không đoán. Rủi ro thứ ba là dữ liệu bị thay đổi hoặc bị lộ. Cách kiểm soát là dùng kết nối chỉ đọc, chỉ cho phép lệnh SELECT và phân quyền theo vai trò. Rủi ro thứ tư là chi phí và độ trễ. Hệ thống cần chọn mức tương tác phù hợp với độ khó và theo dõi chi phí của từng câu hỏi. Các nội dung này tương ứng với phần guardrails và xu hướng chuyển từ năng lực sang độ tin cậy trong bài giảng của thầy Sách.

(Cách nói: đọc theo từng cặp, chỉ ô bên trái rồi ô bên phải.)

### Slide 15: Bốn xu hướng hiện nay

[Người nói: Nam · khoảng 55 giây]

Về xu hướng, nhóm em thấy có bốn hướng chính. Thứ nhất, các benchmark chuyển sang đánh giá agent. Spider 2.0 đã có các bài biến đổi dữ liệu nhiều bước, còn BIRD 2.0 hướng tới cả quy trình phát triển, kiểm thử và bảo trì dữ liệu. Thứ hai là đánh giá có tương tác, tức là hệ thống được phép hỏi lại người dùng khi câu hỏi mơ hồ, như định hướng của BIRD-Interact. Thứ ba là kiến trúc đơn giản hơn. Một vòng lặp gồm suy nghĩ, hành động và quan sát có thể thay cho các hệ thống nhiều tầng, với chi phí và độ trễ thấp hơn. Thứ tư là chuẩn bị ngữ cảnh cho agent. Cấu trúc bảng, giá trị mẫu, định nghĩa nghiệp vụ và quyền truy cập cần được mô tả rõ ràng thì agent mới dùng dữ liệu một cách có kiểm soát.

(Cách nói: chỉ từng ô theo số từ 1 đến 4.)

### Slide 16: Liên hệ với mini-project của nhóm

[Người nói: Nam · khoảng 35 giây]

Phần seminar này là nền tảng cho mini-project của nhóm. Trong mini-project, nhóm em đo xem khi cho mô hình tương tác với database thì độ chính xác tăng bao nhiêu và chi phí tăng bao nhiêu. Nhóm đo trên 500 câu của BIRD Mini-Dev, ở cả ba mức tương tác và trên ba mốc mô hình: mốc giá rẻ là hai mô hình của Meta, mốc tầm trung là Gemini 3.8 Flash, và mốc mạnh là Claude Sonnet 5.5 và Gemini 4 Hydrogen. Nhóm dùng nguyên prompt chính thức của benchmark để có thể so sánh với bảng điểm của nhóm tác giả BIRD. Kết quả và phần demo được trình bày trong video mini-project.

(Cách nói: chỉ ô màu cam khi đọc câu hỏi của mini-project.)

### Slide 17: Kết luận

[Người nói: Nam · khoảng 40 giây]

Nhóm em xin kết luận bằng ba ý. Thứ nhất, khó khăn chính của Text-to-SQL nằm ở database. Các mô hình hiện nay đã viết SQL khá tốt, nhưng thường sai vì cấu trúc lớn, dữ liệu bẩn và quy ước riêng của từng nơi. Thứ hai, cho mô hình tương tác với database giúp giảm đúng loại lỗi này, vì khi được chạy thử và xem giá trị thật, mô hình chọn bảng, chọn cột và viết giá trị chính xác hơn. Thứ ba, khi triển khai thật thì cần có lớp kiểm soát xung quanh mô hình, gồm kết nối chỉ đọc, hiển thị các bước và theo dõi chi phí.

(Cách nói: đọc chậm, dừng một nhịp sau mỗi ý.)

### Slide 18: Tài liệu tham khảo

[Người nói: Nam · khoảng 10 giây]

Trên slide là các tài liệu nhóm em đã tham khảo. Phần thực nghiệm và demo có trong video mini-project của nhóm. Nhóm em cảm ơn thầy và các bạn đã theo dõi.

(Cách nói: không đọc danh sách. Giữ slide khoảng ba giây sau lời cảm ơn rồi mới dừng ghi hình.)

## Video 2: Mini-project: slide 9 đến 15 (đoạn 2 của 3)

Tên file khi ghi: `mini-2-nam`. Đoạn này nối ngay sau đoạn của Hoàng; đoạn của Tuấn nối ngay sau. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 9: Hiệu quả của cơ chế tự sửa lỗi

[Người nói: Nam · khoảng 45 giây]

Em là Nam, em xin trình bày tiếp về cơ chế tự sửa lỗi. Trong ba lượt chạy của Ember, câu trả lời đầu tiên đúng 66,7%, sau khi sửa thì đạt 71,1%, tức là tăng 4,4 điểm. Trung bình mỗi lượt có 26 câu bị lỗi khi chạy hoặc trả về kết quả rỗng, và mô hình sửa đúng được 22 câu trong số đó. Với Spark, trong một lượt chạy, mô hình sửa đúng 17 trên 23 câu. Cách này gần như không làm tăng chi phí. Trung bình mỗi câu chỉ cần 1,05 lượt gọi, chi phí vẫn khoảng 0,0009 đô la và thời gian khoảng 4,7 giây.

(Cách nói: chỉ ba ô số lớn theo thứ tự, rồi ô màu cam.)

### Slide 10: Bảng tự kiểm trên Mini-Dev và trên bộ câu hỏi độc lập

[Người nói: Nam · khoảng 1 phút 45 giây]

Tiếp theo là bảng tự kiểm. Kết quả ở phần này cần được đọc cẩn thận. Ô bên trái là kết quả trên 500 câu Mini-Dev. Ở mức medium, khi thêm bảng tự kiểm, Ember tăng từ 80,7% lên 83,7%. Để so sánh ở cùng mức low, nhóm chạy lại và được agent không có bảng đạt 79,4%, còn có bảng đạt 82,0% và 82,4%. Như vậy bảng tự kiểm giúp tăng khoảng 2,8 điểm. Tuy nhiên, bảng này được viết sau khi nhóm xem lỗi trên chính 500 câu đó. Vì vậy nhóm kiểm tra lại trên một bộ độc lập, ở ô màu cam, gồm 579 câu của tập BIRD dev mà nhóm chưa dùng lần nào, mỗi cấu hình chạy hai lần. Trên bộ này bảng tự kiểm không giúp gì, chênh lệch là âm 0,7 điểm. Agent chỉ cao hơn viết một lần khoảng 2 điểm, và khoảng tin cậy vẫn chứa số 0 nên chưa thể khẳng định. Một phần nguyên nhân là chất lượng nhãn của bộ độc lập. Nhóm dùng một mô hình khác để đánh giá mù 100 câu SQL chuẩn của mỗi bộ. Kết quả là khoảng 30% đáp án chuẩn của bộ độc lập bị đánh giá là sai, trong khi ở Mini-Dev chỉ là 1%. Lỗi hay gặp nhất là đếm số dòng sau phép nối chứ không đếm số bệnh nhân. Từ đó nhóm kết luận rằng lợi ích của tương tác thấy rõ trên Mini-Dev nhưng nhỏ hơn nhiều trên câu hỏi mới, còn lợi ích của bảng tự kiểm mới chỉ thấy trên bộ câu hỏi đã dùng để viết ra nó.

(Cách nói: slide dài nhất, đọc chậm. Nửa đầu chỉ ô bên trái, từ câu "Tuy nhiên" thì chuyển sang ô màu cam.)

### Slide 11: Chi phí và độ chính xác khi bỏ phiếu ba lần

[Người nói: Nam · khoảng 45 giây]

Cải tiến thứ hai là bỏ phiếu ba lần, ở dòng màu cam trong bảng. Khi bỏ phiếu, chi phí tăng gấp 3,1 lần, lên 0,0068 đô la mỗi câu, và thời gian tăng lên 53 giây mỗi câu. Trong khi đó độ chính xác là 84,2%, bằng với một lượt chạy đơn ở mức low. Nguyên nhân là ở 387 trên 500 câu, cả ba lần giải đã cho cùng một kết quả, nên việc bỏ phiếu không thay đổi được gì. Cũng cần lưu ý là ba lần giải giống nhau chưa chắc đã đúng. Với các cấu hình nhóm đã thử, bỏ phiếu làm tăng chi phí mà không tăng độ chính xác.

(Cách nói: so dòng màu cam với dòng đầu của bảng, rồi chỉ ba ô số bên dưới.)

### Slide 12: So sánh Ember và Spark ở mức medium

[Người nói: Nam · khoảng 55 giây]

Tiếp theo nhóm so sánh hai mô hình của Meta ở cùng mức medium. Về độ chính xác, Ember cao hơn Spark ở cả ba phương pháp, khoảng 4 đến 6 điểm. Cụ thể là 65,3 so với 60,7, 71,1 so với 65,2 và 80,7 so với 76,8. Về chi phí, Ember cao hơn một chút, ví dụ với agent là 0,0024 so với 0,0020 đô la mỗi câu. Về thời gian, Ember nhanh hơn nhiều. Với agent, Ember mất 17 giây mỗi câu còn Spark mất 115 giây. Tuy nhiên thời gian của Spark bao gồm cả thời gian chờ, vì gói Contributor bị giới hạn 150 yêu cầu mỗi phút cho toàn tài khoản. Vì vậy nhóm em không kết luận về tốc độ của riêng mô hình Spark.

(Cách nói: đi ba cột của bảng: độ chính xác, chi phí, thời gian. Trong mỗi ô, số bên trái là Ember, số bên phải là Spark.)

### Slide 13: Ba mốc mô hình: tương tác thêm bao nhiêu điểm?

[Người nói: Nam · khoảng 1 phút 10 giây]

Slide này đặt các mô hình vào ba mốc để xem tương tác thêm được bao nhiêu điểm ở từng mốc. Mốc giá rẻ là hai mô hình của Meta. Từ viết một lần lên agent, Spark tăng 16,1 điểm và Ember tăng 15,5 điểm, thêm bảng tự kiểm thì Ember tăng 18,4 điểm. Mốc tầm trung là Gemini 3.8 Flash. Viết một lần đạt 74,4%, agent kèm bảng tự kiểm đạt 81,8%, tăng 7,4 điểm. Mốc mạnh gồm Claude Sonnet 5.5 và Gemini 4 Hydrogen. Sonnet viết một lần đã đạt 88,6%, agent kèm bảng tự kiểm đạt 90,6%, chỉ tăng 2 điểm, trong khi chi phí tăng hơn gấp đôi, từ 0,0152 lên 0,0365 đô la mỗi câu. Với Gemini 4 Hydrogen, nhóm so bốn phương pháp trên cùng một tập câu. Viết một lần đạt 88,6%, agent đạt 90,3% và agent kèm bảng tự kiểm đạt 91,7%, tức tăng 1,7 đến 3 điểm, và kiểm định McNemar cho thấy mức tăng này chưa đủ chắc chắn. Như vậy mô hình càng mạnh thì tương tác càng ít thêm điểm. Gemini chạy qua gateway thuê bao nên nhóm không quy ra chi phí.

(Cách nói: đọc theo từng hàng của bảng từ trên xuống, dừng ở hai hàng màu cam của mốc mạnh, rồi đọc câu in đậm bên dưới.)

### Slide 14: So với bảng điểm BIRD Mini-Dev đã công bố

[Người nói: Nam · khoảng 1 phút]

Slide này đặt kết quả của nhóm cạnh bảng điểm mà nhóm tác giả BIRD đã công bố. Các cột màu xanh là số công bố, đều là viết một lần. Các cột màu cam là kết quả nhóm em tự đo. Với viết một lần, Spark đạt 60,7% gần bằng DeepSeek, Ember đạt 65,3% nằm giữa DeepSeek và Qwen, còn Sonnet 5.5 ở mức high nhóm tự đo đạt 88,6%. Khi dùng agent kèm bảng tự kiểm, Ember đạt 84,2%, tiến sát nhóm đầu bảng với chi phí rất thấp, còn Sonnet 5.5 tự sửa lỗi và agent đạt 90,2% đến 90,6%, ngang mức công bố của Opus 5.5. Gemini 4 Hydrogen agent kèm bảng tự kiểm đạt 91,4%, cao nhất trong các cấu hình nhóm em đo. Em xin lưu ý đây không phải là so sánh ngang hàng vì agent và tự sửa lỗi dùng nhiều lượt gọi, nhưng biểu đồ cho thấy cách thiết kế tương tác giúp mô hình giá rẻ bù lại phần lớn khoảng cách với mô hình lớn.

(Cách nói: chỉ các cột màu cam từ dưới lên.)

### Slide 15: Cấu hình đề xuất: Ember 1.0, agent + bảng tự kiểm, mức low

[Người nói: Nam · khoảng 1 phút 20 giây]

Từ các kết quả trên, nhóm đề xuất cấu hình cân bằng chi phí là Muse Ember 1.0, agent kèm bảng tự kiểm, mức suy luận low. Trên Mini-Dev, hai lượt chạy đầu đạt trung bình 84,2%, hai lượt chạy lại đạt 82,0% và 82,4%, trung bình bốn lượt là 83,2%. Chi phí ước tính là 0,0022 đô la mỗi câu, tức khoảng 2,2 đô la cho một nghìn câu hỏi, rẻ hơn khoảng 7 lần so với Sonnet 5.5 tự sửa lỗi và 16 lần so với Sonnet 5.5 agent. Nếu cần tiết kiệm nhất và phản hồi nhanh thì dùng Ember tự sửa lỗi, đạt 71,1% với 0,0009 đô la và khoảng 4,7 giây mỗi câu. Ngược lại, nếu ngân sách rộng và ưu tiên độ chính xác cao nhất thì chọn Claude Sonnet 5.5 tự sửa lỗi, đạt 90,2% với 0,0153 đô la mỗi câu. Nhóm vẫn giữ bảng tự kiểm cho Ember vì nó cho kết quả tốt nhất trên Mini-Dev và không làm giảm điểm trên bộ độc lập, nhưng phần lợi ích lặp lại được là của agent chứ không phải của bảng tự kiểm. Phần của em đến đây là hết. Em mời bạn Tuấn trình bày phân tích lỗi và chạy demo.

(Cách nói: chỉ ba ô số lớn, rồi hai ô bên dưới.)
