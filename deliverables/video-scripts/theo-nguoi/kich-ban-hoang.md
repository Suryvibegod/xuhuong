# Kịch bản của Nguyễn Huy Hoàng

Tách tự động từ `deliverables/video-scripts/kich-ban-video.md` bằng `scripts/split_script.py`; khi sửa lời thì sửa file chung rồi chạy lại script. Đọc nguyên văn phần lời; dòng "(Cách nói: ...)" và các dòng "Bấm" là chỉ dẫn, không đọc.

## Video 1: Seminar: slide 7 đến 12 (đoạn 2 của 3)

Tên file khi ghi: `seminar-2-hoang`. Đoạn này nối ngay sau đoạn của Tuấn; đoạn của Nam nối ngay sau. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 7: Độ chính xác cao nhất được công bố trên ba benchmark

[Người nói: Hoàng · khoảng 40 giây]

Em là Hoàng, em xin trình bày phần tiếp theo. Biểu đồ này là độ chính xác cao nhất được công bố trên ba bộ benchmark. Trên Spider 1.0 là khoảng 91%, trên BIRD là 73%, còn trên Spider 2.0 chỉ khoảng 21%. Ba con số này lấy từ các bài báo khác nhau, với tác vụ và phương pháp khác nhau, nên không so sánh trực tiếp với nhau được. Dù vậy chúng cũng cho thấy với các bài toán gần với doanh nghiệp thật, agent tốt nhất hiện nay mới giải được khoảng một phần năm số bài.

(Cách nói: chỉ ba cột từ trái sang phải.)

### Slide 8: Các hướng tiếp cận với LLM

[Người nói: Hoàng · khoảng 10 giây]

Tiếp theo em trình bày các hướng tiếp cận dùng mô hình ngôn ngữ lớn, từ cách viết một lần cho đến agent tự khám phá dữ liệu.

(Cách nói: slide chuyển phần, đọc xong thì sang slide sau.)

### Slide 9: Phân loại các phương pháp dùng LLM

[Người nói: Hoàng · khoảng 50 giây]

Bài khảo sát chia các phương pháp thành hai nhóm lớn. Nhóm thứ nhất ở bên trái là học trong ngữ cảnh, tức là giữ nguyên mô hình và chỉ thay đổi prompt. Nhóm này gồm năm loại. Loại đầu tiên là prompt cơ bản. Loại thứ hai chia bài toán thành các bước nhỏ như chọn bảng, viết SQL, sửa lỗi. Loại thứ ba tối ưu prompt, ví dụ chọn các ví dụ mẫu giống với câu hỏi. Loại thứ tư tăng cường suy luận, như cho mô hình suy nghĩ từng bước hoặc bỏ phiếu nhiều lần. Loại thứ năm sửa câu SQL dựa trên kết quả chạy. Nhóm thứ hai ở bên phải là tinh chỉnh các mô hình mã nguồn mở. Nhóm em chú ý đến hai loại cuối trong nhóm thứ nhất, vì ở đó mô hình bắt đầu được tương tác với database, và đây là bước chuyển sang agent.

(Cách nói: chỉ theo số từ 0 đến 4, rồi hai ô bên phải.)

### Slide 10: Ba mức tương tác với database

[Người nói: Hoàng · khoảng 50 giây]

Nếu xét theo mức độ mô hình được tương tác với database thì có thể chia thành ba mức. Mức thứ nhất là viết một lần, mô hình chỉ đọc mô tả bảng rồi trả lời, không được xem dữ liệu thật. Mức thứ hai là tự sửa lỗi. Câu SQL được chạy thử, nếu bị lỗi hoặc không trả về dòng nào thì mô hình xem thông báo và sửa lại. Ví dụ là thành phần Refiner trong hệ MAC-SQL. Mức thứ ba là agent khám phá. Mô hình tự chạy các truy vấn để xem giá trị thật, thử khoá nối, kiểm tra câu trả lời nháp rồi mới chốt. Ví dụ là Spider-Agent và ReAct-SQL. Càng về bên phải thì mô hình biết nhiều hơn về dữ liệu, nhưng cũng tốn nhiều lượt gọi, chi phí và thời gian hơn. Mini-project của nhóm em đo cả ba mức này.

(Cách nói: đọc chậm. Chỉ từng ô theo mũi tên.)

### Slide 11: Hai loại lỗi và cách khắc phục

[Người nói: Hoàng · khoảng 1 phút 05 giây]

Để giải thích vì sao tương tác với database có ích, em dẫn một bài báo năm 2026 của Đại học Duke. Bài báo chia lỗi thành hai loại. Loại thứ nhất là lỗi lắp ghép. Khi câu truy vấn dài và lồng nhiều tầng, mô hình dễ viết sai cú pháp hoặc tự đặt ra tên bảng, tên cột không có thật. Loại lỗi này được khắc phục bằng cách ràng buộc khuôn dạng đầu ra. Loại thứ hai, ở ô màu cam, là lỗi neo vào dữ liệu. Mô hình không biết câu hỏi đang nói đến cột nào và giá trị trong cột được viết như thế nào. Loại lỗi này được khắc phục bằng cách cho mô hình dò giá trị, thử khoá nối và xem vài dòng dữ liệu, lặp lại nhiều lần. Theo các tác giả, việc lặp chủ yếu giúp giảm loại lỗi thứ hai. Họ cũng cho thấy một vòng lặp ReAct đơn giản đạt 84,5% trên BIRD Mini-Dev bản đã sửa nhãn, và nhanh hơn tới 8 lần so với các hệ thống nhiều tầng.

(Cách nói: không đọc câu trích tiếng Anh.)

### Slide 12: Kết quả viết một lần trên BIRD Mini-Dev (10/2026)

[Người nói: Hoàng · khoảng 50 giây]

Biểu đồ này là kết quả mới nhất trên bộ BIRD Mini-Dev. Bộ này vừa được rà soát lại vào tháng 10 năm 2026, gồm 500 câu, đã được sửa lại câu hỏi, ghi chú và SQL chuẩn. Tất cả các mô hình dùng cùng một prompt và chỉ viết một lần. Mô hình cao nhất là Claude Opus 5.5, đạt 90%. Các mô hình cỡ vừa và giá rẻ ở nửa dưới biểu đồ thì chỉ đạt khoảng 50 đến 70%. Từ đây nhóm em đặt câu hỏi là nếu cho một mô hình giá rẻ tương tác với database thì có thu hẹp được khoảng cách này không. Đây cũng là câu hỏi của mini-project. Phần của em đến đây là hết. Em mời bạn Nam trình bày tiếp.

(Cách nói: chỉ cột trên cùng, rồi nửa dưới của biểu đồ.)

## Video 2: Mini-project: slide 1 đến 8 (đoạn 1 của 3)

Tên file khi ghi: `mini-1-hoang`. Đoạn này mở đầu video; đoạn của Nam nối ngay sau. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 1: Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?

[Người nói: Hoàng · khoảng 50 giây]

Em chào thầy và các bạn. Nhóm em là nhóm Tuấn và những người bạn, gồm em là Nguyễn Huy Hoàng, bạn Nguyễn Minh Tuấn và bạn Lê Đức Hoàng Nam. Đề tài mini-project của nhóm em là Text-to-SQL với mô hình ngôn ngữ lớn. Nhóm so sánh ba cách làm là để mô hình viết một lần, cho mô hình tự sửa lỗi, và dùng agent tự khám phá database. Với mỗi cách, nhóm đo độ chính xác, chi phí và thời gian trên 500 câu hỏi của bộ BIRD Mini-Dev. Bài trình bày gồm ba phần. Em trình bày câu hỏi nghiên cứu, thiết kế thực nghiệm và hai kết quả đầu tiên. Bạn Nam trình bày phần tự sửa lỗi, hai cải tiến, so sánh mô hình và cấu hình nhóm đề xuất. Cuối cùng bạn Tuấn trình bày phân tích lỗi, chạy demo và kết luận.

(Cách nói: nhìn vào camera, đọc rõ tên ba người.)

### Slide 2: Câu hỏi nghiên cứu

[Người nói: Hoàng · khoảng 1 phút]

Trước hết là câu hỏi nghiên cứu. Dữ liệu doanh nghiệp nằm trong database, nhưng phần lớn người cần dữ liệu lại không viết được SQL. Mô hình ngôn ngữ lớn có thể viết SQL thay cho họ, nhưng có rủi ro là câu SQL sai vẫn chạy và vẫn trả về kết quả. Vì vậy nhóm em muốn trả lời hai câu hỏi. Câu thứ nhất là khi cho mô hình tương tác với database, nghĩa là được chạy thử, sửa lỗi và tự khám phá dữ liệu, thì độ chính xác tăng bao nhiêu. Câu thứ hai là để có mức tăng đó thì phải tốn thêm bao nhiêu chi phí và thời gian cho mỗi câu hỏi. Từ kết quả đo, nhóm chọn ra mô hình, phương pháp và mức suy luận cân bằng nhất giữa chất lượng và chi phí. Hướng làm này liên quan đến nội dung bài giảng của thầy Sách, đó là chuyển từ một mô hình đơn lẻ sang hệ thống có gọi công cụ và agent.

(Cách nói: chỉ lần lượt ba ô từ trái sang phải.)

### Slide 3: Thiết kế thực nghiệm

[Người nói: Hoàng · khoảng 1 phút 20 giây]

Về thiết kế thực nghiệm, nhóm em dùng bộ BIRD Mini-Dev bản tháng 10 năm 2026, gồm 500 câu hỏi trên 11 database SQLite. Thước đo là độ chính xác thực thi, viết tắt là EX. Một câu được tính là đúng khi kết quả của câu SQL do mô hình viết trùng hoàn toàn với kết quả của câu SQL chuẩn. Nhóm giữ nguyên prompt chính thức của benchmark, nên kết quả viết một lần có thể so sánh với bảng điểm mà nhóm tác giả BIRD công bố. Trong tất cả các phương pháp, mô hình không được xem câu SQL chuẩn, và mọi truy vấn đều chạy qua kết nối chỉ đọc. Nhóm so sánh ba mốc mô hình. Mốc giá rẻ là hai mô hình của Meta, Muse Spark 1.3 và Muse Ember 1.0. Mốc tầm trung là Gemini 3.8 Flash. Mốc mạnh là Claude Sonnet 5.5 ở mức high và Gemini 4 Hydrogen ở mức xhigh. Tổng cộng có 30 lượt chạy với Meta, 4 lượt với Claude Sonnet 5.5 và 6 lượt với Gemini. Một số cấu hình của Meta được lặp lại hai đến ba lần, số còn lại mới chạy một lần, nên khi so sánh nhóm em sẽ nói rõ số lần chạy.

(Cách nói: đi ba cột từ trái sang phải.)

### Slide 4: Ba mức tương tác với database

[Người nói: Hoàng · khoảng 1 phút]

Nhóm so sánh ba mức tương tác. Cả ba mức dùng cùng một prompt, gồm cấu trúc bảng, câu hỏi và ghi chú, và chỉ khác nhau ở quyền truy cập database. Ở mức viết một lần, mô hình đọc prompt rồi viết SQL luôn, chỉ gọi một lượt và không chạy thử. Ở mức tự sửa lỗi, câu SQL được chạy thử. Nếu bị lỗi hoặc không trả về dòng nào thì mô hình nhận thông báo và sửa lại, tối đa ba vòng. Cách này dựa trên thành phần Refiner của MAC-SQL. Mức thứ ba là agent khám phá, ở ô màu cam. Mô hình có hai công cụ. Công cụ run_sql dùng để chạy truy vấn chỉ đọc và xem tối đa 20 dòng kết quả. Công cụ submit_sql dùng để nộp câu trả lời. Agent được dùng tối đa 12 lượt. Mức tương tác càng cao thì mô hình biết càng nhiều về dữ liệu thật, nhưng cũng tốn nhiều lượt gọi hơn.

(Cách nói: đọc chậm. Chỉ từng ô theo mũi tên. Tên công cụ đọc là "run SQL" và "submit SQL".)

### Slide 5: Hai cải tiến thử thêm cho agent

[Người nói: Hoàng · khoảng 1 phút 05 giây]

Ngoài ba mức trên, nhóm thử thêm hai cải tiến cho agent. Cải tiến thứ nhất là bảng tự kiểm. Trước khi nộp, agent phải rà lại năm mục. Mục một là câu truy vấn có đủ các điều kiện của câu hỏi và không tự thêm bộ lọc. Mục hai là các đại lượng được tính từ cột gốc. Mục ba là đã xem dữ liệu thật để biết kiểu giá trị, ví dụ phần trăm được lưu từ 0 đến 1 hay từ 0 đến 100. Mục bốn là phép nối không làm lặp dòng. Mục năm là đầu ra đúng khuôn dạng. Cải tiến thứ hai là bỏ phiếu ba lần, tức là giải cùng một câu ba lần độc lập rồi lấy kết quả mà đa số lần giải cho ra. Nhóm em xin nói trước một hạn chế. Bảng tự kiểm được viết sau khi nhóm xem lỗi trên chính 500 câu này, nên mức tăng của nó có thể cao hơn thực tế. Bạn Nam sẽ trình bày phần kiểm tra lại trên một bộ câu hỏi độc lập.

(Cách nói: chỉ ô bên trái khi đọc năm mục, rồi ô bên phải.)

### Slide 6: Kết quả thực nghiệm

[Người nói: Hoàng · khoảng 10 giây]

Tiếp theo là phần kết quả. Các con số đều được đo trên 500 câu của BIRD Mini-Dev, trừ những chỗ nhóm em nói rõ là dùng bộ khác.

(Cách nói: slide chuyển phần, đọc xong thì sang slide sau.)

### Slide 7: Độ chính xác theo mức tương tác

[Người nói: Hoàng · khoảng 1 phút 20 giây]

Kết quả đầu tiên là độ chính xác theo mức tương tác. Trên biểu đồ, cột màu đậm là Ember, cột màu nhạt là Spark, cả hai đều ở mức suy luận medium. Với Ember, viết một lần đạt 65,3%, tự sửa lỗi đạt 71,1% và agent đạt 80,7%. Với Spark, ba con số tương ứng là 60,7%, 65,2% và 76,8%. Như vậy khi chuyển từ viết một lần sang agent, cả hai mô hình đều tăng khoảng 15 đến 16 điểm phần trăm. Trong các yếu tố nhóm đã thử, đây là yếu tố làm độ chính xác tăng nhiều nhất. Nguyên nhân là khi được xem dữ liệu thật và chạy thử, mô hình biết thêm những thông tin mà cấu trúc bảng không thể hiện. Cột màu cam là Claude Sonnet 5.5 ở mức high, mỗi mức chạy một lần. Mô hình này viết một lần đã đạt 88,6%, tự sửa lỗi đạt 90,2% và agent đạt 90,0%. Cột màu xanh dương đậm là Gemini 4 Hydrogen ở mức xhigh, cũng thuộc mốc mạnh, với 88,6%, 89,2% và 90,3%. Ở hai mô hình mạnh, viết một lần đã rất cao nên tương tác chỉ thêm khoảng 1,5 đến 2 điểm. Tương tác giúp nhiều nhất ở mô hình giá rẻ.

(Cách nói: chỉ ba cột màu đậm từ trái sang phải, rồi ô số lớn, rồi ba cột màu cam và ba cột màu xanh dương đậm.)

### Slide 8: Độ chính xác và chi phí theo mức suy luận

[Người nói: Hoàng · khoảng 50 giây]

Kết quả thứ hai là về mức suy luận. Với cách viết một lần, khi tăng mức suy luận từ low lên high, Spark chỉ tăng 2,2 điểm và Ember tăng 4,2 điểm. Với agent của Ember, ở dòng màu cam, mức medium đạt 80,7%, mức high đạt 80,8% và mức max đạt 79,8%, tức là chưa thấy cải thiện. Trong khi đó chi phí mỗi câu tăng từ 0,0024 lên 0,0039 đô la, tương đương tăng 63%. Kết quả này phù hợp với một ý trong bài giảng, đó là cho mô hình suy nghĩ lâu hơn không thay thế được việc cho nó xem dữ liệu. Phần của em đến đây là hết. Em mời bạn Nam trình bày tiếp.

(Cách nói: không đọc cả bảng, chỉ dòng màu cam.)
