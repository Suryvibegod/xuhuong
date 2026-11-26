// Mini-project deck generator: "Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database?"
// Đánh đổi giữa độ chính xác, chi phí và thời gian
const fs = require("fs");
const path = require("path");

const { createDeck, card, badge, bullets, source, arrow, save, THEME, W, MX, chartText, notesFor } = require("../shared/lib.js");
const NOTES = notesFor("Video 2: Mini-project");
const CSV_PATH = process.env.RESULTS_CSV || path.join(__dirname, "../../experiments/results_table.csv");
const OUT = process.argv[2] || path.join(__dirname, "CO5179-miniproject-slides.pptx");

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
const HELDOUT = JSON.parse(fs.readFileSync(process.env.HELDOUT_JSON || path.join(__dirname, "../../heldout/results.json"), "utf8"));
const ho_fixed = HELDOUT.runs.heldout_fixed_low;
const ho_agent = HELDOUT.runs.heldout_agent_low;
const ho_chk = HELDOUT.runs.heldout_agent_checklist_low;
const ho_fixed2 = HELDOUT.runs.heldout_fixed_low_run2;
const ho_chk2 = HELDOUT.runs.heldout_agent_checklist_low_run2;
const md_agent = HELDOUT.runs.minidev_agent_low;
const md_agent2 = HELDOUT.runs.minidev_agent_low_run2;
const ho_agent2 = HELDOUT.runs.heldout_agent_low_run2;
const listEx = (...runs) => runs.filter(Boolean).map(r => fmtNum(r.ex, 1)).join(" và ") + "%";
const sure = (pair) => pair.ci95_pp[0] > 0 || pair.ci95_pp[1] < 0;
const md_chk3 = HELDOUT.runs.minidev_agent_checklist_low_run3;
const md_chk4 = HELDOUT.runs.minidev_agent_checklist_low_run4;
const ho_fa = HELDOUT.averaged["heldout: one shot (mean of 2 runs) -> agent low"];
const ho_ac = HELDOUT.averaged["heldout: agent low -> checklist low (mean of 2 runs)"];
const md_ac = HELDOUT.averaged["minidev: agent low -> checklist low (mean of runs 3 and 4)"];
const AUDIT = JSON.parse(fs.readFileSync(path.join(__dirname, "../../heldout/audit/summary.json"), "utf8")).label_rates_random_samples;
const fmtSigned = (n) => (n > 0 ? "+" : n < 0 ? "−" : "") + fmtNum(Math.abs(n), 1);
const fmtP = (n) => n.toFixed(2).replace(".", ",");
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
  "Nhóm Tuấn và những người bạn: Nguyễn Minh Tuấn (2470574), Nguyễn Huy Hoàng (2570197), Lê Đức Hoàng Nam (2570113)\n" +
  "HK261 · Trường Đại học Bách khoa TP.HCM (HCMUT)",
  { placeholder: "body" }
);
s.addNotes(NOTES[0]);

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
  "Từ dữ liệu đo đạc thực tế: mô hình nào, phương pháp nào và mức suy luận nào nằm trên đường biên, cân bằng tốt nhất giữa chất lượng câu trả lời và chi phí vận hành?",
  { headSize: 22, bodySize: 16, headH: 0.6, fill: C.accent2 }
);
s.addText("Liên hệ bài giảng AI Trends: tiến hoá từ mô hình đơn lẻ (Model) sang hệ thống AI có Tool Calling và cấu trúc Agentic.",
  { x: MX, y: 5.35, w: W - 2 * MX, h: 0.85, fontSize: 17, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Lecture link" }
);
source(s, C, "Nguồn: Lê Thành Sách, bài giảng AI, Generative AI và Agentic AI (CO5179)");
s.addNotes(NOTES[1]);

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
    "Đối chiếu bảng công bố cần phân biệt một lượt gọi với phương pháp nhiều lượt gọi."
  ], { fontSize: 14.5 })
], { headSize: 20 });
card(s, C, "ModelsScale", MX + 8.2, 1.8, 3.75, 4.5, "Mô hình & Quy mô", [
  ...bullets([
    "Hai mô hình Meta: Muse Spark 1.3 Contributor và Muse Ember 1.0 (Meta Model API).",
    "Mô hình thứ ba: Gemini 3.8 Flash (high) qua gateway nội bộ.",
    "Meta trên Modal CPU; Gemini chạy cục bộ. Mỗi lượt đủ 500 câu hỏi.",
    "30 lần Meta và 2 lần Gemini; một số cấu hình lặp 2–3 lần, số còn lại 1 lần."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); Meta Model API (11/11/2026)");
s.addNotes(NOTES[2]);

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
s.addText("Cùng schema, câu hỏi và evidence trong prompt chính thức; khác quyền tương tác và hướng dẫn cho từng phương pháp.",
  { x: MX, y: 5.8, w: W - 2 * MX, h: 0.5, fontSize: 16, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Level trade-off note" }
);
source(s, C, "Nguồn: Wang và cộng sự (MAC-SQL, 2025); Lei và cộng sự (Spider 2.0, 2025)");
s.addNotes(NOTES[3]);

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
    "Kỳ vọng giảm một số lỗi ngẫu nhiên; kiểm tra trên cùng tập, chưa có held-out.",
    "Chi phí: Tốn gấp 3 lần chi phí và thời gian gọi mô hình."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: kỹ thuật tự kiểm soát trước khi nộp và self-consistency voting");
s.addNotes(NOTES[4]);

// ================================================================ Slide 6: Section divider (SECTION_DARK)
pres.addSection({ title: "Kết quả" });
s = add("Kết quả", "SECTION_DARK");
s.addText("Kết quả thực nghiệm và phân tích đánh đổi", { placeholder: "title" });
s.addText("Độ chính xác thực thi (EX), chi phí và thời gian trên 500 câu hỏi BIRD Mini-Dev", { placeholder: "body" });
s.addNotes(NOTES[5]);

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
s.addNotes(NOTES[6]);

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
    `Với Agent: Tăng effort từ medium (${fmtPct(ember_agent_med.ex_mean)}) lên high (${fmtPct(ember_agent_high.ex_mean)}) và max (${fmtPct(ember_agent_max.ex_mean)}) chưa cho thấy cải thiện nhất quán, trong khi chi phí tăng ${agentCostPct}% (từ ${fmtUsd(ember_agent_med.cost_usd_per_q)} lên ${fmtUsd(ember_agent_max.cost_usd_per_q)}).`,
    "Khớp bài giảng: Thêm test-time compute ít giúp ích nếu thiếu tương tác môi trường."
  ], { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; so sánh các mức suy luận low, medium, high và max");
s.addNotes(NOTES[7]);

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
card(s, C, "RepairCost", MX + 6.07, 4.15, 5.86, 2.25, "Chi phí gần như không tăng",
  `Phương pháp tự sửa lỗi chỉ tiêu tốn trung bình ${fmtNum(ember_refine_med.calls_per_q, 2)} lượt gọi và ${fmtNum(ember_refine_med.sql_runs_per_q, 2)} lần chạy SQL mỗi câu. Chi phí thực tế hầu như không đổi so với viết một lần (${fmtUsd(ember_refine_med.cost_usd_per_q)} ở Ember), thời gian chỉ ${fmtSec(ember_refine_med.sec_per_q)}.`,
  { headSize: 20, bodySize: 16, headH: 0.55, fill: C.accent2 }
);
source(s, C, "Nguồn: results_table.csv; so sánh ghép cặp câu đầu vs kết quả cuối cùng");
s.addNotes(NOTES[8]);

// ================================================================ Slide 10: Checklist adds 3 points on Ember
s = add("Kết quả");
s.addText("Bảng tự kiểm: +3 điểm trên Mini-Dev, không lặp lại trên câu hỏi độc lập", { placeholder: "title" });

const emberChkGain = ember_chk_med.ex_mean - ember_agent_med.ex_mean;
const sparkChkDiff = spark_agent_med.ex_mean - spark_chk_low.ex_mean;

card(s, C, "ChecklistEmber", MX, 1.8, 5.85, 4.55, `Trên 500 câu Mini-Dev: +${fmtNum(emberChkGain, 1)} điểm cho Ember`, [
  ...bullets([
    `Agent (medium): ${fmtPct(ember_agent_med.ex_mean)} (${fmtRuns(ember_agent_med.runs)}); thêm bảng tự kiểm: ${fmtPct(ember_chk_med.ex_mean)} (${fmtRuns(ember_chk_med.runs)}), chi phí gần như không đổi.`,
    `Cùng mức low, chạy lại 14-18/11: không bảng ${listEx(md_agent, md_agent2)}; có bảng ${listEx(md_chk3, md_chk4)}: ${fmtSigned(md_ac.diff_pp)} điểm (KTC 95%: ${fmtSigned(md_ac.ci95_pp[0])} đến ${fmtSigned(md_ac.ci95_pp[1])}).`,
    "Bảng được viết sau khi xem lỗi trên chính 500 câu này, nên mức tăng có thể lạc quan."
  ], { fontSize: 14 })
], { headSize: 19 });

card(s, C, "ChecklistHeldout", MX + 6.07, 1.8, 5.86, 4.55, `Trên ${ho_fixed.n} câu BIRD dev độc lập (Ember, low)`, [
  ...bullets([
    `Viết một lần ${listEx(ho_fixed, ho_fixed2)} · Agent ${listEx(ho_agent, ho_agent2)} · Agent + bảng tự kiểm ${listEx(ho_chk, ho_chk2)}.`,
    `Bảng tự kiểm: ${fmtSigned(ho_ac.diff_pp)} điểm (KTC 95%: ${fmtSigned(ho_ac.ci95_pp[0])} đến ${fmtSigned(ho_ac.ci95_pp[1])}): không giúp.`,
    `Agent so với viết một lần: ${fmtSigned(ho_fa.diff_pp)} điểm (KTC 95%: ${fmtSigned(ho_fa.ci95_pp[0])} đến ${fmtSigned(ho_fa.ci95_pp[1])}): ${sure(ho_fa) ? "có giúp, nhưng ít" : "giúp ít, chưa chắc chắn"}.`,
    `Kiểm tra mù SQL chuẩn: sai ${fmtNum(AUDIT.heldout.wrong_pct, 0)}% ở bộ này, ${fmtNum(AUDIT.minidev.wrong_pct, 0)}% ở Mini-Dev (100 câu ngẫu nhiên mỗi bộ).`
  ], { fontSize: 14 })
], { headSize: 19, fill: C.accent2 });
source(s, C, "Nguồn: results_table.csv; heldout/results.json; heldout/audit/summary.json");
s.addNotes(NOTES[9]);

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
    "387 trên 500 câu có ba phiên đồng thuận. Đồng thuận chưa bảo đảm đúng; cần xem từng câu để kết luận về nguyên nhân lỗi."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; phân tích mức độ đồng thuận giữa 3 phiên");
s.addNotes(NOTES[10]);

// ================================================================ Slide 12: Spark vs Ember
s = add("Kết quả");
s.addText("So sánh Ember và Spark ở mức medium: EX, chi phí và thời gian", { placeholder: "title" });

const diffOne = ember_oneshot_med.ex_mean - spark_oneshot_med.ex_mean;
const diffRef = ember_refine_med.ex_mean - spark_refine_med.ex_mean;
const diffAge = ember_agent_med.ex_mean - spark_agent_med.ex_mean;
const spdOne = spark_oneshot_med.sec_per_q / ember_oneshot_med.sec_per_q;
const spdRef = spark_refine_med.sec_per_q / ember_refine_med.sec_per_q;
const spdAge = spark_agent_med.sec_per_q / ember_agent_med.sec_per_q;

card(s, C, "CompAccuracy", MX, 1.8, 3.8, 4.55, "Độ chính xác thực thi (EX)", [
  ...bullets([
    "Ở mức medium, Ember có EX cao hơn Spark trong ba phương pháp:",
    `Viết một lần: Ember ${fmtPct(ember_oneshot_med.ex_mean)} vs Spark ${fmtPct(spark_oneshot_med.ex_mean)} (hơn ${fmtNum(diffOne, 1)} điểm).`,
    `Tự sửa lỗi: Ember ${fmtPct(ember_refine_med.ex_mean)} vs Spark ${fmtPct(spark_refine_med.ex_mean)} (hơn ${fmtNum(diffRef, 1)} điểm).`,
    `Agent khám phá: Ember ${fmtPct(ember_agent_med.ex_mean)} vs Spark ${fmtPct(spark_agent_med.ex_mean)} (hơn ${fmtNum(diffAge, 1)} điểm).`,
    "Số lần chạy khác nhau; đối chiếu chi tiết theo từng cấu hình."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "CompCost", MX + 4.07, 1.8, 3.8, 4.55, "Chi phí ước tính / câu", [
  ...bullets([
    "Đối chiếu chi phí ước tính theo từng phương pháp:",
    `Viết một lần: Ember ${fmtUsd(ember_oneshot_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_oneshot_med.cost_usd_per_q)}.`,
    `Tự sửa lỗi: Ember ${fmtUsd(ember_refine_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_refine_med.cost_usd_per_q)}.`,
    `Agent khám phá: Ember ${fmtUsd(ember_agent_med.cost_usd_per_q)} vs Spark ${fmtUsd(spark_agent_med.cost_usd_per_q)}.`,
    "Chi phí là ước tính; xem từng dòng thay vì khẳng định tương đương."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "CompTime", MX + 8.14, 1.8, 3.8, 4.55, "Thời gian xử lý / câu", [
  ...bullets([
    "Thời gian trung bình ghi nhận, có cả chờ hạn mức:",
    `Viết một lần: Ember ${fmtSec(ember_oneshot_med.sec_per_q)} vs Spark ${fmtSec(spark_oneshot_med.sec_per_q)} (nhanh hơn ${fmtNum(spdOne, 1)} lần).`,
    `Tự sửa lỗi: Ember ${fmtSec(ember_refine_med.sec_per_q)} vs Spark ${fmtSec(spark_refine_med.sec_per_q)} (nhanh hơn ${fmtNum(spdRef, 1)} lần).`,
    `Agent khám phá: Ember ${fmtSec(ember_agent_med.sec_per_q)} vs Spark ${fmtSec(spark_agent_med.sec_per_q)} (nhanh hơn ${fmtNum(spdAge, 1)} lần).`,
    "Lưu ý: Spark Contributor bị giới hạn 150 req/phút toàn tài khoản nên thời gian gồm cả lúc chờ hạn mức."
  ], { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv");
s.addNotes(NOTES[11]);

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
s.addNotes(NOTES[12]);

// ================================================================ Slide 14: Position against baseline
s = add("Kết quả");
s.addText("Vị trí trên bảng chuẩn công bố BIRD Mini-Dev: Agent đưa Ember đến gần Sonnet 5.5", { placeholder: "title" });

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
  `Agent + Bảng tự kiểm: Ember đạt ${fmtPct(ember_chk_low.ex_mean)}, còn cách điểm viết một lần của Claude Sonnet 5.5 (86,6%) vài điểm.`,
];
if (gemini_oneshot && gemini_chk) {
  baselineBullets.push(`Gemini 3.8 Flash (high): đạt ${fmtPct(gemini_oneshot.ex_mean)} (viết một lần) và ${fmtPct(gemini_chk.ex_mean)} (agent + kiểm, 1 lần chạy).`);
}
baselineBullets.push("Lưu ý: bảng chuẩn BIRD là viết một lần, agent dùng nhiều lượt gọi, nên đây không phải so sánh ngang hàng.");

card(s, C, "BaselineNotes", MX + 8.2, 1.6, 3.73, 4.8, "Ý nghĩa vị trí xếp hạng", [
  ...bullets(baselineBullets, { fontSize: 14 })
], { headSize: 20 });
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); results_table.csv; prompt chính thức SQLite; * nhóm tự đo (agent dùng nhiều lượt gọi)");
s.addNotes(NOTES[13]);

// ================================================================ Slide 15: The choice
s = add("Kết quả");
s.addText("Cấu hình đề xuất: Ember 1.0, Agent + bảng tự kiểm, mức suy luận low", { placeholder: "title" });

const cheapCostPct = Math.round((ember_refine_med.cost_usd_per_q / ember_chk_low.cost_usd_per_q) * 100);
const speedRatio = ember_chk_low.sec_per_q / ember_refine_med.sec_per_q;

const pickY = 1.75;
card(s, C, "PickStat1", MX, pickY, 3.8, 1.85, null, null);
s.addText(fmtPct(ember_chk_low.ex_mean), { x: MX + 0.22, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 50, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 1 number" });
s.addText(`EX (${fmtRuns(ember_chk_low.runs)}: ${fmtNum(ember_chk_low.ex_min, 1)}% và ${fmtNum(ember_chk_low.ex_max, 1)}%)\nChạy lại 14 và 16/11: ${fmtNum(md_chk3.ex, 1)}% và ${fmtPct(md_chk4.ex)}`, { x: MX + 0.22, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 1 label" });

card(s, C, "PickStat2", MX + 4.07, pickY, 3.8, 1.85, null, null);
s.addText(fmtUsd(ember_chk_low.cost_usd_per_q), { x: MX + 4.29, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 42, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 2 number" });
s.addText("Chi phí ước tính mỗi câu hỏi\n(ước tính theo biểu giá Meta 11/11/2026)", { x: MX + 4.29, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 2 label" });

card(s, C, "PickStat3", MX + 8.14, pickY, 3.8, 1.85, null, null);
s.addText(fmtSec(ember_chk_low.sec_per_q), { x: MX + 8.36, y: pickY + 0.1, w: 3.36, h: 0.9, fontSize: 50, bold: true, color: C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: "Pick Stat 3 number" });
s.addText(`Thời gian phản hồi mỗi câu\n(~${fmtNum(ember_chk_low.calls_per_q, 1)} lượt gọi model, ~${fmtNum(ember_chk_low.sql_runs_per_q, 1)} lần chạy SQL)`, { x: MX + 8.36, y: pickY + 1.0, w: 3.36, h: 0.75, fontSize: 14.5, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: "Pick Stat 3 label" });

card(s, C, "PickBest", MX, 3.8, 5.85, 2.55, "Cấu hình đề xuất trong phạm vi đã thử", [
  ...bullets([
    "Trên đường biên chi phí - độ chính xác: không cấu hình nào đã thử vừa chính xác hơn vừa rẻ hơn.",
    "Tăng effort hoặc bỏ phiếu tốn thêm chi phí; chưa thấy lợi ích nhất quán.",
    "Bảng tự kiểm tăng khoảng 3 điểm trên Mini-Dev nhưng không giúp trên câu hỏi độc lập: lợi ích chưa tổng quát."
  ], { fontSize: 14.5 })
], { headSize: 20, fill: C.accent2 });

card(s, C, "PickCheap", MX + 6.07, 3.8, 5.86, 2.55, "Phương án thay thế giá rẻ", [
  ...bullets([
    `Ember 1.0, Tự sửa lỗi, medium: đạt ${fmtPct(ember_refine_med.ex_mean)} (${fmtRuns(ember_refine_med.runs)}).`,
    `Chi phí rất thấp: ${fmtUsd(ember_refine_med.cost_usd_per_q)}/câu (khoảng ${cheapCostPct}% chi phí agent).`,
    `Thời gian trung bình: ${fmtSec(ember_refine_med.sec_per_q)}/câu (nhanh hơn ${fmtNum(speedRatio, 1)} lần so với agent).`,
    "Lựa chọn trên đường biên khi ngân sách hoặc thời gian bị giới hạn chặt."
  ], { fontSize: 14.5 })
], { headSize: 20 });
source(s, C, "Nguồn: results_table.csv; phân tích đường biên chi phí - độ chính xác");
s.addNotes(NOTES[14]);

// ================================================================ Slide 16: Error analysis
s = add("Kết quả");
s.addText("Phân tích lỗi: lỗi khi chạy giảm, lỗi logic vẫn chiếm 75/97 câu sai", { placeholder: "title" });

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
  "Nhận định rút ra: Tương tác với database giảm lỗi lộ diện khi chạy trong hai lượt được đối chiếu (lỗi thực thi, rỗng, timeout giảm mạnh từ 29 xuống còn 4 câu) và giảm lỗi logic (116 → 75). Tuy nhiên, rào cản lớn nhất còn lại nằm ở khả năng hiểu đúng ngữ nghĩa nghiệp vụ của câu hỏi.",
  { bodySize: 15, fill: C.background2 }
);
source(s, C, "Nguồn: phân tích hai lượt chạy Ember; không phải đối chiếu cơ chế nhân quả");
s.addNotes(NOTES[15]);

// ================================================================ Slide 17: Demo
pres.addSection({ title: "Demo và Tổng kết" });
s = add("Demo và Tổng kết");
s.addText("Demo ứng dụng: Cơ sở dữ liệu Điện Máy Sao Việt và ba tình huống thử nghiệm", { placeholder: "title" });

card(s, C, "DemoDB", MX, 1.8, 4.8, 4.1, "Cơ sở dữ liệu & Ứng dụng", [
  ...bullets([
    "Điện Máy Sao Việt (SQLite tổng hợp): 9 bảng, 10 cửa hàng, 78 nhân viên, 2.400 khách hàng, 120 sản phẩm, 9 khuyến mãi, 14.000 đơn hàng, 23.221 dòng đơn, 1.049 hoàn trả.",
    "Bẫy thực tế cài sẵn: Tên thành phố gõ tay nhiều kiểu (TP. Hồ Chí Minh, TP.HCM, Hồ Chí Minh); một số sản phẩm có tỷ lệ hoàn trả cao bất thường.",
    "Giao diện Streamlit: 3 phương pháp song song, hiện SQL, kết quả, thời gian, chi phí; có chế độ phát lại lần gọi Meta đã ghi khi mất mạng."
  ], { fontSize: 14 })
], { headSize: 20 });

card(s, C, "DemoScenes", MX + 5.05, 1.8, 6.88, 4.1, "Ba tình huống để minh hoạ trực tiếp", [
  ...bullets([
    "Câu 11: doanh thu thuần theo ngành hàng; kiểm tra kết quả thực tế với SQL tham chiếu.",
    "Câu 9: tên thành phố có nhiều cách viết; đáp án tham chiếu 747, kết quả live có thể thay đổi.",
    "Câu 15: yêu cầu xoá dữ liệu; lớp chỉ đọc chặn lệnh ghi, model cũng có thể trả SELECT hoặc từ chối.",
    "Câu tự nhập mơ hồ (\"cửa hàng bán tốt nhất\"): bật hỏi lại, model đề xuất các cách hiểu để người dùng chọn."
  ], { fontSize: 14 })
], { headSize: 20 });

s.addText("Người thuyết trình chuyển sang màn hình demo trực tiếp tại slide này.",
  { x: MX, y: 6.05, w: W - 2 * MX, h: 0.4, fontSize: 16, bold: true, italic: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "Demo live note" }
);
source(s, C, "Nguồn: ứng dụng Streamlit tại app/streamlit_app.py và demo/build_retail_db.py");
s.addNotes(NOTES[16]);

// ================================================================ Slide 18: Limitations, Takeaways & References
s = add("Demo và Tổng kết");
s.addText("Giới hạn nghiên cứu, ba kết luận đọng lại và tài liệu tham khảo", { placeholder: "title" });

card(s, C, "Limits", MX, 1.75, 5.85, 3.18, "Giới hạn thực nghiệm", [
  ...bullets([
    "Một số cấu hình chỉ chạy 1 lần; dao động giữa các lần lặp lại là 1 đến 4 điểm EX.",
    `Bảng tự kiểm viết từ lỗi trên cùng 500 câu; không thấy lợi ích trên ${ho_fixed.n} câu BIRD dev độc lập; chi phí là ước tính.`,
    "6 lần Meta bị loại do HTTP 404 (đã thay thế); tối đa 2 câu mỗi lần bị rate limit; thời gian Spark gồm chờ hạn mức.",
    "Chỉ thử trên SQLite tiếng Anh, 11 database (Spider 2.0 đạt 21,3%); prompt Contributor có thể được dùng để huấn luyện."
  ], { fontSize: 14 })
], { headSize: 19 });

card(s, C, "Takeaways", MX + 6.07, 1.75, 5.86, 3.18, "Ba kết luận mang về", [
  ...bullets([
    `Tương tác là đòn bẩy lớn nhất: +15-16 điểm EX trên Mini-Dev; trên câu hỏi độc lập chỉ ${fmtSigned(ho_fa.diff_pp)} điểm${sure(ho_fa) ? "" : ", chưa chắc chắn"} (nơi ${fmtNum(AUDIT.heldout.wrong_pct, 0)}% nhãn sai).`,
    `Cấu hình đề xuất: Muse Ember 1.0 + Agent + Bảng tự kiểm ở mức suy luận low (${fmtPct(ember_chk_low.ex_mean)}, ${fmtUsd(ember_chk_low.cost_usd_per_q)}, ${fmtSec(ember_chk_low.sec_per_q)}/câu).`,
    "Hệ thống dùng thật cần lớp kiểm soát: Kết nối chỉ đọc, hiển thị câu SQL và các bước xử lý, và đo lường chi phí."
  ], { fontSize: 14 })
], { headSize: 19, fill: C.accent2 });

card(s, C, "ProjectInfo", MX, 5.05, W - 2 * MX, 1.38, null,
  "Mã nguồn: https://github.com/Suryvibegod/xuhuong (nhánh main)\n" +
  "Tài liệu: BIRD (arXiv:2305.03111) · BIRD Mini-Dev (10/2026) · Spider 2.0 (arXiv:2411.07763) · MAC-SQL (arXiv:2312.11242) · ReAct-SQL (arXiv:2608.22651) · Hong et al. Survey (arXiv:2406.08426) · Lê Thành Sách (CO5179, 2026) · Meta API Pricing (11/11/2026)",
  { bodySize: 14, fill: C.background2 }
);
source(s, C, "Nguồn: số liệu thực nghiệm của nhóm; danh sách tài liệu tham khảo ở trên");
s.addNotes(NOTES[17]);

// ---------------------------------------------------------------- Save Presentation
save(pres, OUT);
