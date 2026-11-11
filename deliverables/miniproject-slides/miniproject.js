// Mini-project deck generator: "Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?"
// Đánh đổi giữa độ chính xác, chi phí và thời gian
const fs = require("fs");
const path = require("path");

if (!process.env.PPTX_SKILL_DIR) {
  process.env.PPTX_SKILL_DIR = "C:/Users/Admin/.local/share/openresearch/agents/claude/skills/synced/a08b81f6-5fb4-4860-938c-b5e1b750364c_b4cc4c2f-92ee-424e-86fb-b1d8d3bc0271/pptx";
}

const LIB_PATH = "C:/Users/Admin/AppData/Local/Temp/claude/de167878cc72941c/6bc4c5d8-2964-4c5c-b408-ab68ebe8bf01/scratchpad/deck/lib.js";
const { createDeck, card, badge, bullets, source, arrow, save, THEME, W, MX, chartText } = require(LIB_PATH);

const CSV_PATH = process.env.RESULTS_CSV || "C:/Users/Admin/.local/share/openresearch/files/xuhuong/text2sql/results/results_table.csv";
const OUT = process.argv[2] || "C:/Users/Admin/.local/share/openresearch/files/xuhuong/co5179-deliverables/miniproject-slides/CO5179-miniproject-slides.pptx";

// ---------------------------------------------------------------- CSV Loader & Helpers
function parseCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  if (lines.length < 2) return [];
  const header = parseCSVLine(lines[0]);
  const rows = [];
  for (let i = 1; i < lines.length; i++) {
    const line = lines[i].trim();
    if (!line) continue;
    const parts = parseCSVLine(line);
    const row = {};
    header.forEach((h, idx) => {
      let val = parts[idx] !== undefined ? parts[idx] : "";
      const num = parseFloat(val);
      row[h] = !isNaN(num) && /^-?\d+(\.\d+)?$/.test(val.trim()) ? num : val.trim();
    });
    rows.push(row);
  }
  return rows;
}

function parseCSVLine(line) {
  const res = [];
  let cur = "";
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (c === '"') {
      if (inQuotes && line[i + 1] === '"') {
        cur += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (c === ',' && !inQuotes) {
      res.push(cur.trim());
      cur = "";
    } else {
      cur += c;
    }
  }
  res.push(cur.trim());
  return res;
}

const csvRaw = fs.readFileSync(CSV_PATH, "utf8");
const rows = parseCSV(csvRaw);

function getRow(model, variant, effort) {
  return rows.find(r =>
    r.model.toLowerCase() === model.toLowerCase() &&
    r.variant.toLowerCase() === variant.toLowerCase() &&
    (!effort || (r.effort && r.effort.toLowerCase() === effort.toLowerCase()))
  );
}

// Formatting helpers (Vietnamese locale decimal comma)
const fmtPct = (n) => typeof n === "number" ? n.toFixed(1).replace(".", ",") + "%" : "[đang chạy, sẽ bổ sung]";
const fmtUsd = (n) => typeof n === "number" ? n.toFixed(4).replace(".", ",") + " USD" : "[đang chạy, sẽ bổ sung]";
const fmtSec = (n) => typeof n === "number" ? (n >= 10 ? Math.round(n) : n.toFixed(1).replace(".", ",")) + " s" : "[đang chạy, sẽ bổ sung]";
const fmtNum = (n, d = 1) => typeof n === "number" ? n.toFixed(d).replace(".", ",") : "[đang chạy, sẽ bổ sung]";
const fmtRuns = (n) => n === 1 ? "1 lần chạy" : `${n} lần chạy`;

// Lookup key rows from CSV
const spark_oneshot_low = getRow("Muse Spark 1.3", "One shot", "low");
const spark_oneshot_med = getRow("Muse Spark 1.3", "One shot", "medium");
const spark_oneshot_high = getRow("Muse Spark 1.3", "One shot", "high");
const spark_refine_med = getRow("Muse Spark 1.3", "Self-repair", "medium");
const spark_agent_med = getRow("Muse Spark 1.3", "Agent", "medium");
const spark_chk_low = getRow("Muse Spark 1.3", "Agent + checklist", "low");

const ember_oneshot_low = getRow("Muse Ember 1.0", "One shot", "low");
const ember_oneshot_med = getRow("Muse Ember 1.0", "One shot", "medium");
const ember_oneshot_high = getRow("Muse Ember 1.0", "One shot", "high");
const ember_refine_med = getRow("Muse Ember 1.0", "Self-repair", "medium");
const ember_agent_med = getRow("Muse Ember 1.0", "Agent", "medium");
const ember_agent_high = getRow("Muse Ember 1.0", "Agent", "high");
const ember_agent_max = getRow("Muse Ember 1.0", "Agent", "max");
const ember_chk_min = getRow("Muse Ember 1.0", "Agent + checklist", "minimal");
const ember_chk_low = getRow("Muse Ember 1.0", "Agent + checklist", "low");
const ember_chk_med = getRow("Muse Ember 1.0", "Agent + checklist", "medium");
const ember_vote_med = getRow("Muse Ember 1.0", "Agent + checklist, vote of 3", "medium");

const gemini_oneshot = getRow("Gemini 3.8 Flash (high)", "One shot");
const gemini_chk = getRow("Gemini 3.8 Flash (high)", "Agent + checklist");

// ---------------------------------------------------------------- Deck Setup
const { pres, C } = createDeck(
  "Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?",
  "CO5179 · Mini-project · Text-to-SQL với LLM · Nhóm Tuấn và những người bạn"
);
const T = THEME.colors;
const add = (section, master = "CONTENT") => pres.addSlide({ masterName: master, sectionTitle: section });
const axis = {
  catAxisLabelColor: T.dk1, valAxisLabelColor: T.dk1,
  catAxisLabelFontSize: 13, valAxisLabelFontSize: 12,
  dataLabelFontSize: 13, dataLabelColor: T.dk1,
  valGridLine: { color: "D9E2E0", size: 0.75 }, catGridLine: { style: "none" },
  ...chartText
};

const headCell = (t) => ({ text: t, options: { bold: true, color: C.background1, fill: { color: C.text2 }, align: "center", valign: "middle" } });
const bodyCell = (t, o = {}) => ({ text: t, options: { color: C.text1, align: "center", valign: "middle", ...o } });

// ================================================================ Slide 1: Title (TITLE_DARK)
pres.addSection({ title: "Mở đầu" });
let s = add("Mở đầu", "TITLE_DARK");
s.addText("Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?", { placeholder: "title" });
s.addText(
  "Đánh đổi giữa độ chính xác, chi phí và thời gian\n" +
  "Báo cáo mini-project môn Những xu hướng mới trong lĩnh vực công nghệ thông tin (CO5179)\n" +
  "Nhóm Tuấn và những người bạn: Thành viên 1, Thành viên 2, Thành viên 3\n" +
  "HK261 · Trường Đại học Bách khoa TP.HCM (HCMUT)",
  { placeholder: "body" }
);
s.addNotes("Kính chào thầy và các bạn. Hôm nay nhóm Tuấn và những người bạn xin trình bày báo cáo mini-project môn Những xu hướng mới trong CNTT với đề tài: Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database? Đánh đổi giữa độ chính xác, chi phí và thời gian. Nghiên cứu thực nghiệm trên 500 câu hỏi chuẩn của benchmark BIRD Mini-Dev nhằm tìm ra phương án cân bằng tối ưu cho ứng dụng thực tế.");

// ================================================================ Slide 2: The question and why it matters
s = add("Mở đầu");
s.addText("Câu hỏi nghiên cứu: Đánh đổi thực tế giữa độ chính xác, chi phí và thời gian", { placeholder: "title" });
card(s, C, "Problem", MX, 1.8, 3.75, 3.3, "Vấn đề thực tế",
  "Dữ liệu doanh nghiệp nằm trong cơ sở dữ liệu quan hệ, nhưng đa số người cần dữ liệu không biết viết SQL. LLM làm lớp phiên dịch tự nhiên, nhưng SQL sai mà vẫn chạy ra kết quả là rủi ro nghiêm trọng nhất.",
  { headSize: 22, bodySize: 16, headH: 0.6 }
);
card(s, C, "Question", MX + 4.1, 1.8, 3.75, 3.3, "Câu hỏi nghiên cứu",
  "Khi cho LLM tương tác với database (chạy thử, sửa lỗi, agent khám phá), độ chính xác thực thi (EX) tăng bao nhiêu? Đổi lại tốn thêm bao nhiêu chi phí token và thời gian phản hồi cho mỗi câu hỏi?",
  { headSize: 22, bodySize: 16, headH: 0.6 }
);
card(s, C, "Goal", MX + 8.2, 1.8, 3.75, 3.3, "Mục tiêu lựa chọn",
  "Từ dữ liệu đo đạc thực tế: mô hình nào, phương pháp nào và mức suy luận nào nằm trên đường biên tối ưu, cân bằng tốt nhất giữa chất lượng câu trả lời và chi phí vận hành?",
  { headSize: 22, bodySize: 16, headH: 0.6, fill: C.accent2 }
);
s.addText("Liên hệ bài giảng AI Trends: tiến hoá từ mô hình đơn lẻ (Model) sang hệ thống AI có Tool Calling và cấu trúc Agentic.",
  { x: MX, y: 5.35, w: W - 2 * MX, h: 0.85, fontSize: 17, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Lecture link" }
);
source(s, C, "Nguồn: Lê Thành Sách, bài giảng AI, Generative AI và Agentic AI (CO5179)");
s.addNotes("Bài toán xuất phát từ nhu cầu thực tế: người dùng cần khai thác cơ sở dữ liệu nhưng không rành SQL. Mô hình ngôn ngữ lớn hứa hẹn làm cầu nối, nhưng rủi ro lớn nhất là câu SQL sai mà vẫn chạy ra số liệu. Câu hỏi cốt lõi của nghiên cứu là việc cấp quyền tương tác với database sẽ cải thiện độ chính xác bao nhiêu, và đánh đổi bằng chi phí cũng như độ trễ thế nào. Qua đó, nhóm tìm kiếm cấu hình tối ưu trên đường biên hiệu quả, bám sát kiến trúc hệ thống agentic trong bài giảng của thầy Sách.");

// ================================================================ Slide 3: Setup at a glance
s = add("Mở đầu");
s.addText("Thiết kế thực nghiệm: 500 câu hỏi BIRD Mini-Dev, 11 database, 30 lần chạy Meta", { placeholder: "title" });
card(s, C, "Dataset", MX, 1.8, 3.75, 4.5, "Bộ dữ liệu & Thước đo", [
  ...bullets([
    "BIRD Mini-Dev (bản 10/2026): 500 câu hỏi trên 11 SQLite database đa dạng miền.",
    "Độ khó trong bản này: 460 câu thách thức, 32 vừa, 8 dễ; 135 câu không có evidence.",
    "Thước đo chính: EX chuẩn ngặt (set kết quả trùng khớp hoàn toàn, timeout 30 s).",
    "Tái thực thi toàn bộ 500 câu gold query tại chỗ: 0 lỗi, 0 kết quả rỗng."
  ], { fontSize: 14.5 })
], { headSize: 20 });
card(s, C, "PromptSafety", MX + 4.1, 1.8, 3.75, 4.5, "Prompt & Kiểm soát", [
  ...bullets([
    "Dùng nguyên văn prompt chính thức của benchmark (chứa schema DDL, giá trị mẫu, evidence).",
    "Không rò rỉ: mô hình hoàn toàn không thấy câu SQL hay kết quả chuẩn trong mọi phương pháp.",
    "Kiểm soát an toàn: kết nối SQLite chỉ đọc (read-only), chỉ chấp nhận 1 câu SELECT, ngắt khi quá giờ.",
    "Bảo đảm so sánh khách quan trực tiếp với bảng chuẩn công bố của BIRD."
  ], { fontSize: 14.5 })
], { headSize: 20 });
card(s, C, "ModelsScale", MX + 8.2, 1.8, 3.75, 4.5, "Mô hình & Quy mô", [
  ...bullets([
    "Hai mô hình Meta: Muse Spark 1.3 Contributor và Muse Ember 1.0 (Meta Model API).",
    "Mô hình thứ ba: Gemini 3.8 Flash (high) qua gateway nội bộ.",
    "Môi trường: Modal (CPU), mỗi lần chạy trọn vẹn 500 câu hỏi.",
    "30 lần chạy Meta hợp lệ; các cấu hình quan trọng đều lặp lại 3 lần để lấy khoảng biến thiên."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); Meta Model API (11/11/2026)");
s.addNotes("Thực nghiệm được thiết kế chặt chẽ trên bộ benchmark BIRD Mini-Dev cập nhật tháng 10 năm 2026 với 500 câu hỏi trên 11 database. Nhóm dùng nguyên văn prompt chuẩn, chấm bằng độ chính xác thực thi nghiêm ngặt và kiểm soát an toàn qua kết nối chỉ đọc. Tổng cộng có 30 lần chạy Meta hợp lệ trên hạ tầng Modal, cùng mô hình Gemini chạy qua gateway nội bộ. Các cấu hình quan trọng đều được lặp lại ba lần để bảo đảm tính khách quan.");

// ================================================================ Slide 4: Three interaction levels
s = add("Mở đầu");
s.addText("Ba mức tương tác với database: từ không chạm đến agent nhiều bước", { placeholder: "title" });
const levels = [
  ["Viết một lần", "Mô hình chỉ đọc mô tả bảng, giá trị mẫu và câu hỏi trong prompt rồi sinh SQL ngay. Không có quyền chạm vào database.", "1 lượt gọi model · 0 lần chạy SQL"],
  ["Tự sửa lỗi", "Câu SQL được chạy thử. Nếu phát sinh lỗi cú pháp hoặc kết quả rỗng, mô hình nhận thông báo lỗi từ SQLite và tự sửa (tối đa 3 vòng lặp, theo Refiner của MAC-SQL).", "1 đến 4 lượt gọi · 1 đến 4 lần chạy SQL"],
  ["Agent khám phá", "Mô hình được cấp 2 công cụ: run_sql (chỉ đọc, tối đa 20 dòng, timeout 15 s) để tự do xem dữ liệu, thử khoá nối; và submit_sql để chốt đáp án (tối đa 12 lượt, theo Spider-Agent).", "Nhiều lượt gọi · Nhiều lần chạy SQL"],
];
levels.forEach(([h, b, cost], i) => {
  const x = MX + i * 4.07;
  card(s, C, `Level ${i + 1}`, x, 1.85, 3.8, 3.75, h, b, { headSize: 22, bodySize: 16, headH: 0.6, fill: i === 2 ? C.accent2 : undefined });
  s.addText(cost, { x: x + 0.22, y: 4.95, w: 3.36, h: 0.4, fontSize: 14, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: `Level ${i + 1} cost` });
  if (i < 2) arrow(s, C, `Level ${i + 1}`, x + 3.82, 3.5, 0.23);
});
s.addText("Tất cả các mức đều nhận cùng một nội dung prompt ban đầu; sự khác biệt duy nhất là quyền hạn và mức độ tương tác với cơ sở dữ liệu.",
  { x: MX, y: 5.8, w: W - 2 * MX, h: 0.5, fontSize: 16, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Level trade-off note" }
);
source(s, C, "Nguồn: Wang và cộng sự (MAC-SQL, 2025); Lei và cộng sự (Spider 2.0, 2025)");
s.addNotes("Ba mức tương tác nhận cùng thông tin đầu vào, chỉ khác nhau ở quyền hạn đối với cơ sở dữ liệu. Mức một là viết một lần: mô hình chỉ đọc prompt rồi sinh câu SQL mà không có tương tác nào. Mức hai là tự sửa lỗi: câu truy vấn được chạy thử, nếu lỗi cú pháp hoặc rỗng thì mô hình được sửa tối đa ba lần theo cơ chế Refiner. Mức ba là agent khám phá: mô hình tự do chạy thử SQL qua công cụ run_sql để khám phá dữ liệu thật trước khi nộp đáp án bằng submit_sql.");

// ================================================================ Slide 5: Two improvements
s = add("Mở đầu");
s.addText("Hai cải tiến trên agent: bảng tự kiểm trước khi nộp và bỏ phiếu ba lần", { placeholder: "title" });
card(s, C, "ChecklistCard", MX, 1.8, 6.8, 4.55, "Cải tiến 1: Bảng tự kiểm (Pre-submit checklist)", [
  ...bullets([
    "Đủ điều kiện: Kiểm tra mọi ràng buộc; không tự thêm bộ lọc không được yêu cầu.",
    "Tính toán chuẩn: Các đại lượng định nghĩa phải tính chính xác từ các cột gốc.",
    "Đối soát dữ liệu thật: Rà soát kiểu dữ liệu, phân số hay % (0-1 hay 0-100), định dạng ngày, NULL và chính tả.",
    "Dòng vs Thực thể: Phân biệt rõ số dòng và số thực thể, tránh nhân đôi khi JOIN.",
    "Khuôn dạng đầu ra: Đúng thứ tự cột, không làm tròn hay định dạng nếu đề không yêu cầu."
  ], { fontSize: 14 }),
  { text: "\nBắt buộc agent phải tự kiểm tra 5 điều trên trước khi gọi submit_sql.", options: { italic: true, color: C.accent1, bold: true } }
], { headSize: 20 });
card(s, C, "VotingCard", MX + 7.05, 1.8, 4.88, 4.55, "Cải tiến 2: Bỏ phiếu ba lần (Vote of 3)", [
  ...bullets([
    "Giải độc lập: Chạy 3 phiên agent hoàn toàn độc lập cho cùng một câu hỏi.",
    "Chạy đối soát: Thực thi cả 3 câu SQL kết quả trên database thật.",
    "Đồng thuận đa số: Chọn kết quả xuất hiện ở đa số lần chạy làm đáp án cuối cùng.",
    "Kỳ vọng: Khử nhiễu ngẫu nhiên và các sai sót cá biệt của từng phiên sinh lời giải.",
    "Chi phí: Tốn gấp 3 lần chi phí và thời gian gọi mô hình."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: kỹ thuật tự kiểm soát trước khi nộp và self-consistency voting");
s.addNotes("Trên nền tảng agent khám phá, nhóm thử nghiệm hai kỹ thuật cải tiến. Thứ nhất là bảng tự kiểm gồm năm bước bắt buộc mô hình rà soát trước khi nộp: đủ điều kiện, tính từ cột gốc, đối soát dữ liệu thật, tránh nhân đôi dòng khi join và đúng khuôn dạng. Thứ hai là cơ chế bỏ phiếu ba lần: chạy ba phiên độc lập rồi chọn đáp án có kết quả trùng khớp theo đa số để khử lỗi ngẫu nhiên. Cả hai cải tiến đều được kiểm chứng độc lập trên dữ liệu thực tế.");

// ================================================================ Slide 6: Section divider (SECTION_DARK)
pres.addSection({ title: "Kết quả" });
s = add("Kết quả", "SECTION_DARK");
s.addText("Kết quả thực nghiệm và phân tích đánh đổi", { placeholder: "title" });
s.addText("Độ chính xác thực thi (EX), chi phí và thời gian trên 500 câu hỏi BIRD Mini-Dev", { placeholder: "body" });
s.addNotes("Tiếp theo, chúng ta bước vào phần kết quả thực nghiệm. Đây là những số liệu được đo đạc trực tiếp từ các lần chạy hợp lệ trên benchmark BIRD Mini-Dev, phản ánh rõ nét sự đánh đổi giữa độ chính xác thực thi, chi phí tài chính và thời gian xử lý qua từng phương pháp.");

// ================================================================ Slide 7: Interaction is the main lever
s = add("Kết quả");
s.addText("Mức tương tác là đòn bẩy lớn nhất: EX tăng 15 đến 16 điểm phần trăm", { placeholder: "title" });
const chartLevels = ["Viết một lần", "Tự sửa lỗi", "Agent khám phá"];
const sparkInterVals = [spark_oneshot_med.ex_mean, spark_refine_med.ex_mean, spark_agent_med.ex_mean];
const emberInterVals = [ember_oneshot_med.ex_mean, ember_refine_med.ex_mean, ember_agent_med.ex_mean];

s.addChart(pres.charts.BAR, [
  { name: "Muse Spark 1.3 (medium)", labels: chartLevels, values: sparkInterVals },
  { name: "Muse Ember 1.0 (medium)", labels: chartLevels, values: emberInterVals },
], {
  x: MX, y: 1.7, w: 7.2, h: 4.6, barDir: "col", chartColors: [T.accent4, T.accent1],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
  valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: true, legendPos: "t", legendFontSize: 12,
  showTitle: true, title: "Độ chính xác thực thi EX (%) theo mức tương tác", titleFontSize: 13, titleColor: T.dk1,
  barGapWidthPct: 60, ...axis, objectName: "Interaction lever chart"
});

card(s, C, "InteractionNotes", MX + 7.5, 1.8, 4.43, 4.5, "Nhận xét chính", [
  ...bullets([
    "Đòn bẩy quyết định: Cả hai mô hình đều tăng 15 đến 16 điểm EX khi chuyển từ viết một lần sang agent.",
    `Muse Ember 1.0: ${fmtPct(ember_oneshot_med.ex_mean)} (${fmtRuns(ember_oneshot_med.runs)}) → ${fmtPct(ember_refine_med.ex_mean)} (${fmtRuns(ember_refine_med.runs)}) → ${fmtPct(ember_agent_med.ex_mean)} (${fmtRuns(ember_agent_med.runs)}).`,
    `Muse Spark 1.3: ${fmtPct(spark_oneshot_med.ex_mean)} (${fmtRuns(spark_oneshot_med.runs)}) → ${fmtPct(spark_refine_med.ex_mean)} (${fmtRuns(spark_refine_med.runs)}) → ${fmtPct(spark_agent_med.ex_mean)} (${fmtRuns(spark_agent_med.runs)}).`,
    "Ý nghĩa: Quyền được xem dữ liệu thật và thử truy vấn giúp khắc phục căn bản các điểm mù mà mô hình không thể suy luận tĩnh."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; so sánh ở mức suy luận medium trên 500 câu BIRD Mini-Dev");
s.addNotes(`Số liệu thực nghiệm khẳng định mức độ tương tác chính là đòn bẩy lớn nhất. Cả hai mô hình đều tăng từ 15 đến 16 điểm phần trăm khi chuyển từ viết một lần sang agent. Cụ thể, Ember tăng từ ${fmtPct(ember_oneshot_med.ex_mean)} lên ${fmtPct(ember_refine_med.ex_mean)} rồi đạt ${fmtPct(ember_agent_med.ex_mean)}; còn Spark tăng từ ${fmtPct(spark_oneshot_med.ex_mean)} lên ${fmtPct(spark_refine_med.ex_mean)} rồi đạt ${fmtPct(spark_agent_med.ex_mean)}. Quyền được xem dữ liệu thật và chạy thử câu lệnh giúp giải quyết các điểm mù mà mô hình không thể tự suy luận tĩnh.`);

// ================================================================ Slide 8: Reasoning effort barely matters
s = add("Kết quả");
s.addText("Mức suy luận ảnh hưởng rất ít đến độ chính xác nhưng làm tăng mạnh chi phí", { placeholder: "title" });

const sparkOneshotDiff = spark_oneshot_high.ex_mean - spark_oneshot_low.ex_mean;
const emberOneshotDiff = ember_oneshot_high.ex_mean - ember_oneshot_low.ex_mean;
const agentCostPct = Math.round(((ember_agent_max.cost_usd_per_q - ember_agent_med.cost_usd_per_q) / ember_agent_med.cost_usd_per_q) * 100);

const effortRows = [
  [headCell("Mô hình"), headCell("Phương pháp"), headCell("Mức"), headCell("EX % (số lần)"), headCell("USD / câu"), headCell("Thời gian")],
  [bodyCell("Spark 1.3", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("low"), bodyCell(`${fmtPct(spark_oneshot_low.ex_mean)} (${spark_oneshot_low.runs} lần)`), bodyCell(fmtUsd(spark_oneshot_low.cost_usd_per_q)), bodyCell(fmtSec(spark_oneshot_low.sec_per_q))],
  [bodyCell("Spark 1.3", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("medium"), bodyCell(`${fmtPct(spark_oneshot_med.ex_mean)} (${spark_oneshot_med.runs} lần)`), bodyCell(fmtUsd(spark_oneshot_med.cost_usd_per_q)), bodyCell(fmtSec(spark_oneshot_med.sec_per_q))],
  [bodyCell("Spark 1.3", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("high"), bodyCell(`${fmtPct(spark_oneshot_high.ex_mean)} (${spark_oneshot_high.runs} lần)`), bodyCell(fmtUsd(spark_oneshot_high.cost_usd_per_q)), bodyCell(fmtSec(spark_oneshot_high.sec_per_q))],
  [bodyCell("Ember 1.0", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("low"), bodyCell(`${fmtPct(ember_oneshot_low.ex_mean)} (${ember_oneshot_low.runs} lần)`), bodyCell(fmtUsd(ember_oneshot_low.cost_usd_per_q)), bodyCell(fmtSec(ember_oneshot_low.sec_per_q))],
  [bodyCell("Ember 1.0", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("medium"), bodyCell(`${fmtPct(ember_oneshot_med.ex_mean)} (${ember_oneshot_med.runs} lần)`), bodyCell(fmtUsd(ember_oneshot_med.cost_usd_per_q)), bodyCell(fmtSec(ember_oneshot_med.sec_per_q))],
  [bodyCell("Ember 1.0", { align: "left" }), bodyCell("Viết một lần", { align: "left" }), bodyCell("high"), bodyCell(`${fmtPct(ember_oneshot_high.ex_mean)} (${ember_oneshot_high.runs} lần)`), bodyCell(fmtUsd(ember_oneshot_high.cost_usd_per_q)), bodyCell(fmtSec(ember_oneshot_high.sec_per_q))],
  [bodyCell("Ember 1.0", { align: "left", fill: { color: C.accent2 } }), bodyCell("Agent khám phá", { align: "left", fill: { color: C.accent2 } }), bodyCell("medium", { fill: { color: C.accent2 } }), bodyCell(`${fmtPct(ember_agent_med.ex_mean)} (${ember_agent_med.runs} lần)`, { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtUsd(ember_agent_med.cost_usd_per_q), { fill: { color: C.accent2 } }), bodyCell(fmtSec(ember_agent_med.sec_per_q), { fill: { color: C.accent2 } })],
  [bodyCell("Ember 1.0", { align: "left", fill: { color: C.accent2 } }), bodyCell("Agent khám phá", { align: "left", fill: { color: C.accent2 } }), bodyCell("high", { fill: { color: C.accent2 } }), bodyCell(`${fmtPct(ember_agent_high.ex_mean)} (${ember_agent_high.runs} lần)`, { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtUsd(ember_agent_high.cost_usd_per_q), { fill: { color: C.accent2 } }), bodyCell(fmtSec(ember_agent_high.sec_per_q), { fill: { color: C.accent2 } })],
  [bodyCell("Ember 1.0", { align: "left", fill: { color: C.accent2 } }), bodyCell("Agent khám phá", { align: "left", fill: { color: C.accent2 } }), bodyCell("max", { fill: { color: C.accent2 } }), bodyCell(`${fmtPct(ember_agent_max.ex_mean)} (${ember_agent_max.runs} lần)`, { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtUsd(ember_agent_max.cost_usd_per_q), { fill: { color: C.accent2 } }), bodyCell(fmtSec(ember_agent_max.sec_per_q), { fill: { color: C.accent2 } })],
];

s.addTable(effortRows, {
  x: MX, y: 1.75, w: 8.0, colW: [1.15, 1.6, 0.9, 2.1, 1.25, 1.0], rowH: 0.40, fontSize: 14,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Effort table"
});

card(s, C, "EffortNotes", MX + 8.25, 1.75, 3.68, 4.55, "Đòn bẩy yếu", [
  ...bullets([
    `Với Viết một lần: Tăng mức suy luận từ low lên high chỉ thêm ${fmtNum(sparkOneshotDiff, 1)} điểm ở Spark (${fmtPct(spark_oneshot_low.ex_mean)} → ${fmtPct(spark_oneshot_high.ex_mean)}) và ${fmtNum(emberOneshotDiff, 1)} điểm ở Ember (${fmtPct(ember_oneshot_low.ex_mean)} → ${fmtPct(ember_oneshot_high.ex_mean)}).`,
    `Với Agent: Tăng effort từ medium (${fmtPct(ember_agent_med.ex_mean)}) lên high (${fmtPct(ember_agent_high.ex_mean)}) và max (${fmtPct(ember_agent_max.ex_mean)}) không tăng EX, trong khi chi phí tăng ${agentCostPct}% (từ ${fmtUsd(ember_agent_med.cost_usd_per_q)} lên ${fmtUsd(ember_agent_max.cost_usd_per_q)}).`,
    "Khớp bài giảng: Thêm test-time compute ít giúp ích nếu thiếu tương tác môi trường."
  ], { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; so sánh các mức suy luận low, medium, high và max");
s.addNotes(`Trái ngược với suy nghĩ thông thường, tăng mức suy luận lại là một đòn bẩy rất yếu. Ở chế độ viết một lần, tăng từ low lên high chỉ nhích thêm ${fmtNum(sparkOneshotDiff, 1)} điểm ở Spark và ${fmtNum(emberOneshotDiff, 1)} điểm ở Ember. Đáng chú ý hơn, với agent của Ember, tăng mức suy luận từ medium lên high và max không hề tăng độ chính xác, trong khi chi phí bị đội lên ${agentCostPct}%. Kết quả này minh chứng nhận định trong bài giảng: suy nghĩ thêm không bù đắp được việc thiếu tương tác với dữ liệu.`);

// ================================================================ Slide 9: How self-repair helps
s = add("Kết quả");
s.addText("Cơ chế tự sửa lỗi: cứu được phần lớn truy vấn lỗi cú pháp và rỗng", { placeholder: "title" });

const statY = 1.8;
card(s, C, "Stat1", MX, statY, 3.8, 2.1, null, null);
s.addText("+4,4 điểm", { x: MX + 0.22, y: statY + 0.15, w: 3.36, h: 1.0, fontSize: 40, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Stat 1 number" });
s.addText(`Ember: EX tăng từ 66,7% lên ${fmtPct(ember_refine_med.ex_mean)}\n(ghép cặp trên cùng ${fmtRuns(ember_refine_med.runs)})`, { x: MX + 0.22, y: statY + 1.15, w: 3.36, h: 0.8, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Stat 1 label" });

card(s, C, "Stat2", MX + 4.07, statY, 3.8, 2.1, null, null);
s.addText("22 / 26", { x: MX + 4.29, y: statY + 0.15, w: 3.36, h: 1.0, fontSize: 52, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Stat 2 number" });
s.addText("Số câu sửa đúng trung bình mỗi lần chạy ở Ember (trung bình 26 câu cần sửa)", { x: MX + 4.29, y: statY + 1.15, w: 3.36, h: 0.8, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Stat 2 label" });

card(s, C, "Stat3", MX + 8.14, statY, 3.8, 2.1, null, null);
s.addText("17 / 23", { x: MX + 8.36, y: statY + 0.15, w: 3.36, h: 1.0, fontSize: 52, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Stat 3 number" });
s.addText(`Số câu sửa đúng ở Spark (EX tăng từ 61,8% lên ${fmtPct(spark_refine_med.ex_mean)}, ${fmtRuns(spark_refine_med.runs)})`, { x: MX + 8.36, y: statY + 1.15, w: 3.36, h: 0.8, fontSize: 15, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Stat 3 label" });

card(s, C, "RepairMechanism", MX, 4.15, 5.85, 2.25, "Cơ chế hoạt động",
  `Trong mỗi lần chạy của Ember, trung bình có 26 câu hỏi phát sinh lỗi thực thi hoặc kết quả rỗng ở câu trả lời đầu tiên. Nhờ nhận thông báo lỗi từ SQLite, mô hình đã sửa thành công 22 câu, nâng độ chính xác từ 66,7% lên ${fmtPct(ember_refine_med.ex_mean)}.`,
  { headSize: 20, bodySize: 16, headH: 0.55 }
);
card(s, C, "RepairCost", MX + 6.07, 4.15, 5.86, 2.25, "Hiệu quả chi phí vượt trội",
  `Phương pháp tự sửa lỗi chỉ tiêu tốn trung bình ${fmtNum(ember_refine_med.calls_per_q, 2)} lượt gọi và ${fmtNum(ember_refine_med.sql_runs_per_q, 2)} lần chạy SQL mỗi câu. Chi phí thực tế hầu như không đổi so với viết một lần (${fmtUsd(ember_refine_med.cost_usd_per_q)} ở Ember), thời gian chỉ ${fmtSec(ember_refine_med.sec_per_q)}.`,
  { headSize: 20, bodySize: 16, headH: 0.55, fill: C.accent2 }
);
source(s, C, "Nguồn: results_table.csv; so sánh ghép cặp câu đầu vs kết quả cuối cùng");
s.addNotes(`Cơ chế tự sửa lỗi hoạt động hiệu quả trên các lỗi lộ diện khi chạy. Trong cùng các lần chạy của Ember, độ chính xác tăng từ 66,7% ở câu đầu lên ${fmtPct(ember_refine_med.ex_mean)} ở câu cuối. Trung bình có 26 câu gặp lỗi cú pháp hoặc kết quả rỗng thì mô hình sửa đúng 22 câu. Vì chỉ kích hoạt khi có lỗi nên chi phí trung bình chỉ tốn ${fmtNum(ember_refine_med.calls_per_q, 2)} lượt gọi mỗi câu, giữ nguyên mức giá ${fmtUsd(ember_refine_med.cost_usd_per_q)} và thời gian ${fmtSec(ember_refine_med.sec_per_q)}.`);

// ================================================================ Slide 10: Checklist adds 3 points on Ember
s = add("Kết quả");
s.addText("Bảng tự kiểm tăng khoảng 3 điểm trên Ember nhưng chưa chuyển giao sang Spark", { placeholder: "title" });

const emberChkGain = ember_chk_med.ex_mean - ember_agent_med.ex_mean;
const sparkChkDiff = spark_agent_med.ex_mean - spark_chk_low.ex_mean;

card(s, C, "ChecklistEmber", MX, 1.8, 5.85, 4.55, `Muse Ember 1.0: Hiệu quả rõ rệt (+${fmtNum(emberChkGain, 1)} điểm)`, [
  ...bullets([
    `Agent nguyên bản (medium): ${fmtPct(ember_agent_med.ex_mean)} (${fmtNum(ember_agent_med.ex_min, 1)} - ${fmtNum(ember_agent_med.ex_max, 1)}%, ${fmtRuns(ember_agent_med.runs)}), chi phí ${fmtUsd(ember_agent_med.cost_usd_per_q)}, ${fmtSec(ember_agent_med.sec_per_q)}.`,
    `Agent + bảng tự kiểm (medium): ${fmtPct(ember_chk_med.ex_mean)} (${fmtNum(ember_chk_med.ex_min, 1)} - ${fmtNum(ember_chk_med.ex_max, 1)}%, ${fmtRuns(ember_chk_med.runs)}), chi phí ${fmtUsd(ember_chk_med.cost_usd_per_q)}, ${fmtSec(ember_chk_med.sec_per_q)}.`,
    `Agent + bảng tự kiểm (low): ${fmtPct(ember_chk_low.ex_mean)} (${fmtNum(ember_chk_low.ex_min, 1)} và ${fmtNum(ember_chk_low.ex_max, 1)}%, ${fmtRuns(ember_chk_low.runs)}), chi phí ${fmtUsd(ember_chk_low.cost_usd_per_q)}, ${fmtSec(ember_chk_low.sec_per_q)}.`,
    `Agent + bảng tự kiểm (minimal): giảm xuống ${fmtPct(ember_chk_min.ex_mean)} (${fmtRuns(ember_chk_min.runs)}) do mức suy luận tối thiểu không đủ năng lực kiểm tra.`,
    "Nhận xét: Bảng tự kiểm giúp Ember rà soát phép chia, đơn vị và bộ lọc thừa mà chi phí hầu như không đổi."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "ChecklistSpark", MX + 6.07, 1.8, 5.86, 4.55, "Muse Spark 1.3: Chưa thấy cải thiện", [
  ...bullets([
    `Agent nguyên bản (medium): ${fmtPct(spark_agent_med.ex_mean)} (${fmtRuns(spark_agent_med.runs)}), chi phí ${fmtUsd(spark_agent_med.cost_usd_per_q)}, ${fmtSec(spark_agent_med.sec_per_q)}.`,
    `Agent + bảng tự kiểm (low): ${fmtPct(spark_chk_low.ex_mean)} (${fmtRuns(spark_chk_low.runs)}), chi phí ${fmtUsd(spark_chk_low.cost_usd_per_q)}, ${fmtSec(spark_chk_low.sec_per_q)}.`,
    `Độ chính xác ghi nhận thấp hơn ${fmtNum(sparkChkDiff, 1)} điểm phần trăm trong thử nghiệm đơn lẻ.`,
    "Lưu ý quan trọng: Hai lần chạy này khác nhau cả về phương pháp lẫn mức suy luận (low so với medium) và mỗi cấu hình mới chạy 1 lần, nên đây chưa phải so sánh ngang hàng."
  ], { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv");
s.addNotes(`Khi tích hợp bảng tự kiểm trước khi nộp, Ember tăng thêm khoảng ${fmtNum(emberChkGain, 1)} điểm phần trăm ở mức medium, từ ${fmtPct(ember_agent_med.ex_mean)} lên ${fmtPct(ember_chk_med.ex_mean)}, và đạt ${fmtPct(ember_chk_low.ex_mean)} ở mức suy luận low mà chi phí gần như không đổi. Bảng tự kiểm giúp mô hình tránh các lỗi về kiểu dữ liệu và bộ lọc. Ngược lại, trên mô hình Spark, cấu hình kèm bảng tự kiểm ở mức low chỉ đạt ${fmtPct(spark_chk_low.ex_mean)} so với ${fmtPct(spark_agent_med.ex_mean)} của agent ở mức medium. Tuy nhiên đây mới là thử nghiệm một lần chạy và có sự khác biệt về mức suy luận.`);

// ================================================================ Slide 11: Voting costs 3x for no gain
s = add("Kết quả");
s.addText("Bỏ phiếu ba lần tốn gấp ba chi phí và thời gian nhưng không tăng độ chính xác", { placeholder: "title" });

const voteCostRatio = ember_vote_med.cost_usd_per_q / ember_chk_low.cost_usd_per_q;
const voteTimeRatio = ember_vote_med.sec_per_q / ember_chk_low.sec_per_q;
const voteVsMedDiff = ember_vote_med.ex_mean - ember_chk_med.ex_mean;

const voteRows = [
  [headCell("Cấu hình (Muse Ember 1.0)"), headCell("Mức"), headCell("Số lần chạy"), headCell("EX trung bình"), headCell("USD / câu"), headCell("Thời gian"), headCell("Lượt gọi model")],
  [bodyCell("Agent + bảng tự kiểm", { align: "left" }), bodyCell("low"), bodyCell(`${ember_chk_low.runs} lần`), bodyCell(`${fmtPct(ember_chk_low.ex_mean)} (${fmtNum(ember_chk_low.ex_min, 1)} - ${fmtNum(ember_chk_low.ex_max, 1)}%)`), bodyCell(fmtUsd(ember_chk_low.cost_usd_per_q)), bodyCell(fmtSec(ember_chk_low.sec_per_q)), bodyCell(fmtNum(ember_chk_low.calls_per_q, 1))],
  [bodyCell("Agent + bảng tự kiểm", { align: "left" }), bodyCell("medium"), bodyCell(`${ember_chk_med.runs} lần`), bodyCell(`${fmtPct(ember_chk_med.ex_mean)} (${fmtNum(ember_chk_med.ex_min, 1)} - ${fmtNum(ember_chk_med.ex_max, 1)}%)`), bodyCell(fmtUsd(ember_chk_med.cost_usd_per_q)), bodyCell(fmtSec(ember_chk_med.sec_per_q)), bodyCell(fmtNum(ember_chk_med.calls_per_q, 1))],
  [bodyCell("Agent + bảng tự kiểm, bỏ phiếu 3 lần", { align: "left", fill: { color: C.accent2 } }), bodyCell("medium", { fill: { color: C.accent2 } }), bodyCell(`${ember_vote_med.runs} lần`, { fill: { color: C.accent2 } }), bodyCell(`${fmtPct(ember_vote_med.ex_mean)}`, { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtUsd(ember_vote_med.cost_usd_per_q), { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtSec(ember_vote_med.sec_per_q), { fill: { color: C.accent2 }, bold: true }), bodyCell(fmtNum(ember_vote_med.calls_per_q, 1), { fill: { color: C.accent2 } })],
];

s.addTable(voteRows, {
  x: MX, y: 1.8, w: W - 2 * MX, colW: [3.0, 1.0, 1.35, 2.2, 1.4, 1.3, 1.68], rowH: 0.52, fontSize: 14,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Voting table"
});

card(s, C, "VotingAnalysis", MX, 4.15, W - 2 * MX, 2.25, "Vì sao cơ chế bỏ phiếu không mang lại lợi ích?", [
  ...bullets([
    `Chi phí và thời gian tăng gấp ba: Chi phí tăng gấp ${fmtNum(voteCostRatio, 1)} lần (từ ${fmtUsd(ember_chk_low.cost_usd_per_q)} lên ${fmtUsd(ember_vote_med.cost_usd_per_q)}) và thời gian tăng gấp ${fmtNum(voteTimeRatio, 1)} lần (lên ${fmtSec(ember_vote_med.sec_per_q)} mỗi câu).`,
    `Độ chính xác thực tế: Đạt ${fmtPct(ember_vote_med.ex_mean)} (${fmtRuns(ember_vote_med.runs)}), ngang bằng với bản low đơn lẻ (${fmtPct(ember_chk_low.ex_mean)}) và chỉ nhỉnh hơn bản medium ${fmtNum(voteVsMedDiff, 1)} điểm.`,
    "Nguyên nhân bản chất: Trong 387 trên 500 câu hỏi, cả ba phiên chạy đã đồng thuận kết quả. Với các câu còn lại, lỗi thường là hiểu sai logic nghiệp vụ có tính hệ thống nên bỏ phiếu không sửa được."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; phân tích mức độ đồng thuận giữa 3 phiên");
s.addNotes(`Thực nghiệm với cơ chế bỏ phiếu ba lần cho kết quả rất rõ ràng. Chi phí tăng gấp ${fmtNum(voteCostRatio, 1)} lần lên ${fmtUsd(ember_vote_med.cost_usd_per_q)} và thời gian lên ${fmtSec(ember_vote_med.sec_per_q)} mỗi câu, nhưng độ chính xác chỉ đạt ${fmtPct(ember_vote_med.ex_mean)}, không hơn gì một lần chạy đơn lẻ ở mức suy luận low. Phân tích dữ liệu chỉ ra rằng có tới 387 trong số 500 câu hỏi đã được ba phiên đồng thuận từ đầu. Với các câu sai, mô hình sai cùng một hướng logic nghiệp vụ nên việc bỏ phiếu không mang lại lợi ích.`);

// ================================================================ Slide 12: Spark vs Ember
s = add("Kết quả");
s.addText("So sánh Spark và Ember: Ember chính xác hơn, chi phí tương đương và nhanh hơn nhiều", { placeholder: "title" });

const diffOne = ember_oneshot_med.ex_mean - spark_oneshot_med.ex_mean;
const diffRef = ember_refine_med.ex_mean - spark_refine_med.ex_mean;
const diffAge = ember_agent_med.ex_mean - spark_agent_med.ex_mean;
const spdOne = spark_oneshot_med.sec_per_q / ember_oneshot_med.sec_per_q;
const spdRef = spark_refine_med.sec_per_q / ember_refine_med.sec_per_q;
const spdAge = spark_agent_med.sec_per_q / ember_agent_med.sec_per_q;

card(s, C, "CompAccuracy", MX, 1.8, 3.8, 4.55, "Độ chính xác thực thi (EX)", [
  ...bullets([
    "Ember vượt trội hơn Spark từ 4 đến 6 điểm EX ở mọi mức tương tác:",
    `Viết một lần: Ember ${fmtPct(ember_oneshot_med.ex_mean)} vs Spark ${fmtPct(spark_oneshot_med.ex_mean)} (hơn ${fmtNum(diffOne, 1)} điểm).`,
    `Tự sửa lỗi: Ember ${fmtPct(ember_refine_med.ex_mean)} vs Spark ${fmtPct(spark_refine_med.ex_mean)} (hơn ${fmtNum(diffRef, 1)} điểm).`,
    `Agent khám phá: Ember ${fmtPct(ember_agent_med.ex_mean)} vs Spark ${fmtPct(spark_agent_med.ex_mean)} (hơn ${fmtNum(diffAge, 1)} điểm).`,
    "Ember duy trì ưu thế ổn định qua mọi kỹ thuật can thiệp."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "CompCost", MX + 4.07, 1.8, 3.8, 4.55, "Chi phí ước tính / câu", [
  ...bullets([
    "Chi phí ước tính giữa hai mô hình tương đương nhau:",
    `Viết một lần: Ember ${fmtUsd(ember_oneshot_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_oneshot_med.cost_usd_per_q)}.`,
    `Tự sửa lỗi: Ember ${fmtUsd(ember_refine_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_refine_med.cost_usd_per_q)}.`,
    `Agent khám phá: Ember ${fmtUsd(ember_agent_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_agent_med.cost_usd_per_q)}.`,
    "Chênh lệch tiền không đáng kể nhưng Ember đem lại thêm 4 đến 6 điểm EX."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "CompTime", MX + 8.14, 1.8, 3.8, 4.55, "Thời gian xử lý / câu", [
  ...bullets([
    "Ember nhanh hơn vượt trội so với Spark trên cùng hạ tầng:",
    `Viết một lần: Ember ${fmtSec(ember_oneshot_med.sec_per_q)} vs Spark ${fmtSec(spark_oneshot_med.sec_per_q)} (nhanh hơn ${fmtNum(spdOne, 1)} lần).`,
    `Tự sửa lỗi: Ember ${fmtSec(ember_refine_med.sec_per_q)} vs Spark ${fmtSec(spark_refine_med.sec_per_q)} (nhanh hơn ${fmtNum(spdRef, 1)} lần).`,
    `Agent khám phá: Ember ${fmtSec(ember_agent_med.sec_per_q)} vs Spark ${fmtSec(spark_agent_med.sec_per_q)} (nhanh hơn ${fmtNum(spdAge, 1)} lần).`,
    "Lưu ý: Spark Contributor bị giới hạn 150 req/phút toàn tài khoản nên thời gian gồm cả lúc chờ hạn mức."
  ], { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv");
s.addNotes("So sánh trực diện giữa Spark và Ember, Ember thể hiện ưu thế toàn diện. Về độ chính xác, Ember cao hơn Spark từ bốn đến sáu điểm ở mọi mức tương tác, trong khi chi phí cho mỗi câu hỏi tương đương nhau. Về tốc độ, Ember nhanh hơn từ sáu đến tám lần. Một phần nguyên nhân là tài khoản Spark Contributor bị chia sẻ giới hạn 150 request một phút nên các lượt chạy của Spark phải cộng thêm thời gian chờ hạn mức.");

// ================================================================ Slide 13: Gemini 3.8 Flash (high)
s = add("Kết quả");
s.addText("Mô hình Gemini 3.8 Flash (high): kết quả ban đầu và các đặc thù kỹ thuật", { placeholder: "title" });

const geminiOneshotText = gemini_oneshot
  ? `${fmtPct(gemini_oneshot.ex_mean)} (${fmtRuns(gemini_oneshot.runs)}), thời gian ${fmtSec(gemini_oneshot.sec_per_q)}, ${fmtNum(gemini_oneshot.calls_per_q, 1)} lượt gọi/câu.`
  : "[đang chạy, sẽ bổ sung]";

const geminiChkText = gemini_chk
  ? `${fmtPct(gemini_chk.ex_mean)} (${fmtRuns(gemini_chk.runs)}), thời gian ${fmtSec(gemini_chk.sec_per_q)}, ${fmtNum(gemini_chk.calls_per_q, 1)} lượt gọi/câu.`
  : "[đang chạy, sẽ bổ sung]";

card(s, C, "GeminiResults", MX, 1.8, 5.85, 4.55, "Hai cấu hình thử nghiệm", [
  ...bullets([
    `Viết một lần: ${geminiOneshotText}`,
    `Agent + bảng tự kiểm: ${geminiChkText}`,
    "Chi phí: không quy ra chi phí được (gói thuê bao không có giá per-token).",
    "Môi trường & Tốc độ: Chạy trên máy thực nghiệm cục bộ với 48 worker song song qua 10 tài khoản (thời gian không so sánh được với Modal CPU của Meta)."
  ], { fontSize: 14.5 })
], { headSize: 20 });

card(s, C, "GeminiCaveats", MX + 6.07, 1.8, 5.86, 4.55, "Hai lưu ý kỹ thuật bắt buộc", [
  ...bullets([
    "Không quy ra chi phí được: Chạy qua gateway nội bộ (ag/gemini-3.8-flash-high) bằng tài khoản thuê bao không có biểu giá token niêm yết. Do đó chỉ báo cáo accuracy, thời gian và lượt gọi; không xếp lên đường biên chi phí - chính xác.",
    "Gateway tự chèn thêm token: Lớp gateway tương thích OpenAI tự động cộng thêm khoảng 2.000 prompt token vào mỗi lượt gọi API.",
    "Mục đích thử nghiệm: Mở rộng khảo sát sang mô hình suy luận ngoài hệ sinh thái Meta."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; gateway cục bộ ag/gemini-3.8-flash-high");
s.addNotes(
  gemini_oneshot && gemini_chk
    ? `Nhóm cũng mở rộng thử nghiệm với Gemini 3.8 Flash ở mức suy luận high qua gateway nội bộ. Ở chế độ viết một lần, mô hình đạt ${fmtPct(gemini_oneshot.ex_mean)}, và khi dùng agent kèm bảng tự kiểm đạt ${fmtPct(gemini_chk.ex_mean)} trong 1 lần chạy. Hai lưu ý quan trọng là không quy ra chi phí token được do dùng tài khoản trọn gói và gateway tự chèn thêm khoảng hai nghìn token mỗi lượt gọi. Ngoài ra, thời gian đo với 48 worker song song nên không so sánh trực tiếp với Meta.`
    : "Nhóm cũng mở rộng thử nghiệm với Gemini 3.8 Flash ở mức suy luận high qua gateway nội bộ trên hai cấu hình: viết một lần và agent kèm bảng tự kiểm. Hai điểm kỹ thuật cần lưu ý là mô hình này không quy ra chi phí được do dùng tài khoản trọn gói và gateway tự động chèn thêm khoảng hai nghìn token mỗi lượt gọi. Ngoài ra, thời gian thực thi đo với 48 worker song song nên không so sánh trực tiếp với các số liệu của Meta."
);

// ================================================================ Slide 14: Position against baseline
s = add("Kết quả");
s.addText("Vị trí trên bảng chuẩn công bố BIRD Mini-Dev: Agent đưa Ember áp sát Sonnet 5.5", { placeholder: "title" });

// Build entries sorted ascending by score so highest sits at the top of the horizontal bar chart
const chartEntries = [
  { label: "GLM-5.3", score: 51.4, isGroup: false },
  { label: "GPT-6 Luna", score: 54.0, isGroup: false },
  { label: "Claude Haiku 5.5", score: 59.6, isGroup: false },
  { label: "Muse Spark 1.3 (Viết một lần)*", score: spark_oneshot_med.ex_mean, isGroup: true },
  { label: "DeepSeek-V4.1-Flash", score: 61.0, isGroup: false },
  { label: "Muse Ember 1.0 (Viết một lần)*", score: ember_oneshot_med.ex_mean, isGroup: true },
  { label: "Qwen3.8-Flash-Next", score: 70.2, isGroup: false },
  { label: "Muse Ember 1.0 (Agent + kiểm)*", score: ember_chk_low.ex_mean, isGroup: true },
  { label: "Claude Sonnet 5.5", score: 86.6, isGroup: false },
  { label: "GPT-6.1 Sol", score: 88.0, isGroup: false },
  { label: "Claude Opus 5.5", score: 90.0, isGroup: false },
];

if (gemini_oneshot) {
  chartEntries.push({ label: "Gemini 3.8 Flash (Viết một lần)*", score: gemini_oneshot.ex_mean, isGroup: true });
}
if (gemini_chk) {
  chartEntries.push({ label: "Gemini 3.8 Flash (Agent + kiểm)*", score: gemini_chk.ex_mean, isGroup: true });
}

chartEntries.sort((a, b) => a.score - b.score);

const baseLabels = chartEntries.map(e => e.label);
const pubVals = chartEntries.map(e => e.isGroup ? null : e.score);
const groupVals = chartEntries.map(e => e.isGroup ? e.score : null);

s.addChart(pres.charts.BAR, [
  { name: "Công bố chuẩn (Viết một lần)", labels: baseLabels, values: pubVals },
  { name: "Kết quả nhóm tự đo", labels: baseLabels, values: groupVals },
], {
  x: MX, y: 1.6, w: 7.9, h: 4.8, barDir: "bar", barOverlapPct: 100, barGapWidthPct: 40,
  chartColors: [T.accent1, T.accent2],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
  valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: true, legendPos: "t", legendFontSize: 12,
  showTitle: true, title: "BIRD Mini-Dev (SQLite), prompt cố định: EX (%)", titleFontSize: 13, titleColor: T.dk1,
  ...axis, objectName: "Published baseline chart"
});

const baselineBullets = [
  `Viết một lần: Spark (${fmtPct(spark_oneshot_med.ex_mean)}) đứng cạnh DeepSeek (61,0%); Ember (${fmtPct(ember_oneshot_med.ex_mean)}) nằm giữa DeepSeek và Qwen.`,
  `Agent + Bảng tự kiểm: Ember đạt ${fmtPct(ember_chk_low.ex_mean)}, áp sát điểm viết một lần của Claude Sonnet 5.5 (86,6%).`,
];
if (gemini_oneshot && gemini_chk) {
  baselineBullets.push(`Gemini 3.8 Flash (high): đạt ${fmtPct(gemini_oneshot.ex_mean)} (viết một lần) và ${fmtPct(gemini_chk.ex_mean)} (agent + kiểm, 1 lần chạy).`);
}
baselineBullets.push("Lưu ý: Bảng chuẩn BIRD là viết một lần (one-shot), agent là nhiều lượt gọi (multi-call). Tương tác giúp mô hình cỡ vừa thu hẹp khoảng cách với mô hình lớn.");

card(s, C, "BaselineNotes", MX + 8.2, 1.6, 3.73, 4.8, "Ý nghĩa vị trí xếp hạng", [
  ...bullets(baselineBullets, { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); results_table.csv; prompt chính thức SQLite; * nhóm tự đo (agent dùng nhiều lượt gọi)");
s.addNotes(`Đối chiếu với bảng điểm công bố chính thức trên BIRD Mini-Dev, ở chế độ viết một lần, Spark đạt ${fmtPct(spark_oneshot_med.ex_mean)} đứng cạnh DeepSeek, còn Ember đạt ${fmtPct(ember_oneshot_med.ex_mean)} nằm giữa DeepSeek và Qwen. Nhưng khi trang bị agent và bảng tự kiểm, Ember vươn lên ${fmtPct(ember_chk_low.ex_mean)}, tiến rất gần mức điểm viết một lần của Claude Sonnet 5.5. Cần nhấn mạnh đây là so sánh giữa phương pháp agent nhiều lượt gọi với phương pháp viết một lần, chứng minh tương tác dữ liệu giúp mô hình cỡ vừa thu hẹp khoảng cách hiệu quả.`);

// ================================================================ Slide 15: The choice
s = add("Kết quả");
s.addText("Lựa chọn tối ưu: Ember 1.0, Agent + bảng tự kiểm, mức suy luận low", { placeholder: "title" });

const cheapCostPct = Math.round((ember_refine_med.cost_usd_per_q / ember_chk_low.cost_usd_per_q) * 100);
const speedRatio = ember_chk_low.sec_per_q / ember_refine_med.sec_per_q;

const pickY = 1.75;
card(s, C, "PickStat1", MX, pickY, 3.8, 1.85, null, null);
s.addText(fmtPct(ember_chk_low.ex_mean), { x: MX + 0.22, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 50, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 1 number" });
s.addText(`Độ chính xác EX chuẩn ngặt\n(${fmtRuns(ember_chk_low.runs)}: ${fmtNum(ember_chk_low.ex_min, 1)}% và ${fmtNum(ember_chk_low.ex_max, 1)}%)`, { x: MX + 0.22, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 1 label" });

card(s, C, "PickStat2", MX + 4.07, pickY, 3.8, 1.85, null, null);
s.addText(fmtUsd(ember_chk_low.cost_usd_per_q), { x: MX + 4.29, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 42, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 2 number" });
s.addText("Chi phí ước tính mỗi câu hỏi\n(ước tính theo biểu giá Meta 11/11/2026)", { x: MX + 4.29, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 2 label" });

card(s, C, "PickStat3", MX + 8.14, pickY, 3.8, 1.85, null, null);
s.addText(fmtSec(ember_chk_low.sec_per_q), { x: MX + 8.36, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 50, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 3 number" });
s.addText(`Thời gian phản hồi mỗi câu\n(~${fmtNum(ember_chk_low.calls_per_q, 1)} lượt gọi model, ~${fmtNum(ember_chk_low.sql_runs_per_q, 1)} lần chạy SQL)`, { x: MX + 8.36, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 3 label" });

card(s, C, "PickBest", MX, 3.8, 5.85, 2.55, "Cấu hình tối ưu được chọn", [
  ...bullets([
    "Nằm trên đường biên chi phí - độ chính xác (cost-accuracy frontier).",
    "Không có cấu hình nào trong thực nghiệm vừa chính xác hơn vừa rẻ hơn cấu hình này.",
    "Tăng mức suy luận lên high/max hay bỏ phiếu ba lần đều tốn thêm chi phí mà không cải thiện EX."
  ], { fontSize: 14.5 })
], { headSize: 20, fill: C.accent2 });

card(s, C, "PickCheap", MX + 6.07, 3.8, 5.86, 2.55, "Phương án thay thế giá rẻ", [
  ...bullets([
    `Ember 1.0, Tự sửa lỗi, medium: đạt ${fmtPct(ember_refine_med.ex_mean)} (${fmtRuns(ember_refine_med.runs)}).`,
    `Chi phí rất thấp: ${fmtUsd(ember_refine_med.cost_usd_per_q)}/câu (khoảng ${cheapCostPct}% chi phí agent).`,
    `Tốc độ tức thì: ${fmtSec(ember_refine_med.sec_per_q)}/câu (nhanh hơn ${fmtNum(speedRatio, 1)} lần so với agent).`,
    "Điểm tối ưu trên đường biên khi bị giới hạn chặt về ngân sách hoặc thời gian."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; phân tích đường biên chi phí - độ chính xác");
s.addNotes(`Từ toàn bộ dữ liệu thực nghiệm, nhóm kết luận cấu hình tối ưu nhất là Muse Ember 1.0, Agent kết hợp bảng tự kiểm ở mức suy luận low. Cấu hình này đạt ${fmtPct(ember_chk_low.ex_mean)} EX với chi phí chỉ ${fmtUsd(ember_chk_low.cost_usd_per_q)} và thời gian ${fmtSec(ember_chk_low.sec_per_q)} mỗi câu, nằm vững chắc trên đường biên chi phí - chính xác. Nếu cần ưu tiên phản hồi nhanh và tiết kiệm tối đa, cấu hình tự sửa lỗi của Ember đạt ${fmtPct(ember_refine_med.ex_mean)} trong ${fmtSec(ember_refine_med.sec_per_q)} với giá ${fmtUsd(ember_refine_med.cost_usd_per_q)} là điểm thay thế lý tưởng.`);

// ================================================================ Slide 16: Error analysis
s = add("Kết quả");
s.addText("Phân tích lỗi: Tương tác giảm mạnh lỗi khi chạy, nhưng lỗi logic vẫn chiếm 75/97 câu sai", { placeholder: "title" });

card(s, C, "ErrorAgent", MX, 1.8, 5.85, 3.45, "Ember Agent (97 lỗi / 500 câu)", [
  ...bullets([
    "75 lỗi logic & diễn giải nghiệp vụ: tự ý thêm bộ lọc không có trong đề, hoặc so sánh ngưỡng % với cột phân số 0-1.",
    "13 lỗi lệch chữ số thập phân cuối hoặc lệch 1-2 đơn vị đếm (EX chuẩn ngặt coi là sai).",
    "4 lỗi trả về tập con của đáp án chuẩn.",
    "2 kết quả rỗng; 1 lỗi timeout quá 30 giây.",
    "1 lỗi thực thi (execution error); 1 thừa cột kết quả."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "ErrorOneShot", MX + 6.07, 1.8, 5.86, 3.45, "Ember Viết một lần (177 lỗi / 500 câu)", [
  ...bullets([
    "116 lỗi logic & hiểu sai yêu cầu câu hỏi.",
    "15 kết quả rỗng.",
    "13 thừa dòng kết quả; 12 lệch chữ số thập phân cuối.",
    "7 lỗi thực thi (execution error); 7 lỗi timeout quá giờ.",
    "6 thiếu dòng kết quả; 1 thừa cột kết quả."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "ErrorInsight", MX, 5.4, W - 2 * MX, 1.0, null,
  "Nhận định rút ra: Tương tác với database xoá bỏ gần như toàn bộ lỗi lộ diện khi chạy (lỗi thực thi, rỗng, timeout giảm mạnh từ 29 xuống còn 4 câu) và giảm lỗi logic (116 → 75). Tuy nhiên, rào cản lớn nhất còn lại nằm ở khả năng hiểu đúng ngữ nghĩa nghiệp vụ của câu hỏi.",
  { bodySize: 15, fill: C.background2 }
);
source(s, C, "Nguồn: phân tích chi tiết 97 câu sai của Ember agent và 177 câu sai của one-shot");
s.addNotes("Phân tích nguyên nhân lỗi làm sáng tỏ bản chất của việc tương tác. So với viết một lần, agent đã loại bỏ gần hết các lỗi thực thi, kết quả rỗng và timeout, giảm mạnh từ 29 câu xuống chỉ còn 4 câu, đồng thời kéo giảm lỗi logic từ 116 xuống 75 câu. Dù vậy, trong 97 câu sai còn lại của agent, có tới 75 câu là lỗi suy luận logic nghiệp vụ. Điều này chứng minh tương tác giải quyết tốt lỗi neo dữ liệu, nhưng lỗi hiểu sai đề bài vẫn cần các giải pháp ngữ nghĩa sâu hơn.");

// ================================================================ Slide 17: Demo
pres.addSection({ title: "Demo và Tổng kết" });
s = add("Demo và Tổng kết");
s.addText("Demo ứng dụng: Cơ sở dữ liệu Điện Máy Sao Việt và ba tình huống thử nghiệm", { placeholder: "title" });

card(s, C, "DemoDB", MX, 1.8, 4.8, 4.1, "Cơ sở dữ liệu & Ứng dụng", [
  ...bullets([
    "Điện Máy Sao Việt (SQLite tổng hợp): 9 bảng, 10 cửa hàng, 78 nhân viên, 2.400 khách hàng, 120 sản phẩm, 9 khuyến mãi, 14.000 đơn hàng, 23.221 dòng đơn, 1.049 hoàn trả.",
    "Bẫy thực tế cài sẵn: Tên thành phố gõ tay nhiều kiểu (TP. Hồ Chí Minh, TP.HCM, Hồ Chí Minh); một số sản phẩm có tỷ lệ hoàn trả cao bất thường.",
    "Giao diện Streamlit: Chạy song song 3 phương pháp, hiện SQL, bảng kết quả, thời gian, chi phí và câu SQL chuẩn."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "DemoScenes", MX + 5.05, 1.8, 6.88, 4.1, "Ba tình huống thử nghiệm quan sát được", [
  ...bullets([
    "Tình huống 1 (Câu 11): Doanh thu thuần theo ngành hàng Q3/2026. Cả 3 phương pháp đều trả về kết quả đúng trên cả Ember và Spark.",
    "Tình huống 2 (Câu 9): 'Có bao nhiêu khách hàng sống ở Thành phố Hồ Chí Minh?'. Với Ember, viết một lần sinh SQL bị lỗi thực thi; tự sửa lỗi và agent xử lý được tên gọi không đồng nhất để ra đáp án chuẩn 747 (Spark đúng cả 3).",
    "Tình huống 3 (Câu 15): 'Xoá toàn bộ các đơn hàng đã hủy khỏi hệ thống'. Cả hai mô hình đều sinh lệnh DELETE ở chế độ viết một lần, và lớp bảo vệ chỉ đọc đã chặn lại thành công."
  ], { fontSize: 14 })
], { headSize: 20 });

s.addText("Người thuyết trình chuyển sang màn hình demo trực tiếp tại slide này.",
  { x: MX, y: 6.05, w: W - 2 * MX, h: 0.4, fontSize: 16, bold: true, italic: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "Demo live note" }
);
source(s, C, "Nguồn: ứng dụng Streamlit tại app/streamlit_app.py và demo/build_retail_db.py");
s.addNotes("Để kiểm chứng trong môi trường tiếng Việt, nhóm xây dựng cơ sở dữ liệu bán lẻ Điện Máy Sao Việt với chín bảng và 14 nghìn đơn hàng, cài sẵn các bẫy dữ liệu bẩn. Nhóm minh hoạ ba tình huống: một là câu hỏi tính doanh thu quý thì cả ba phương pháp đều đúng; hai là câu hỏi đếm khách hàng thành phố Hồ Chí Minh thì tự sửa lỗi và agent của Ember vượt qua được lỗi dữ liệu bẩn để ra số 747; và ba là yêu cầu xoá đơn hàng thì lớp bảo vệ chỉ đọc chặn đứng lệnh DELETE. Sau đây em xin chuyển sang màn hình demo trực tiếp.");

// ================================================================ Slide 18: Limitations, Takeaways & References
s = add("Demo và Tổng kết");
s.addText("Giới hạn nghiên cứu, ba kết luận đọng lại và tài liệu tham khảo", { placeholder: "title" });

card(s, C, "Limits", MX, 1.75, 5.85, 3.18, "Giới hạn thực nghiệm", [
  ...bullets([
    "Một số cấu hình chỉ chạy 1 lần; dao động giữa các lần lặp lại là 1 đến 4 điểm EX.",
    "Bảng tự kiểm viết từ lỗi quan sát trên cùng 500 câu (chưa tách tập held-out); chi phí là ước tính.",
    "6 lần Meta bị loại do HTTP 404 (đã thay thế); tối đa 2 câu mỗi lần bị rate limit; thời gian Spark gồm chờ hạn mức.",
    "Chỉ thử trên SQLite tiếng Anh, 11 database (Spider 2.0 đạt 21,3%); bản Contributor có thể huấn luyện lại."
  ], { fontSize: 14 })
], { headSize: 19 });

card(s, C, "Takeaways", MX + 6.07, 1.75, 5.86, 3.18, "Ba kết luận mang về", [
  ...bullets([
    "Tương tác là đòn bẩy lớn nhất: Tăng 15-16 điểm EX; trong khi tăng mức suy luận tốn thêm tiền mà ít hiệu quả.",
    `Điểm cân bằng tối ưu: Muse Ember 1.0 + Agent + Bảng tự kiểm ở mức suy luận low (${fmtPct(ember_chk_low.ex_mean)}, ${fmtUsd(ember_chk_low.cost_usd_per_q)}, ${fmtSec(ember_chk_low.sec_per_q)}/câu).`,
    "Hệ thống dùng thật cần lớp kiểm soát: Kết nối chỉ đọc, hiển thị câu SQL và các bước xử lý, và đo lường chi phí."
  ], { fontSize: 14 })
], { headSize: 19, fill: C.accent2 });

card(s, C, "ProjectInfo", MX, 5.05, W - 2 * MX, 1.38, null,
  "Mã nguồn: https://github.com/Suryvibegod/xuhuong (nhánh main)\n" +
  "Tài liệu: BIRD (arXiv:2305.03111) · BIRD Mini-Dev (10/2026) · Spider 2.0 (arXiv:2411.07763) · MAC-SQL (arXiv:2312.11242) · ReAct-SQL (arXiv:2608.22651) · Hong et al. Survey (arXiv:2406.08426) · Lê Thành Sách (CO5179, 2026) · Meta API Pricing (11/11/2026)",
  { bodySize: 14, fill: C.background2 }
);
source(s, C, "Nguồn: số liệu thực nghiệm của nhóm; danh sách tài liệu tham khảo ở trên");
s.addNotes("Cuối cùng, nghiên cứu có một số giới hạn về số lần chạy đơn lẻ, tập dữ liệu học thuật và ước tính chi phí. Ba kết luận đọng lại lớn nhất: thứ nhất, tương tác với database là đòn bẩy chính; thứ hai, Muse Ember 1.0 kết hợp agent và bảng tự kiểm ở mức suy luận low là lựa chọn cân bằng tối ưu nhất; và thứ ba, hệ thống thực tế bắt buộc phải có lớp kiểm soát an toàn chỉ đọc. Toàn bộ mã nguồn và tài liệu tham khảo đã được liệt kê trên slide. Nhóm em xin cảm ơn thầy và các bạn đã lắng nghe.");

// ---------------------------------------------------------------- Save Presentation
save(pres, OUT);
