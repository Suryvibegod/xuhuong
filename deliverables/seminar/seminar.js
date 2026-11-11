// Seminar deck: "LLM làm việc với dữ liệu có cấu trúc: từ Text-to-SQL đến agent phân tích dữ liệu"
const { createDeck, card, badge, bullets, source, arrow, save, THEME, W, MX, chartText } = require("./lib.js");

const OUT = process.argv[2] || "seminar.pptx";
const { pres, C } = createDeck("LLM làm việc với dữ liệu có cấu trúc", "CO5179 · Seminar · Text-to-SQL và agent dữ liệu");
const T = THEME.colors;
const add = (section, master = "CONTENT") => pres.addSlide({ masterName: master, sectionTitle: section });
const axis = { catAxisLabelColor: T.dk1, valAxisLabelColor: T.dk1, catAxisLabelFontSize: 13, valAxisLabelFontSize: 12, dataLabelFontSize: 13, dataLabelColor: T.dk1,
  valGridLine: { color: "D9E2E0", size: 0.75 }, catGridLine: { style: "none" }, ...chartText };

// ---------------------------------------------------------------- 1. Mở đầu
pres.addSection({ title: "Mở đầu" });
let s = add("Mở đầu", "TITLE_DARK");
s.addText("LLM làm việc với dữ liệu có cấu trúc: từ Text-to-SQL đến agent phân tích dữ liệu", { placeholder: "title" });
s.addText("Seminar môn Những xu hướng mới trong lĩnh vực công nghệ thông tin (CO5179)\nNhóm Tuấn và những người bạn: Thành viên 1, Thành viên 2, Thành viên 3\nHK261 · Trường Đại học Bách khoa TP.HCM", { placeholder: "body" });
s.addNotes("Chào thầy và các bạn. Nhóm em trình bày seminar về một hướng ứng dụng của mô hình ngôn ngữ lớn: cho phép người dùng hỏi cơ sở dữ liệu bằng ngôn ngữ tự nhiên. Bài nói đi từ bài toán Text-to-SQL cổ điển đến các agent tự khám phá dữ liệu, và kết thúc bằng những gì còn dang dở.");

s = add("Mở đầu");
s.addText("Dữ liệu nằm trong database, nhưng đa số người cần dữ liệu không viết được SQL", { placeholder: "title" });
card(s, C, "Problem", MX, 1.8, 3.75, 3.2, "Rào cản", "Câu hỏi nghiệp vụ phải đi qua người biết SQL. Mỗi câu hỏi mới là một lần chờ.", { headSize: 24, bodySize: 19, headH: 0.6 });
card(s, C, "Promise", MX + 4.1, 1.8, 3.75, 3.2, "Lời hứa của LLM", "Hỏi bằng tiếng người, nhận về câu SQL và kết quả. Mô hình ngôn ngữ làm lớp phiên dịch.", { headSize: 24, bodySize: 19, headH: 0.6 });
card(s, C, "Catch", MX + 8.2, 1.8, 3.75, 3.2, "Cái giá", "Một câu SQL sai vẫn chạy được và vẫn trả về con số. Sai mà trông đúng là rủi ro lớn nhất.", { headSize: 24, bodySize: 19, headH: 0.6, fill: C.accent2 });
s.addText("Đây chính là ví dụ Tool Calling trong bài giảng AI Trends: câu hỏi về doanh thu quý trước → truy vấn database → tính toán → trả lời.", { x: MX, y: 5.3, w: W - 2 * MX, h: 0.9, fontSize: 18, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Lecture link" });
source(s, C, "Nguồn: Lê Thành Sách, ghi chú bài giảng AI, Generative AI và Agentic AI, mục 5.3 (CO5179)");
s.addNotes("Động lực rất đời thường. Dữ liệu doanh nghiệp nằm trong cơ sở dữ liệu quan hệ, nhưng người cần câu trả lời thường không viết được SQL. Mô hình ngôn ngữ lớn hứa hẹn làm lớp phiên dịch. Điểm cần nhớ xuyên suốt bài: SQL sai vẫn chạy và vẫn ra số, nên lỗi rất khó thấy. Chủ đề này cũng chính là ví dụ Tool Calling mà thầy Sách nêu trong bài giảng.");

s = add("Mở đầu");
s.addText("Bài toán Text-to-SQL: từ câu hỏi và cấu trúc bảng ra câu truy vấn chạy được", { placeholder: "title" });
const flowY = 2.0;
card(s, C, "Input question", MX, flowY, 3.3, 2.5, "Câu hỏi", "“Trong các trường có tỷ lệ điểm SAT xuất sắc trên 0,3, tỷ lệ học sinh được miễn phí bữa ăn cao nhất là bao nhiêu?”", { bodySize: 14 });
card(s, C, "Input schema", MX, flowY + 2.7, 3.3, 1.55, "Cấu trúc bảng và ghi chú", "Tên bảng, cột, khoá, giá trị mẫu, định nghĩa nghiệp vụ", { bodySize: 14 });
arrow(s, C, "To model", MX + 3.45, flowY + 1.9, 0.7);
card(s, C, "Model", MX + 4.3, flowY + 0.9, 2.7, 2.6, "Mô hình", "Hiểu câu hỏi, chọn bảng và cột, viết SQL", { fill: C.text2, headColor: C.background1, bodyColor: C.background2 });
arrow(s, C, "To SQL", MX + 7.15, flowY + 1.9, 0.7);
card(s, C, "SQL", MX + 8.0, flowY, 3.95, 2.5, "Câu SQL", "SELECT MAX(1.0 * f.`Free Meal Count (Ages 5-17)` / f.`Enrollment (Ages 5-17)`) FROM frpm f JOIN satscores s ON …", { bodySize: 13 });
card(s, C, "Result", MX + 8.0, flowY + 2.7, 3.95, 1.55, "Kết quả", "Chạy trên database, so với kết quả của đáp án chuẩn", { bodySize: 14, fill: C.accent2 });
source(s, C, "Ví dụ: câu số 0 của BIRD Mini-Dev, database california_schools");
s.addNotes("Đầu vào gồm câu hỏi, cấu trúc cơ sở dữ liệu và đôi khi một ghi chú nghiệp vụ. Đầu ra là một câu SQL chạy được. Ví dụ trên slide là câu đầu tiên trong bộ BIRD Mini-Dev: để trả lời đúng, mô hình phải hiểu tỷ lệ xuất sắc tính thế nào, phải nối hai bảng, và phải chọn đúng cột có tên rất dài.");

// ---------------------------------------------------------------- 2. Bối cảnh
pres.addSection({ title: "Tiến hoá và thước đo" });
s = add("Tiến hoá và thước đo");
s.addText("Bốn chặng tiến hoá: từ luật viết tay đến mô hình ngôn ngữ lớn", { placeholder: "title" });
const eras = [
  ["Luật và mẫu câu", "Quy tắc viết tay cho từng database. Chính xác trong phạm vi hẹp, không mở rộng được."],
  ["Học sâu", "Mạng seq2seq học ánh xạ từ câu hỏi sang SQL. Linh hoạt hơn nhưng hay sinh SQL sai cú pháp."],
  ["Mô hình tiền huấn luyện", "BERT, T5 và các mô hình tương tự. Hiểu ngữ nghĩa tốt hơn, vẫn yếu với SQL phức tạp và miền mới."],
  ["LLM", "Từ 2023: không cần huấn luyện lại, điều khiển bằng prompt. Trở thành hướng chủ đạo."],
];
eras.forEach(([h, b], i) => {
  const x = MX + i * 3.02;
  badge(s, C, `Era ${i + 1}`, x, 1.85, i + 1);
  card(s, C, `Era ${i + 1}`, x, 2.6, 2.82, 3.6, h, b, { headH: 0.85, bodySize: 17, fill: i === 3 ? C.accent2 : undefined });
});
source(s, C, "Nguồn: Hong và cộng sự, Next-Generation Database Interfaces: A Survey of LLM-based Text-to-SQL, arXiv:2406.08426");
s.addNotes("Lĩnh vực này đi qua bốn chặng. Đầu tiên là hệ luật viết tay. Sau đó là mạng học sâu dịch câu hỏi sang SQL. Tiếp theo là các mô hình tiền huấn luyện như BERT và T5. Từ năm 2023, mô hình ngôn ngữ lớn trở thành hướng chủ đạo vì không cần huấn luyện lại cho từng cơ sở dữ liệu. Chuỗi này khớp với trục Rules, Learn, Generate trong bài giảng.");

s = add("Tiến hoá và thước đo");
s.addText("Bốn điều làm bài toán khó", { placeholder: "title" });
const hard = [
  ["Ngôn ngữ mơ hồ", "“Khách hàng lớn” là theo doanh thu hay số đơn? Câu hỏi thật hiếm khi đủ ý."],
  ["Hiểu cấu trúc bảng", "Phải chọn đúng bảng, đúng cột, đúng khoá nối giữa hàng trăm lựa chọn."],
  ["SQL hiếm và phức tạp", "Truy vấn lồng, hàm cửa sổ, nhiều bước trung gian."],
  ["Miền dữ liệu mới", "Mỗi database có quy ước riêng về tên gọi, định dạng ngày, cách viết giá trị."],
];
hard.forEach(([h, b], i) => {
  const x = MX + (i % 2) * 6.07, y = 1.8 + Math.floor(i / 2) * 2.3;
  card(s, C, `Challenge ${i + 1}`, x, y, 5.85, 2.05, h, b, { headSize: 24, bodySize: 18, headH: 0.6 });
});
source(s, C, "Nguồn: Hong và cộng sự (arXiv:2406.08426), phần thách thức kỹ thuật");
s.addNotes("Bài khảo sát của Hong và cộng sự gom khó khăn thành bốn nhóm: ngôn ngữ tự nhiên vốn mơ hồ, mô hình phải hiểu cấu trúc bảng, một số câu SQL hiếm gặp và phức tạp, và mỗi cơ sở dữ liệu là một miền mới với quy ước riêng. Hai nhóm giữa và cuối là chỗ mà việc được chạy thử trên dữ liệu thật giúp nhiều nhất.");

s = add("Tiến hoá và thước đo");
s.addText("Benchmark ngày càng giống database thật", { placeholder: "title" });
const head = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: "center", valign: "middle" } });
const cell = (t, o = {}) => ({ text: t, options: { color: C.text1, align: "center", valign: "middle", ...o } });
s.addTable([
  [head("Bộ dữ liệu"), head("Năm"), head("Số cột mỗi database"), head("Độ dài SQL (token)"), head("Điểm mới")],
  [cell("WikiSQL", { bold: true, align: "left" }), cell("2017"), cell("6,3"), cell("12,2"), cell("Một bảng, câu hỏi đơn giản", { align: "left" })],
  [cell("Spider 1.0", { bold: true, align: "left" }), cell("2018"), cell("27,1"), cell("18,5"), cell("Nhiều bảng, nhiều miền", { align: "left" })],
  [cell("BIRD", { bold: true, align: "left" }), cell("2023"), cell("54,2"), cell("30,9"), cell("Dữ liệu bẩn, cần kiến thức ngoài", { align: "left" })],
  [cell("Spider 2.0", { bold: true, align: "left", fill: { color: C.accent2 } }), cell("2024", { fill: { color: C.accent2 } }), cell("743,5", { fill: { color: C.accent2 }, bold: true }), cell("148,3", { fill: { color: C.accent2 }, bold: true }), cell("Quy trình doanh nghiệp, nhiều phương ngữ SQL", { align: "left", fill: { color: C.accent2 } })],
], { x: MX, y: 1.8, w: W - 2 * MX, colW: [2.2, 1.0, 2.5, 2.4, 3.83], rowH: 0.62, fontSize: 15, border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Benchmark table" });
s.addText("Thước đo chính là độ chính xác thực thi (EX): chạy câu SQL dự đoán và câu chuẩn, đúng khi hai tập kết quả trùng nhau.", { x: MX, y: 5.3, w: W - 2 * MX, h: 0.9, fontSize: 17, color: C.text2, bold: true, margin: 0, isTextBox: true, objectName: "Metric note" });
source(s, C, "Nguồn: Lei và cộng sự, Spider 2.0, ICLR 2025 (arXiv:2411.07763), bảng 2");
s.addNotes("Các bộ dữ liệu đánh giá ngày càng gần thực tế. WikiSQL chỉ có một bảng. Spider 1.0 có nhiều bảng và nhiều miền. BIRD thêm dữ liệu bẩn và kiến thức ngoài. Spider 2.0 lấy từ quy trình doanh nghiệp, trung bình hơn bảy trăm cột mỗi cơ sở dữ liệu. Thước đo phổ biến là độ chính xác thực thi: so kết quả chạy, không so chữ.");

s = add("Tiến hoá và thước đo");
s.addText("Cùng thế hệ mô hình, điểm rơi từ 91% xuống 21% khi database giống thật", { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "Độ chính xác (%)", labels: ["Spider 1.0", "BIRD", "Spider 2.0"], values: [91.2, 73.0, 21.3] }], {
  x: MX, y: 1.7, w: 7.4, h: 4.6, barDir: "col", chartColors: [T.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: false, showTitle: true, title: "Độ chính xác cao nhất được báo cáo (%)", titleFontSize: 14, titleColor: T.dk1, barGapWidthPct: 70, ...axis, objectName: "Benchmark accuracy chart" });
card(s, C, "Reading", MX + 7.8, 1.9, 4.13, 4.2, "Cách đọc", [
  ...bullets(["Phương pháp dựa trên GPT-4 gần chạm trần ở Spider 1.0.", "Trên BIRD còn cách người (92,96%) khá xa.", "Trên Spider 2.0, agent tốt nhất chỉ giải được khoảng một phần năm."], { fontSize: 17 }),
], { headSize: 22 });
source(s, C, "Nguồn: Lei và cộng sự, Spider 2.0 (arXiv:2411.07763), phần tóm tắt; Li và cộng sự, BIRD (arXiv:2305.03111)");
s.addNotes("Đây là con số đáng nhớ nhất. Cùng một thế hệ mô hình, các phương pháp tốt nhất đạt chín mươi mốt phần trăm trên Spider 1.0, bảy mươi ba phần trăm trên BIRD, nhưng agent tốt nhất chỉ giải được hai mươi mốt phần trăm bài của Spider 2.0. Độ khó nằm ở cơ sở dữ liệu, không nằm ở việc viết SQL.");

// ---------------------------------------------------------------- 3. Phương pháp
pres.addSection({ title: "Phương pháp" });
s = add("Phương pháp", "SECTION_DARK");
s.addText("Các hướng tiếp cận với LLM", { placeholder: "title" });
s.addText("Từ viết một lần đến agent tự khám phá dữ liệu", { placeholder: "body" });
s.addNotes("Phần tiếp theo điểm qua các nhóm phương pháp dùng mô hình ngôn ngữ lớn.");

s = add("Phương pháp");
s.addText("Bản đồ phương pháp: phần lớn nằm ở cách dùng prompt, không ở huấn luyện lại", { placeholder: "title" });
const icl = [
  ["Prompt cơ bản", "Đưa cấu trúc bảng và câu hỏi, có hoặc không có ví dụ mẫu."],
  ["Chia nhỏ bài toán", "Tách thành chọn bảng, viết SQL, sửa lỗi; mỗi bước một vai."],
  ["Tối ưu prompt", "Chọn ví dụ mẫu giống câu hỏi, rút gọn cấu trúc bảng, thêm kiến thức."],
  ["Tăng cường suy luận", "Suy nghĩ từng bước, bỏ phiếu nhiều lần, dùng công cụ."],
  ["Sửa theo kết quả chạy", "Chạy thử câu SQL, đưa lỗi hoặc kết quả lại cho mô hình."],
];
icl.forEach(([h, b], i) => {
  const y = 1.75 + i * 0.93;
  badge(s, C, `ICL ${i}`, MX, y + 0.12, i, { d: 0.5, size: 16 });
  s.addText([{ text: h, options: { bold: true, color: C.text2, breakLine: true } }, { text: b, options: { color: C.text1, fontSize: 15 } }],
    { x: MX + 0.7, y, w: 6.9, h: 0.82, fontSize: 18, valign: "middle", margin: 0, isTextBox: true, objectName: `ICL ${i} text` });
});
card(s, C, "FT", MX + 8.0, 1.75, 3.93, 2.1, "Tinh chỉnh mô hình mở", "Thay kiến trúc, huấn luyện trước, tăng cường dữ liệu, học đa nhiệm.", { fill: C.text2, headColor: C.background1, bodyColor: C.background2 });
card(s, C, "Trend", MX + 8.0, 4.1, 3.93, 2.2, "Xu hướng", "Hai nhóm cuối cho mô hình tương tác với database. Đây là cầu nối sang agent.", { fill: C.accent2 });
source(s, C, "Nguồn: phân loại theo Hong và cộng sự (arXiv:2406.08426), hình 3");
s.addNotes("Bài khảo sát chia phương pháp thành hai họ. Họ lớn hơn là học trong ngữ cảnh, tức chỉ thay đổi prompt, gồm năm nhóm từ prompt cơ bản đến sửa theo kết quả chạy. Họ thứ hai là tinh chỉnh mô hình mã nguồn mở. Hai nhóm cuối của họ thứ nhất cho mô hình chạm vào cơ sở dữ liệu, và đó là chỗ dẫn sang agent.");

s = add("Phương pháp");
s.addText("Ba mức tương tác với database", { placeholder: "title" });
const levels = [
  ["Viết một lần", "Mô hình chỉ đọc mô tả bảng rồi trả lời. Không biết dữ liệu thật trông thế nào.", "1 lượt gọi"],
  ["Chạy thử rồi sửa", "Câu SQL được chạy. Nếu lỗi hoặc rỗng, mô hình xem thông báo và sửa. Ví dụ: vai Refiner của MAC-SQL.", "1 đến 4 lượt gọi"],
  ["Agent khám phá", "Mô hình tự chạy truy vấn để xem giá trị, thử khoá nối, kiểm tra bản nháp rồi mới chốt. Ví dụ: Spider-Agent, ReAct-SQL.", "Nhiều lượt gọi"],
];
levels.forEach(([h, b, cost], i) => {
  const x = MX + i * 4.07;
  card(s, C, `Level ${i + 1}`, x, 1.85, 3.8, 3.75, h, b, { headSize: 24, bodySize: 17, headH: 0.6, fill: i === 2 ? C.accent2 : undefined });
  s.addText(cost, { x: x + 0.22, y: 4.95, w: 3.36, h: 0.4, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: `Level ${i + 1} cost` });
  if (i < 2) arrow(s, C, `Level ${i + 1}`, x + 3.82, 3.5, 0.23);
});
s.addText("Càng sang phải, mô hình càng biết nhiều về dữ liệu thật, và càng tốn lượt gọi, tiền và thời gian.", { x: MX, y: 5.8, w: W - 2 * MX, h: 0.5, fontSize: 17, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Trade-off note" });
source(s, C, "Nguồn: Wang và cộng sự, MAC-SQL, COLING 2025; Lei và cộng sự, Spider 2.0; Lu và cộng sự, ReAct-SQL (arXiv:2608.22651)");
s.addNotes("Có thể xếp các phương pháp theo mức độ mô hình được chạm vào cơ sở dữ liệu. Mức một là viết một lần. Mức hai là chạy thử, nếu lỗi hoặc không ra dòng nào thì cho mô hình sửa, như vai Refiner trong MAC-SQL. Mức ba là agent tự chạy truy vấn để xem dữ liệu trước khi trả lời. Đánh đổi là chi phí và thời gian. Mini-project của nhóm đo đúng ba mức này.");

s = add("Phương pháp");
s.addText("Vì sao tương tác giúp: hai loại lỗi cần hai cách chữa", { placeholder: "title" });
card(s, C, "Composition", MX, 1.85, 5.85, 2.9, "Lỗi lắp ghép", "Câu truy vấn dài hoặc lồng nhiều tầng: mô hình bịa ra bảng, cột, hoặc viết sai cú pháp. Chữa bằng cách ràng buộc khuôn dạng đầu ra.", { headSize: 24, bodySize: 18, headH: 0.6 });
card(s, C, "Grounding", MX + 6.07, 1.85, 5.86, 2.9, "Lỗi neo vào dữ liệu", "Tên bảng và cột khó hiểu: mô hình không biết câu hỏi nói về cột nào, giá trị viết ra sao. Chữa bằng cách lặp: dò giá trị, thử khoá nối, xem vài dòng.", { headSize: 24, bodySize: 18, headH: 0.6, fill: C.accent2 });
s.addText([{ text: "“Iteration primarily improves grounding, while the DSL improves compositional reliability.”", options: { italic: true, color: C.text2, breakLine: true } },
  { text: "ReAct-SQL báo cáo 84,5% trên BIRD Mini-Dev đã sửa nhãn và nhanh hơn tới 8 lần so với các hệ nhiều tầng.", options: { color: C.text1, fontSize: 15 } }],
  { x: MX, y: 5.0, w: W - 2 * MX, h: 1.3, fontSize: 18, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 8, objectName: "ReAct-SQL quote" });
source(s, C, "Nguồn: Lu và cộng sự, Iteration Without Elaboration, Đại học Duke, 8/2026 (arXiv:2608.22651), phần tóm tắt và mở đầu");
s.addNotes("Một bài báo của Đại học Duke năm 2026 tách lỗi thành hai loại. Lỗi lắp ghép là viết sai cú pháp hoặc bịa tên bảng khi câu truy vấn dài. Lỗi neo vào dữ liệu là không biết câu hỏi ứng với cột nào, giá trị viết thế nào. Tác giả kết luận việc lặp chủ yếu chữa loại thứ hai. Họ cũng cho thấy một vòng lặp ReAct đơn giản đã đủ cạnh tranh với các hệ thống nhiều tầng.");

// ---------------------------------------------------------------- 4. Hiện trạng
pres.addSection({ title: "Hiện trạng và xu hướng" });
s = add("Hiện trạng và xu hướng");
s.addText("Năm 2026: mô hình mạnh nhất đạt 90%, mô hình cỡ vừa quanh 50 đến 70%", { placeholder: "title" });
const models = ["Claude Opus 5.5", "GPT-6.1 Sol", "Claude Sonnet 5.5", "Qwen3.8-Flash-Next", "DeepSeek-V4.1-Flash", "Claude Haiku 5.5", "GPT-6 Luna", "GLM-5.3"];
const scores = [90.0, 88.0, 86.6, 70.2, 61.0, 59.6, 54.0, 51.4];
s.addChart(pres.charts.BAR, [{ name: "EX (%)", labels: models.slice().reverse(), values: scores.slice().reverse() }], {
  x: MX, y: 1.6, w: 7.9, h: 4.8, barDir: "bar", chartColors: [T.accent1], showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: false, showTitle: true, title: "BIRD Mini-Dev (SQLite), prompt cố định, viết một lần: EX (%)", titleFontSize: 14, titleColor: T.dk1, barGapWidthPct: 45, ...axis, objectName: "Mini-Dev 2026 baseline chart" });
card(s, C, "Mini-Dev notes", MX + 8.25, 1.8, 3.68, 4.4, "Bản cập nhật 10/2026", [
  ...bullets(["500 câu, đã rà soát lại câu hỏi, ghi chú và SQL chuẩn.", "Trần thực nghiệm 99,6%: gần như câu nào cũng có ít nhất một mô hình làm đúng.", "Nhóm tác giả hướng bộ này tới agent tự khám phá database."], { fontSize: 15 }),
], { headSize: 20 });
source(s, C, "Nguồn: thẻ dữ liệu birdsql/bird_mini_dev trên Hugging Face, bản cập nhật tháng 10/2026");
s.addNotes("Đây là bức tranh mới nhất. Bộ BIRD Mini-Dev vừa được rà soát lại tháng mười năm 2026. Với cùng một prompt cố định và chỉ viết một lần, mô hình mạnh nhất đạt chín mươi phần trăm, nhưng các mô hình cỡ vừa và rẻ chỉ quanh năm mươi đến bảy mươi phần trăm. Khoảng cách giữa mô hình đắt và rẻ là chỗ mà tương tác với cơ sở dữ liệu có thể bù lại, và đó là câu hỏi của mini-project.");

s = add("Hiện trạng và xu hướng");
s.addText("Khoảng cách với thực tế doanh nghiệp vẫn còn lớn", { placeholder: "title" });
[["743,5", "cột trung bình mỗi database trong Spider 2.0"], ["27,6%", "lỗi của mô hình là chọn sai bảng hoặc cột"], ["9", "bước trung bình để agent giải xong một bài"]].forEach(([n, l], i) => {
  const x = MX + i * 4.07;
  card(s, C, `Stat ${i + 1}`, x, 1.85, 3.8, 2.3, null, null);
  s.addText(n, { x: x + 0.22, y: 2.0, w: 3.36, h: 1.1, fontSize: 54, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: `Stat ${i + 1} number` });
  s.addText(l, { x: x + 0.22, y: 3.1, w: 3.36, h: 0.9, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: `Stat ${i + 1} label` });
});
s.addText(bullets(["Nhiều phương ngữ SQL: BigQuery, Snowflake, PostgreSQL, mỗi nơi một bộ hàm.", "Câu truy vấn chuẩn thường dài hơn 100 dòng, phải lập kế hoạch nhiều bước trung gian.", "Database thật thường thiếu khoá ngoại khai báo, mô hình phải tự đoán cách nối bảng."], { fontSize: 18 }),
  { x: MX, y: 4.45, w: W - 2 * MX, h: 1.9, color: C.text1, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 6, objectName: "Enterprise gap list" });
source(s, C, "Nguồn: Lei và cộng sự, Spider 2.0 (arXiv:2411.07763), bảng 2, phần phân tích lỗi và phụ lục C");
s.addNotes("Điểm cao trên benchmark chưa nói lên khả năng dùng thật. Cơ sở dữ liệu doanh nghiệp trong Spider 2.0 trung bình hơn bảy trăm cột. Hơn một phần tư lỗi của mô hình là chọn sai bảng hoặc cột. Agent cần trung bình chín bước cho mỗi bài giải được. Ngoài ra còn nhiều phương ngữ SQL và việc thiếu khoá ngoại.");

s = add("Hiện trạng và xu hướng");
s.addText("Rủi ro khi đưa vào dùng thật, và lớp kiểm soát tương ứng", { placeholder: "title" });
const risks = [
  ["Sai mà trông đúng", "Hiển thị câu SQL và các bước, cho người kiểm tra với câu hỏi quan trọng."],
  ["Câu hỏi mơ hồ hoặc không trả lời được", "Cho hệ thống hỏi lại hoặc từ chối, thay vì đoán."],
  ["Thay đổi hoặc lộ dữ liệu", "Kết nối chỉ đọc, chỉ cho phép SELECT, phân quyền theo vai trò."],
  ["Chi phí và độ trễ", "Chọn mức tương tác theo độ khó; đo chi phí cho mỗi câu hỏi."],
];
s.addText("Rủi ro", { x: MX, y: 1.7, w: 5.3, h: 0.4, fontSize: 14, bold: true, color: C.accent4, margin: 0, isTextBox: true, objectName: "Risk column label" });
s.addText("Kiểm soát", { x: MX + 6.05, y: 1.7, w: 5.3, h: 0.4, fontSize: 14, bold: true, color: C.accent4, margin: 0, isTextBox: true, objectName: "Control column label" });
risks.forEach(([r, c], i) => {
  const y = 2.15 + i * 1.07;
  card(s, C, `Risk ${i + 1}`, MX, y, 5.3, 0.92, null, null, { fill: C.accent2 });
  s.addText(r, { x: MX + 0.22, y, w: 4.86, h: 0.92, fontSize: 17, bold: true, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: `Risk ${i + 1} text` });
  arrow(s, C, `Risk ${i + 1}`, MX + 5.4, y + 0.26, 0.55);
  card(s, C, `Control ${i + 1}`, MX + 6.05, y, 5.88, 0.92, null, null);
  s.addText(c, { x: MX + 6.27, y, w: 5.44, h: 0.92, fontSize: 15, color: C.text1, valign: "middle", margin: 0, isTextBox: true, objectName: `Control ${i + 1} text` });
});
source(s, C, "Liên hệ bài giảng: Guardrails (mục 5.4) và xu hướng Capability → Reliability / Governance (mục 8.1)");
s.addNotes("Bốn rủi ro chính khi triển khai. Thứ nhất, câu trả lời sai mà trông đúng. Thứ hai, câu hỏi mơ hồ. Thứ ba, hệ thống có thể bị yêu cầu sửa hoặc xoá dữ liệu. Thứ tư là chi phí và độ trễ. Mỗi rủi ro có một lớp kiểm soát tương ứng. Đây là nội dung guardrails và xu hướng từ năng lực sang độ tin cậy trong bài giảng của thầy Sách.");

s = add("Hiện trạng và xu hướng");
s.addText("Xu hướng: từ dịch một câu hỏi sang agent làm việc với dữ liệu", { placeholder: "title" });
const trends = [
  ["Benchmark chuyển sang agent", "Spider 2.0 đã có bài biến đổi dữ liệu nhiều bước; BIRD 2.0 đang hướng tới cả phát triển, kiểm thử và bảo trì quy trình dữ liệu."],
  ["Đánh giá có tương tác", "Hệ thống được phép hỏi lại người dùng khi câu hỏi mơ hồ, như định hướng BIRD-Interact."],
  ["Đơn giản mà hiệu quả", "Một vòng lặp suy nghĩ, hành động, quan sát có thể thay các hệ nhiều tầng, với chi phí và độ trễ thấp hơn."],
  ["Lớp ngữ cảnh cho AI", "Gartner xếp nền tảng ngữ cảnh cho AI vào 10 xu hướng chiến lược 2027: dữ liệu phải sẵn sàng cho agent."],
];
trends.forEach(([h, b], i) => {
  const x = MX + (i % 2) * 6.07, y = 1.8 + Math.floor(i / 2) * 2.3;
  card(s, C, `Trend ${i + 1}`, x, y, 5.85, 2.05, null, null);
  badge(s, C, `Trend ${i + 1}`, x + 0.2, y + 0.22, i + 1, { d: 0.5, size: 16 });
  s.addText([{ text: h, options: { bold: true, color: C.text2, fontSize: 20, breakLine: true } }, { text: b, options: { color: C.text1, fontSize: 16 } }],
    { x: x + 0.9, y: y + 0.18, w: 4.75, h: 1.7, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 4, objectName: `Trend ${i + 1} text` });
});
source(s, C, "Nguồn: thẻ dữ liệu BIRD Mini-Dev (10/2026); Lu và cộng sự (arXiv:2608.22651); Gartner, Top Strategic Technology Trends for 2027 (qua báo đưa lại)");
s.addNotes("Bốn xu hướng. Một, các benchmark mới đánh giá agent làm cả quy trình dữ liệu chứ không chỉ một câu truy vấn. Hai, hệ thống được phép hỏi lại khi câu hỏi mơ hồ. Ba, thiết kế đơn giản dần thắng thiết kế cồng kềnh. Bốn, Gartner đưa nền tảng ngữ cảnh cho AI vào danh sách xu hướng chiến lược năm 2027, tức là dữ liệu cần được chuẩn bị để agent dùng được.");

// ---------------------------------------------------------------- 5. Kết
pres.addSection({ title: "Kết luận" });
s = add("Kết luận");
s.addText("Liên hệ với mini-project của nhóm", { placeholder: "title" });
card(s, C, "Question", MX, 1.85, 5.85, 2.1, "Câu hỏi nhóm tự đo", "Cho mô hình tương tác với database thì độ chính xác tăng bao nhiêu, và tốn thêm bao nhiêu?", { headSize: 20, bodySize: 17, fill: C.accent2 });
card(s, C, "Setup", MX, 4.15, 5.85, 2.15, "Cách đo", "500 câu BIRD Mini-Dev, hai mô hình Muse Spark 1.3 và Muse Ember 1.0, ba mức tương tác, chấm bằng EX.", { headSize: 20, bodySize: 16 });
card(s, C, "Why", MX + 6.07, 1.85, 5.86, 4.45, "Vì sao chọn cách này", [
  ...bullets(["Dùng nguyên prompt chính thức, nên so được với bảng điểm của nhóm tác giả BIRD.", "Ba mức tương tác nhận cùng thông tin đầu vào, chỉ khác quyền chạm vào database.", "Thêm một mô hình rẻ để hỏi: tương tác có bù được khoảng cách về mô hình không.", "Kết quả và demo được trình bày trong phần mini-project."], { fontSize: 17 }),
], { headSize: 22 });
s.addNotes("Seminar này là phần nền cho mini-project của nhóm. Nhóm tự đo ba mức tương tác trên năm trăm câu của BIRD Mini-Dev với hai mô hình của Meta, một mạnh và một rẻ. Kết quả và phần demo được trình bày trong video mini-project.");

s = add("Kết luận");
s.addText("Ba điều mang về", { placeholder: "title" });
[["Độ khó nằm ở database", "Mô hình viết SQL tốt. Thứ làm chúng sai là cấu trúc lớn, dữ liệu bẩn và quy ước riêng của từng nơi."],
 ["Tương tác chữa lỗi neo dữ liệu", "Được chạy thử và xem giá trị thật giúp mô hình chọn đúng bảng, cột và cách viết giá trị."],
 ["Dùng thật cần lớp kiểm soát", "Chỉ đọc, hiển thị các bước, đo chi phí: hệ thống hữu dụng không chỉ là mô hình."]].forEach(([h, b], i) => {
  const y = 1.8 + i * 1.55;
  badge(s, C, `Takeaway ${i + 1}`, MX, y + 0.2, i + 1, { d: 0.9, size: 30 });
  s.addText([{ text: h, options: { bold: true, color: C.text2, fontSize: 24, breakLine: true } }, { text: b, options: { color: C.text1, fontSize: 16 } }],
    { x: MX + 1.25, y, w: W - 2 * MX - 1.25, h: 1.35, valign: "middle", margin: 0, isTextBox: true, paraSpaceAfter: 4, objectName: `Takeaway ${i + 1} text` });
});
s.addNotes("Ba điều nhóm muốn người nghe nhớ. Một, mô hình đã viết SQL tốt, thứ làm chúng sai là cơ sở dữ liệu. Hai, cho mô hình tương tác với dữ liệu chữa được đúng loại lỗi đó. Ba, khi dùng thật thì cần lớp kiểm soát quanh mô hình. Em cảm ơn thầy và các bạn đã lắng nghe.");

s = add("Kết luận");
s.addText("Tài liệu tham khảo", { placeholder: "title" });
s.addText([
  "Hong, Z. và cộng sự. Next-Generation Database Interfaces: A Survey of LLM-based Text-to-SQL. arXiv:2406.08426, 2024.",
  "Li, J. và cộng sự. Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs (BIRD). NeurIPS 2023. arXiv:2305.03111.",
  "Lei, F. và cộng sự. Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows. ICLR 2025. arXiv:2411.07763.",
  "Wang, B. và cộng sự. MAC-SQL: A Multi-Agent Collaborative Framework for Text-to-SQL. COLING 2025. arXiv:2312.11242.",
  "Lu, J. và cộng sự. Iteration Without Elaboration: A Simple ReAct Architecture Suffices for Text-to-SQL Generation. arXiv:2608.22651, 2026.",
  "BIRD team. BIRD SQL Mini-Dev, bản cập nhật 10/2026. huggingface.co/datasets/birdsql/bird_mini_dev.",
  "Lê Thành Sách. Lecture Notes: AI, Generative AI, and Agentic AI. CO5179, HCMUT, 2026.",
  "Gartner. Top Strategic Technology Trends for 2027. Thông cáo ngày 20/10/2026.",
].map((t, i, a) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < a.length - 1 } })),
  { x: MX, y: 1.7, w: W - 2 * MX, h: 5.0, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 7, objectName: "References" });
s.addNotes("Danh sách tài liệu nhóm đã dùng.");

save(pres, OUT);
