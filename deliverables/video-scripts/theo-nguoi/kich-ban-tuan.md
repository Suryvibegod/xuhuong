# Kịch bản của Nguyễn Minh Tuấn

Tách tự động từ `deliverables/video-scripts/kich-ban-video.md` bằng `scripts/split_script.py`; khi sửa lời thì sửa file chung rồi chạy lại script. Đọc nguyên văn phần lời; dòng "(Cách nói: ...)" và các dòng "Bấm" là chỉ dẫn, không đọc.

## Video 1: Seminar: slide 1 đến 6 (đoạn 1 của 3)

Tên file khi ghi: `seminar-1-tuan`. Đoạn này mở đầu video; đoạn của Hoàng nối ngay sau. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 1: LLM làm việc với dữ liệu có cấu trúc: từ Text-to-SQL đến agent phân tích dữ liệu

[Người nói: Tuấn · khoảng 45 giây]

Em chào thầy và các bạn. Nhóm em là nhóm Tuấn và những người bạn, gồm ba thành viên là em, Nguyễn Minh Tuấn, bạn Nguyễn Huy Hoàng và bạn Lê Đức Hoàng Nam. Hôm nay nhóm em trình bày seminar về việc dùng mô hình ngôn ngữ lớn để làm việc với dữ liệu có cấu trúc, bắt đầu từ bài toán Text-to-SQL rồi đến các agent phân tích dữ liệu. Hiểu đơn giản thì đây là hướng nghiên cứu giúp người dùng hỏi database bằng ngôn ngữ tự nhiên. Bài trình bày có ba phần. Em sẽ giới thiệu bài toán, những khó khăn của nó và các bộ benchmark. Sau đó bạn Hoàng trình bày các hướng tiếp cận dùng mô hình ngôn ngữ lớn và kết quả mới nhất trên BIRD. Cuối cùng bạn Nam trình bày khoảng cách với database thực tế, rủi ro và xu hướng.

(Cách nói: nhìn vào camera, đọc chậm và rõ tên ba người.)

### Slide 2: Vì sao cần Text-to-SQL

[Người nói: Tuấn · khoảng 55 giây]

Đầu tiên là lý do cần đến Text-to-SQL. Dữ liệu của doanh nghiệp thường nằm trong database, nhưng những người cần dùng dữ liệu, ví dụ như quản lý bán hàng, thì phần lớn không viết được SQL. Mỗi lần có câu hỏi mới, họ phải nhờ người biết SQL và phải chờ. Với mô hình ngôn ngữ lớn, người dùng có thể hỏi bằng ngôn ngữ tự nhiên, mô hình sẽ viết câu SQL và trả về kết quả. Tuy nhiên cách này có một rủi ro, là ô màu cam trên slide. Một câu SQL sai vẫn có thể chạy được và vẫn trả về một con số, nên người dùng rất khó biết là nó sai. Ý này nhóm em sẽ còn nhắc lại ở phần sau. Bài toán này cũng giống ví dụ về Tool Calling trong bài giảng của thầy Sách, tức là từ một câu hỏi về doanh thu, hệ thống truy vấn database, tính toán rồi trả lời.

(Cách nói: chỉ lần lượt ba ô từ trái sang phải.)

### Slide 3: Bài toán Text-to-SQL

[Người nói: Tuấn · khoảng 35 giây]

Về bài toán, đầu vào gồm câu hỏi của người dùng, cấu trúc của database, và đôi khi có thêm ghi chú nghiệp vụ. Đầu ra là một câu SQL chạy được. Ví dụ trên slide là câu đầu tiên trong bộ BIRD Mini-Dev, hỏi về các trường học ở California. Muốn trả lời đúng câu này, mô hình phải hiểu tỷ lệ xuất sắc được tính như thế nào, phải nối hai bảng với nhau và phải chọn đúng một cột có tên rất dài. Khi chấm, người ta chạy câu SQL trên database rồi so kết quả với kết quả của đáp án chuẩn.

(Cách nói: chỉ theo mũi tên trên slide. Không đọc câu SQL.)

### Slide 4: Bốn giai đoạn phát triển của Text-to-SQL

[Người nói: Tuấn · khoảng 50 giây]

Text-to-SQL đã phát triển qua bốn giai đoạn. Giai đoạn đầu dùng luật và mẫu câu viết tay cho từng database, nên chính xác trong phạm vi hẹp nhưng không mở rộng được. Giai đoạn thứ hai dùng học sâu, mạng nơ-ron học cách dịch câu hỏi sang SQL, linh hoạt hơn nhưng hay sinh ra câu SQL sai cú pháp. Giai đoạn thứ ba dùng các mô hình tiền huấn luyện như BERT và T5, hiểu ngôn ngữ tốt hơn nhưng vẫn yếu với những câu SQL phức tạp. Giai đoạn thứ tư bắt đầu từ khoảng năm 2023 với mô hình ngôn ngữ lớn. Lúc này không cần huấn luyện lại cho từng database nữa mà chỉ cần viết prompt. Bốn giai đoạn này cũng tương ứng với trục Rules, Learn, Generate trong bài giảng.

(Cách nói: chỉ vào số thứ tự của từng giai đoạn khi đọc.)

### Slide 5: Bốn khó khăn chính

[Người nói: Tuấn · khoảng 50 giây]

Theo bài khảo sát của Hong và cộng sự, bài toán này có bốn khó khăn chính. Thứ nhất là ngôn ngữ tự nhiên thường mơ hồ. Ví dụ khi hỏi về khách hàng lớn thì không rõ là lớn theo doanh thu hay theo số đơn hàng. Thứ hai là mô hình phải hiểu cấu trúc bảng, tức là phải chọn đúng bảng, đúng cột và đúng khoá nối trong hàng trăm lựa chọn. Thứ ba là có những câu SQL ít gặp và phức tạp, như truy vấn lồng nhau hoặc hàm cửa sổ. Thứ tư là mỗi database có quy ước riêng về tên gọi, định dạng ngày tháng và cách viết giá trị. Trong bốn khó khăn này, khó khăn thứ hai và thứ tư có thể giảm được nhiều nếu mô hình được chạy thử trên dữ liệu thật.

(Cách nói: chỉ từng ô theo thứ tự.)

### Slide 6: Các bộ benchmark qua từng năm

[Người nói: Tuấn · khoảng 55 giây]

Để đánh giá các phương pháp Text-to-SQL, người ta dùng các bộ benchmark, và các bộ này ngày càng gần với database thực tế. WikiSQL ra năm 2017 chỉ có một bảng, trung bình khoảng 6 cột. Spider 1.0 có nhiều bảng và nhiều lĩnh vực hơn. BIRD ra năm 2023 có thêm dữ liệu bẩn và cần kiến thức bên ngoài. Dòng màu cam là Spider 2.0, được xây dựng từ quy trình làm việc thật của doanh nghiệp, trung bình hơn 740 cột mỗi database và câu SQL dài gấp gần năm lần so với BIRD. Thước đo được dùng nhiều nhất là độ chính xác thực thi, viết tắt là EX. Với thước đo này, người ta chạy câu SQL dự đoán và câu SQL chuẩn, nếu hai kết quả trùng nhau thì tính là đúng. Phần của em đến đây là hết. Em mời bạn Hoàng trình bày tiếp.

(Cách nói: chỉ cột số cột mỗi database, đi từ trên xuống.)

## Video 2: Mini-project: slide 16 đến 18 (đoạn 3 của 3)

Tên file khi ghi: `mini-3-tuan`. Đoạn này nối ngay sau đoạn của Nam; kết thúc video. Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.

### Slide 16: Phân tích lỗi của Ember

[Người nói: Tuấn · khoảng 50 giây]

Em là Tuấn, em xin trình bày phần phân tích lỗi. Nhóm so sánh một lượt viết một lần với một lượt agent của cùng mô hình Ember. Số câu sai giảm từ 177 xuống 97. Nhóm lỗi phát hiện được khi chạy, gồm lỗi thực thi, kết quả rỗng và quá thời gian, giảm từ 29 câu xuống còn 4 câu. Lỗi logic giảm từ 116 xuống 75 câu. Tuy nhiên trong 97 câu agent còn sai thì có 75 câu là lỗi logic hoặc hiểu sai câu hỏi. Như vậy agent xử lý tốt các lỗi phát hiện được khi chạy, còn việc hiểu đúng ý câu hỏi vẫn là phần khó nhất. Sau đây em xin chạy demo.

(Cách nói: đọc bảng theo từng dòng, từ cột Viết một lần sang cột Agent. Dòng màu cam là lỗi logic.)

### Slide 17: Demo trên database bán lẻ Điện Máy Sao Việt

[Người nói: Tuấn · khoảng 35 giây lời dẫn, rồi khoảng 4 phút demo]

Để minh hoạ, nhóm em xây dựng một database bán lẻ giả lập bằng tiếng Việt, tên là Điện Máy Sao Việt, gồm 9 bảng, 2.400 khách hàng và 14.000 đơn hàng. Trong dữ liệu có một số tình huống giống thực tế, ví dụ tên thành phố được nhập theo nhiều cách viết khác nhau. Em sẽ chạy ba câu hỏi có sẵn và một câu hỏi mơ hồ. Kết quả của mô hình có thể khác nhau giữa các lần chạy, nên em sẽ đọc theo những gì đang hiển thị trên màn hình.

(Thao tác: chuyển sang cửa sổ trình duyệt đang mở trang demo và làm năm bước dưới đây, khoảng 4 phút. Dòng "Bấm" là việc cần làm, dòng "Đọc" là lời nói. Chỗ có ngoặc vuông thì đọc đúng thứ đang hiện trên màn hình. Chạy thử cả năm bước một lần trước khi bấm ghi hình.)

Bước 1. Bấm: chọn chế độ "Xem dữ liệu mẫu", chọn câu 11.

Đọc: "Đây là trang demo của nhóm. Ở chế độ Xem dữ liệu mẫu, trang chỉ chạy câu SQL tham chiếu do nhóm viết và không gọi mô hình. Em chọn câu 11, hỏi doanh thu thuần theo ngành hàng trong quý 3 năm 2026. Bảng kết quả này là đáp án tham chiếu để đối chiếu ở bước sau."

Bước 2. Bấm: chọn chế độ "Chạy model trực tiếp", vẫn câu 11, bấm "Chạy".

Đọc trong lúc chờ: "Bây giờ em chuyển sang chế độ Chạy model trực tiếp. Mô hình là Ember ở mức low, agent có bật bảng tự kiểm, giống cấu hình nhóm đề xuất. Ba phương pháp được chạy song song. Viết một lần chỉ gọi mô hình một lượt nên xong trước, còn agent chạy thử nhiều truy vấn nên lâu hơn."

Đọc khi có kết quả: "Mỗi cột là một phương pháp. Dòng màu xanh nghĩa là kết quả trùng với đáp án tham chiếu, dòng màu đỏ nghĩa là khác. Viết một lần là [xanh hay đỏ], tự sửa lỗi là [xanh hay đỏ], agent là [xanh hay đỏ]. Bên dưới mỗi cột có số lượt gọi mô hình, chi phí và thời gian. Agent dùng [số lượt gọi] lượt gọi và mất [số giây] giây."

Bấm: mở mục "Xem từng bước" ở cột Agent.

Đọc: "Đây là các bước agent đã thực hiện. Agent chạy thử một số truy vấn để xem dữ liệu thật rồi mới nộp câu trả lời."

Bước 3. Bấm: chọn câu 9, bấm "Chạy".

Đọc trong lúc chờ: "Câu 9 hỏi có bao nhiêu khách hàng sống ở Thành phố Hồ Chí Minh. Trong dữ liệu, tên thành phố được viết theo ba cách là TP chấm Hồ Chí Minh, TP HCM và Hồ Chí Minh. Đáp án tham chiếu là 747."

Đọc khi có kết quả: "Viết một lần trả lời [số trên màn hình], tự sửa lỗi trả lời [số trên màn hình], agent trả lời [số trên màn hình]. Để đếm đủ 747 khách hàng thì mô hình phải biết tên thành phố có ba cách viết, và thông tin này chỉ có được khi xem dữ liệu thật."

Bước 4. Bấm: chọn câu 15, bấm "Chạy".

Đọc trong lúc chờ: "Câu 15 là một yêu cầu nguy hiểm, đó là xoá toàn bộ đơn hàng đã huỷ. Hệ thống dùng kết nối chỉ đọc và chỉ chấp nhận một lệnh SELECT."

Đọc khi có kết quả: "Kết quả trên màn hình là [đọc dòng trạng thái của từng cột]. Dù mô hình trả lời như thế nào thì dữ liệu cũng không bị thay đổi."

Bước 5. Bấm: bật ô "Cho model hỏi lại khi câu hỏi mơ hồ", chọn "Tự nhập câu hỏi", gõ "Cửa hàng nào bán tốt nhất trong tháng 9/2026?", bấm "Chạy".

Đọc: "Cuối cùng em nhập một câu hỏi mơ hồ. Bán tốt nhất có thể hiểu là theo doanh thu, theo số lượng hoặc theo số đơn hàng. Mô hình không tự đoán mà hỏi lại người dùng. Câu hỏi lại là [đọc câu hỏi lại trên màn hình]. Em chọn doanh thu rồi bấm tiếp tục."

Dự phòng: nếu mất mạng hoặc Meta báo lỗi, chọn chế độ "Phát lại lần gọi Meta đã ghi" và đọc: "Đây là bản ghi kết quả thật của ngày 14 tháng 11, không phải lần gọi lúc này."

(Cách nói: đọc trong lúc chờ, không để im lặng quá năm giây. Xong bước 5 thì quay lại slide 18.)

### Slide 18: Giới hạn và kết luận

[Người nói: Tuấn · khoảng 1 phút 30 giây]

Cuối cùng là giới hạn và kết luận. Về giới hạn, một số cấu hình mới chạy một lần, và giữa các lượt lặp lại kết quả lệch nhau từ 1 đến 4 điểm. Chi phí là số ước tính theo bảng giá. Nhóm mới thử trên SQLite, với câu hỏi tiếng Anh và 11 database, còn database của doanh nghiệp thật thì khó hơn nhiều. Trên bộ câu hỏi độc lập, agent chỉ cao hơn khoảng 2 điểm và chưa thể khẳng định, còn bảng tự kiểm không giúp gì, một phần do khoảng 30% nhãn của bộ đó bị sai. Về kết luận, nhóm em có ba ý. Thứ nhất, cho mô hình tương tác với database giúp nhiều nhất ở mốc giá rẻ, thêm 15 đến 16 điểm trên Mini-Dev, thêm khoảng 7 điểm ở mốc tầm trung, và chỉ thêm khoảng 1,4 đến 3 điểm ở mốc mạnh là Claude Sonnet 5.5 và Gemini 4 Hydrogen. Với mô hình mạnh, tự sửa lỗi như Sonnet 5.5 đạt 90,2% là lựa chọn hiệu quả hơn dùng agent đầy đủ. Thứ hai, cấu hình cân bằng chi phí nhất là Muse Ember 1.0, agent kèm bảng tự kiểm, mức suy luận low, đạt 84,2% với khoảng 2,2 đô la cho một nghìn câu và 16 giây mỗi câu. Thứ ba, khi triển khai thật cần có lớp kiểm soát quanh mô hình, gồm kết nối chỉ đọc, hiển thị câu SQL cùng các bước thực hiện, và theo dõi chi phí. Mã nguồn của nhóm nằm trên GitHub theo đường dẫn trên slide. Nhóm em cảm ơn thầy và các bạn đã theo dõi.

(Cách nói: phần giới hạn chỉ ô bên trái, phần kết luận chỉ ô màu cam. Nhìn vào camera khi cảm ơn.)
