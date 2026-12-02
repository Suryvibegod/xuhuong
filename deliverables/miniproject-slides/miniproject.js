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
const sonnet_oneshot = getRow("Claude Sonnet 5.5", "One shot", "high");
const sonnet_refine = getRow("Claude Sonnet 5.5", "Self-repair", "high");
const sonnet_agent = getRow("Claude Sonnet 5.5", "Agent", "high");
const sonnet_chk = getRow("Claude Sonnet 5.5", "Agent + checklist", "high");
// Gemini 4 Hydrogen (xhigh): the four methods are compared on the questions all four runs share
// (experiments/gemini4_summary.json, "common"); slide 14 uses the full 500-question agent + checklist row.
const G4 = JSON.parse(fs.readFileSync(path.join(__dirname, "../../experiments/gemini4_summary.json"), "utf8"));
const g4_agent = getRow("Gemini 4 Hydrogen (xhigh)", "Agent");
const g4_chk = getRow("Gemini 4 Hydrogen (xhigh)", "Agent + checklist");
const g4c = G4.common;
const g4_gain_agent = g4c.ex.agent - g4c.ex.one_shot, g4_gain_chk = g4c.ex.agent_checklist - g4c.ex.one_shot;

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
s.addText("Nhóm Tuấn và những người bạn:\nNguyễn Minh Tuấn (2470574)\nNguyễn Huy Hoàng (2570197)\nLê Đức Hoàng Nam (2570113)", { placeholder: "body", align: "center" });
s.addText("HK261 · Trường Đại học Bách khoa TP.HCM (HCMUT)", { x: MX, y: 6.0, w: W - 2 * MX, h: 0.45, fontSize: 20, color: C.background2, margin: 0, isTextBox: true, objectName: "Term line" });
s.addNotes(NOTES[0]);

// ================================================================ Slide 2: The question and why it matters
// Big number on a tinted card with a one-line label; used on the result slides.
const stat = (name, x, y, w, h, big, label, o = {}) => {
  card(s, C, name, x, y, w, h, null, null, o.fill ? { fill: o.fill } : {});
  s.addText(big, { x: x + 0.22, y: y + 0.12, w: w - 0.44, h: h * 0.55, fontSize: o.size || 48, bold: true, color: o.fill ? C.text2 : C.accent1, valign: "middle", margin: 0, isTextBox: true, objectName: `${name} number` });
  s.addText(label, { x: x + 0.22, y: y + 0.12 + h * 0.55, w: w - 0.44, h: h * 0.45 - 0.24, fontSize: o.labelSize || 17, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: `${name} label` });
};

s = add("Mở đầu");
s.addText("Câu hỏi nghiên cứu", { placeholder: "title" });
card(s, C, "Problem", MX, 1.9, 3.75, 2.9, "Vấn đề",
  "Người cần dữ liệu thường không viết được SQL.\nCâu SQL sai vẫn chạy và vẫn trả về kết quả.",
  { headSize: 24, bodySize: 22, headH: 0.65 }
);
card(s, C, "Question", MX + 4.1, 1.9, 3.75, 2.9, "Câu hỏi",
  "Độ chính xác tăng bao nhiêu?\nTốn thêm bao nhiêu tiền và thời gian?",
  { headSize: 24, bodySize: 22, headH: 0.65 }
);
card(s, C, "Goal", MX + 8.2, 1.9, 3.75, 2.9, "Mục tiêu",
  "Chọn mô hình, phương pháp và mức suy luận cân bằng nhất.",
  { headSize: 24, bodySize: 22, headH: 0.65, fill: C.accent2 }
);
s.addText("Bài giảng AI Trends: Model → AI System có Tool Calling → Agentic AI",
  { x: MX, y: 5.15, w: W - 2 * MX, h: 0.6, fontSize: 18, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Lecture link" }
);
source(s, C, "Nguồn: Lê Thành Sách, bài giảng AI, Generative AI và Agentic AI (CO5179)");
s.addNotes(NOTES[1]);

// ================================================================ Slide 3: Setup at a glance
s = add("Mở đầu");
s.addText("Thiết kế thực nghiệm", { placeholder: "title" });
card(s, C, "Dataset", MX, 1.9, 3.75, 3.6, "Dữ liệu và thước đo", [
  ...bullets([
    "BIRD Mini-Dev, bản 10/2026",
    "500 câu hỏi, 11 database SQLite",
    "Thước đo EX: kết quả trùng đáp án chuẩn"
  ], { fontSize: 21 })
], { headSize: 22, headH: 0.6 });
card(s, C, "PromptSafety", MX + 4.1, 1.9, 3.75, 3.6, "Prompt và kiểm soát", [
  ...bullets([
    "Prompt chính thức, giữ nguyên văn",
    "Mô hình không thấy SQL chuẩn",
    "Kết nối chỉ đọc, chỉ nhận SELECT"
  ], { fontSize: 21 })
], { headSize: 22, headH: 0.6 });
card(s, C, "ModelsScale", MX + 8.2, 1.9, 3.75, 3.6, "Ba mốc mô hình", [
  ...bullets([
    "Giá rẻ: Muse Spark 1.3, Muse Ember 1.0 (Meta)",
    "Tầm trung: Gemini 3.8 Flash",
    "Mạnh: Claude Sonnet 5.5, Gemini 4 Hydrogen",
    "30 lượt Meta, 4 Sonnet, 6 Gemini"
  ], { fontSize: 17 })
], { headSize: 22, headH: 0.6 });
s.addText("Một số cấu hình lặp 2 đến 3 lần, số còn lại mới chạy 1 lần.",
  { x: MX, y: 5.75, w: W - 2 * MX, h: 0.5, fontSize: 17, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Repeat note" }
);
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); Meta Model API (11/11/2026)");
s.addNotes(NOTES[2]);

// ================================================================ Slide 4: Three interaction levels
s = add("Mở đầu");
s.addText("Ba mức tương tác với database", { placeholder: "title" });
const levels = [
  ["Viết một lần", "Đọc prompt, viết SQL ngay.\nKhông truy cập database.", "1 lượt gọi"],
  ["Tự sửa lỗi", "Chạy thử câu SQL.\nLỗi hoặc rỗng thì sửa, tối đa 3 vòng.", "1 đến 4 lượt gọi"],
  ["Agent khám phá", "Tự chạy truy vấn để xem dữ liệu (run_sql), rồi nộp (submit_sql).\nTối đa 12 lượt.", "Nhiều lượt gọi"],
];
levels.forEach(([h, b, cost], i) => {
  const x = MX + i * 4.07;
  card(s, C, `Level ${i + 1}`, x, 1.75, 3.8, 3.2, h, b, { headSize: 24, bodySize: 21, headH: 0.6, fill: i === 2 ? C.accent2 : undefined });
  s.addText(cost, { x: x + 0.22, y: 4.42, w: 3.36, h: 0.4, fontSize: 17, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: `Level ${i + 1} cost` });
  if (i < 2) arrow(s, C, `Level ${i + 1}`, x + 3.82, 3.15, 0.23);
});
s.addText("Ba mức dùng cùng một prompt, chỉ khác quyền truy cập database.",
  { x: MX, y: 5.08, w: W - 2 * MX, h: 0.4, fontSize: 17, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Level trade-off note" }
);
// Ask-back step: shared by all three levels, demo only (not part of the Mini-Dev measurement).
s.addShape("roundRect", { x: MX, y: 5.58, w: W - 2 * MX, h: 0.82, rectRadius: 0.12, fill: { color: C.background1 },
  line: { color: C.accent1, width: 1.5, dashType: "dash" }, objectName: "Ask-back card" });
s.addText([
  { text: "+ Bước thêm, dùng chung cho cả ba mức: ", options: { bold: true, color: C.accent1 } },
  { text: "câu hỏi mơ hồ thì model hỏi lại người dùng trước khi viết SQL. Chỉ có trong demo, không đo trên Mini-Dev.", options: { color: C.text1 } },
], { x: MX + 0.25, y: 5.58, w: W - 2 * MX - 0.5, h: 0.82, fontSize: 17, valign: "middle", margin: 0, isTextBox: true, objectName: "Ask-back text" });
source(s, C, "Nguồn: Wang và cộng sự (MAC-SQL, 2025); Lei và cộng sự (Spider 2.0, 2025)");
s.addNotes(NOTES[3]);

// ================================================================ Slide 5: Two improvements
s = add("Mở đầu");
s.addText("Hai cải tiến thử thêm cho agent", { placeholder: "title" });
card(s, C, "ChecklistCard", MX, 1.9, 6.8, 3.9, "Bảng tự kiểm: 5 mục cần rà trước khi nộp", [
  ...bullets([
    "Đủ điều kiện, không tự thêm bộ lọc",
    "Tính từ cột gốc",
    "Xem dữ liệu thật: kiểu, đơn vị, NULL",
    "Không nhân đôi dòng khi JOIN",
    "Đúng khuôn dạng đầu ra"
  ], { fontSize: 22 })
], { headSize: 22, headH: 0.6 });
card(s, C, "VotingCard", MX + 7.05, 1.9, 4.88, 3.9, "Bỏ phiếu ba lần", [
  ...bullets([
    "Giải 3 lần độc lập",
    "Lấy kết quả đa số đồng ý",
    "Chi phí và thời gian gấp 3"
  ], { fontSize: 22 })
], { headSize: 22, headH: 0.6 });
source(s, C, "Nguồn: kỹ thuật tự kiểm trước khi nộp và self-consistency voting");
s.addNotes(NOTES[4]);

// ================================================================ Slide 6: Section divider (SECTION_DARK)
pres.addSection({ title: "Kết quả" });
s = add("Kết quả", "SECTION_DARK");
s.addText("Kết quả thực nghiệm", { placeholder: "title" });
s.addText("Độ chính xác thực thi (EX), chi phí và thời gian trên 500 câu hỏi BIRD Mini-Dev", { placeholder: "body" });
s.addNotes(NOTES[5]);

// ================================================================ Slide 7: Interaction is the main lever
s = add("Kết quả");
s.addText("Độ chính xác theo mức tương tác", { placeholder: "title" });
const chartLevels = ["Viết một lần", "Tự sửa lỗi", "Agent khám phá"];
const sparkInterVals = [spark_oneshot_med.ex_mean, spark_refine_med.ex_mean, spark_agent_med.ex_mean];
const emberInterVals = [ember_oneshot_med.ex_mean, ember_refine_med.ex_mean, ember_agent_med.ex_mean];
const sonnetInterVals = [sonnet_oneshot, sonnet_refine, sonnet_agent].map(r => (r ? r.ex_mean : 0));
const interSeries = [
  { name: "Muse Spark 1.3 (medium)", labels: chartLevels, values: sparkInterVals },
  { name: "Muse Ember 1.0 (medium)", labels: chartLevels, values: emberInterVals },
];
if (sonnet_oneshot && sonnet_refine && sonnet_agent) {
  interSeries.push({ name: "Claude Sonnet 5.5 (high)", labels: chartLevels, values: sonnetInterVals });
}
interSeries.push({ name: "Gemini 4 Hydrogen (xhigh)", labels: chartLevels, values: [g4c.ex.one_shot, g4c.ex.self_repair, g4c.ex.agent] });

s.addChart(pres.charts.BAR, interSeries, {
  x: MX, y: 1.7, w: 7.6, h: 4.7, barDir: "col", chartColors: [T.accent4, T.accent1, T.accent2, T.accent6],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
  valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: true, legendPos: "t", legendFontSize: 13,
  showTitle: true, title: "EX (%) theo mức tương tác", titleFontSize: 14, titleColor: T.dk1,
  barGapWidthPct: 60, ...axis, objectName: "Interaction lever chart"
});

stat("InteractionGain", MX + 7.9, 1.9, 4.03, 2.0, "+15 đến 16", "điểm EX với hai mô hình Meta, từ viết một lần sang agent", { size: 40 });
card(s, C, "InteractionNotes", MX + 7.9, 4.1, 4.03, 2.3, null, [
  ...bullets([
    `Ember: ${fmtNum(ember_oneshot_med.ex_mean)} → ${fmtNum(ember_refine_med.ex_mean)} → ${fmtPct(ember_agent_med.ex_mean)}`,
    `Spark: ${fmtNum(spark_oneshot_med.ex_mean)} → ${fmtNum(spark_refine_med.ex_mean)} → ${fmtPct(spark_agent_med.ex_mean)}`,
    ...(sonnet_oneshot && sonnet_refine && sonnet_agent
      ? [`Sonnet 5.5: ${fmtNum(sonnet_oneshot.ex_mean)} → ${fmtNum(sonnet_refine.ex_mean)} → ${fmtPct(sonnet_agent.ex_mean)}`] : []),
    `Gemini 4 Hydrogen: ${fmtNum(g4c.ex.one_shot)} → ${fmtNum(g4c.ex.self_repair)} → ${fmtPct(g4c.ex.agent)}`,
  ], { fontSize: 15.5 }),
  { text: `\nEmber ${ember_oneshot_med.runs} lần chạy mỗi mức; Spark ${spark_oneshot_med.runs}, ${spark_refine_med.runs}, ${spark_agent_med.runs} lần; Sonnet, Gemini 1 lần; Gemini 4 Hydrogen so trên ${g4c.n} câu chung.`, options: { fontSize: 11, color: C.accent4 } }
]);
source(s, C, "Nguồn: results_table.csv, gemini4_summary.json; Meta ở mức medium, Sonnet high, Gemini 4 Hydrogen xhigh; BIRD Mini-Dev");
s.addNotes(NOTES[6]);

// ================================================================ Slide 8: Reasoning effort barely matters
s = add("Kết quả");
s.addText("Độ chính xác và chi phí theo mức suy luận", { placeholder: "title" });

const sparkOneshotDiff = spark_oneshot_high.ex_mean - spark_oneshot_low.ex_mean;
const emberOneshotDiff = ember_oneshot_high.ex_mean - ember_oneshot_low.ex_mean;
const agentCostPct = Math.round(((ember_agent_max.cost_usd_per_q - ember_agent_med.cost_usd_per_q) / ember_agent_med.cost_usd_per_q) * 100);
const hi = { fill: { color: C.accent2 } };
const costRange = (a, b) => `${fmtNum(a.cost_usd_per_q, 4)} → ${fmtNum(b.cost_usd_per_q, 4)}`;

const effortRows = [
  [headCell("EX theo mức suy luận"), headCell("low"), headCell("medium"), headCell("high"), headCell("max"), headCell("USD / câu")],
  [bodyCell("Spark · viết một lần", { align: "left" }), bodyCell(fmtPct(spark_oneshot_low.ex_mean)), bodyCell(fmtPct(spark_oneshot_med.ex_mean)), bodyCell(fmtPct(spark_oneshot_high.ex_mean)), bodyCell("–"), bodyCell(costRange(spark_oneshot_low, spark_oneshot_high))],
  [bodyCell("Ember · viết một lần", { align: "left" }), bodyCell(fmtPct(ember_oneshot_low.ex_mean)), bodyCell(fmtPct(ember_oneshot_med.ex_mean)), bodyCell(fmtPct(ember_oneshot_high.ex_mean)), bodyCell("–"), bodyCell(costRange(ember_oneshot_low, ember_oneshot_high))],
  [bodyCell("Ember · agent khám phá", { align: "left", bold: true, ...hi }), bodyCell("–", hi), bodyCell(fmtPct(ember_agent_med.ex_mean), { bold: true, ...hi }), bodyCell(fmtPct(ember_agent_high.ex_mean), { bold: true, ...hi }), bodyCell(fmtPct(ember_agent_max.ex_mean), { bold: true, ...hi }), bodyCell(costRange(ember_agent_med, ember_agent_max), hi)],
];

s.addTable(effortRows, {
  x: MX, y: 1.9, w: W - 2 * MX, colW: [3.5, 1.45, 1.6, 1.45, 1.45, 2.48], rowH: 0.62, fontSize: 18,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Effort table"
});

stat("EffortOneShot", MX, 4.65, 5.85, 1.7, `+${fmtNum(sparkOneshotDiff, 1)} và +${fmtNum(emberOneshotDiff, 1)} điểm`, "Viết một lần, low → high (Spark và Ember)", { size: 32 });
stat("EffortAgent", MX + 6.07, 4.65, 5.86, 1.7, `Chi phí +${agentCostPct}%`, "Agent, medium → max: chưa thấy cải thiện", { size: 32, fill: C.accent2 });
source(s, C, "Nguồn: results_table.csv; mỗi ô 1 đến 3 lần chạy (chi tiết trong báo cáo, Bảng 1)");
s.addNotes(NOTES[7]);

// ================================================================ Slide 9: How self-repair helps
s = add("Kết quả");
s.addText("Hiệu quả của cơ chế tự sửa lỗi", { placeholder: "title" });

stat("Stat1", MX, 1.9, 3.8, 2.2, "+4,4 điểm", `Ember: 66,7% → ${fmtPct(ember_refine_med.ex_mean)} (${fmtRuns(ember_refine_med.runs)})`, { size: 44 });
stat("Stat2", MX + 4.07, 1.9, 3.8, 2.2, "22 / 26", "câu lỗi được sửa đúng mỗi lượt (Ember)", { size: 52 });
stat("Stat3", MX + 8.14, 1.9, 3.8, 2.2, "17 / 23", `ở Spark (${fmtRuns(spark_refine_med.runs)})`, { size: 52 });

card(s, C, "RepairMechanism", MX, 4.35, 5.85, 1.9, "Cách làm",
  "Chạy thử; lỗi hoặc rỗng thì đưa thông báo cho mô hình sửa.",
  { headSize: 22, bodySize: 21, headH: 0.55 }
);
card(s, C, "RepairCost", MX + 6.07, 4.35, 5.86, 1.9, "Gần như không tốn thêm",
  `${fmtNum(ember_refine_med.calls_per_q, 2)} lượt gọi · ${fmtUsd(ember_refine_med.cost_usd_per_q)} · ${fmtSec(ember_refine_med.sec_per_q)} mỗi câu`,
  { headSize: 22, bodySize: 21, headH: 0.55, fill: C.accent2 }
);
source(s, C, "Nguồn: results_table.csv; so câu trả lời đầu với kết quả cuối trong cùng lượt chạy");
s.addNotes(NOTES[8]);

// ================================================================ Slide 10: Checklist adds 3 points on Mini-Dev only
s = add("Kết quả");
s.addText("Bảng tự kiểm trên Mini-Dev và trên bộ câu hỏi độc lập", { placeholder: "title" });

const emberChkGain = ember_chk_med.ex_mean - ember_agent_med.ex_mean;

card(s, C, "ChecklistEmber", MX, 1.9, 5.85, 3.5, "500 câu Mini-Dev", [
  ...bullets([
    `Medium: ${fmtPct(ember_agent_med.ex_mean)} → ${fmtPct(ember_chk_med.ex_mean)}`,
    `Low, chạy lại: ${listEx(md_agent, md_agent2)} → ${listEx(md_chk3, md_chk4)}`,
    `Khoảng ${fmtSigned(md_ac.diff_pp)} điểm`,
    "Bảng được viết sau khi xem lỗi trên chính bộ này"
  ], { fontSize: 21 })
], { headSize: 22, headH: 0.6 });

card(s, C, "ChecklistHeldout", MX + 6.07, 1.9, 5.86, 3.5, `${ho_fixed.n} câu BIRD dev độc lập`, [
  ...bullets([
    `Bảng tự kiểm: ${fmtSigned(ho_ac.diff_pp)} điểm, không giúp`,
    `Agent so với viết một lần: ${fmtSigned(ho_fa.diff_pp)} điểm${sure(ho_fa) ? "" : ", chưa chắc chắn"}`,
    `SQL chuẩn bị đánh giá sai: ${fmtNum(AUDIT.heldout.wrong_pct, 0)}% (Mini-Dev: ${fmtNum(AUDIT.minidev.wrong_pct, 0)}%)`
  ], { fontSize: 21 })
], { headSize: 22, headH: 0.6, fill: C.accent2 });
s.addText(`KTC 95%: bảng tự kiểm ${fmtSigned(ho_ac.ci95_pp[0])} đến ${fmtSigned(ho_ac.ci95_pp[1])}; agent ${fmtSigned(ho_fa.ci95_pp[0])} đến ${fmtSigned(ho_fa.ci95_pp[1])}. Ember, mức low, 2 lượt mỗi cấu hình.`,
  { x: MX, y: 5.6, w: W - 2 * MX, h: 0.5, fontSize: 15, italic: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Held-out interval note" }
);
source(s, C, "Nguồn: results_table.csv; heldout/results.json; heldout/audit/summary.json");
s.addNotes(NOTES[9]);

// ================================================================ Slide 11: Voting costs 3x for no gain
s = add("Kết quả");
s.addText("Chi phí và độ chính xác khi bỏ phiếu ba lần", { placeholder: "title" });

const voteCostRatio = ember_vote_med.cost_usd_per_q / ember_chk_low.cost_usd_per_q;
const voteTimeRatio = ember_vote_med.sec_per_q / ember_chk_low.sec_per_q;
const vhi = { fill: { color: C.accent2 }, bold: true };

const voteRows = [
  [headCell("Ember, agent + bảng tự kiểm"), headCell("EX"), headCell("USD / câu"), headCell("Thời gian")],
  [bodyCell(`low (${fmtRuns(ember_chk_low.runs)})`, { align: "left" }), bodyCell(fmtPct(ember_chk_low.ex_mean)), bodyCell(fmtNum(ember_chk_low.cost_usd_per_q, 4)), bodyCell(fmtSec(ember_chk_low.sec_per_q))],
  [bodyCell(`medium (${fmtRuns(ember_chk_med.runs)})`, { align: "left" }), bodyCell(fmtPct(ember_chk_med.ex_mean)), bodyCell(fmtNum(ember_chk_med.cost_usd_per_q, 4)), bodyCell(fmtSec(ember_chk_med.sec_per_q))],
  [bodyCell(`medium, bỏ phiếu 3 lần (${fmtRuns(ember_vote_med.runs)})`, { align: "left", ...vhi }), bodyCell(fmtPct(ember_vote_med.ex_mean), vhi), bodyCell(fmtNum(ember_vote_med.cost_usd_per_q, 4), vhi), bodyCell(fmtSec(ember_vote_med.sec_per_q), vhi)],
];

s.addTable(voteRows, {
  x: MX, y: 1.9, w: W - 2 * MX, colW: [5.6, 2.0, 2.2, 2.13], rowH: 0.6, fontSize: 18,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Voting table"
});

stat("VoteCost", MX, 4.6, 3.8, 1.75, `× ${fmtNum(voteCostRatio, 1)}`, "chi phí", { size: 40 });
stat("VoteTime", MX + 4.07, 4.6, 3.8, 1.75, `× ${fmtNum(voteTimeRatio, 1)}`, "thời gian", { size: 40 });
stat("VoteAgree", MX + 8.14, 4.6, 3.8, 1.75, "387 / 500", "câu cả ba lượt đã đồng ý", { size: 40, fill: C.accent2 });
source(s, C, "Nguồn: results_table.csv; so với cấu hình low không bỏ phiếu");
s.addNotes(NOTES[10]);

// ================================================================ Slide 12: Spark vs Ember
s = add("Kết quả");
s.addText("So sánh Ember và Spark ở mức medium", { placeholder: "title" });

const pair = (a, b) => `${a}  ·  ${b}`;
const cmpRow = (label, e, p, o = {}) => [
  bodyCell(label, { align: "left", ...o }),
  bodyCell(pair(fmtPct(e.ex_mean), fmtPct(p.ex_mean)), o),
  bodyCell(pair(fmtNum(e.cost_usd_per_q, 4), fmtNum(p.cost_usd_per_q, 4)), o),
  bodyCell(pair(fmtSec(e.sec_per_q), fmtSec(p.sec_per_q)), o),
];
const cmpRows = [
  [headCell("Ember  ·  Spark"), headCell("EX"), headCell("USD / câu"), headCell("Thời gian / câu")],
  cmpRow("Viết một lần", ember_oneshot_med, spark_oneshot_med),
  cmpRow("Tự sửa lỗi", ember_refine_med, spark_refine_med),
  cmpRow("Agent khám phá", ember_agent_med, spark_agent_med, { bold: true, fill: { color: C.accent2 } }),
];
s.addTable(cmpRows, {
  x: MX, y: 1.9, w: W - 2 * MX, colW: [3.2, 2.9, 3.1, 2.73], rowH: 0.62, fontSize: 18,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Model comparison table"
});

card(s, C, "CompReading", MX, 4.65, 5.85, 1.7, "Ember",
  "Chính xác hơn 4 đến 6 điểm, đắt hơn một chút.",
  { headSize: 22, bodySize: 19, headH: 0.55 }
);
card(s, C, "CompCaveat", MX + 6.07, 4.65, 5.86, 1.7, "Thời gian của Spark",
  "Gồm cả chờ hạn mức 150 yêu cầu/phút của gói Contributor.",
  { headSize: 22, bodySize: 19, headH: 0.55 }
);
source(s, C, "Nguồn: results_table.csv; Ember 3 lần chạy mỗi phương pháp; Spark 3, 1, 1 lần");
s.addNotes(NOTES[11]);

// ================================================================ Slide 13: Three model tiers
s = add("Kết quả");
s.addText("Ba mốc mô hình: tương tác thêm bao nhiêu điểm?", { placeholder: "title" });
const gainTxt = (...ds) => ds.filter(d => typeof d === "number").map(d => "+" + fmtNum(d, 1)).join(" / ") || "–";
const exCell = (r) => (r ? fmtNum(r.ex_mean) : "–");
const tierHead = ["Mốc", "Mô hình", "Viết một lần", "Agent", "Agent + kiểm", "Tăng (điểm)"].map(headCell);
const tierRows = [
  ["Giá rẻ", "Muse Spark 1.3 (medium)", exCell(spark_oneshot_med), exCell(spark_agent_med), "–",
    gainTxt(spark_agent_med.ex_mean - spark_oneshot_med.ex_mean)],
  ["Giá rẻ", "Muse Ember 1.0 (medium)", exCell(ember_oneshot_med), exCell(ember_agent_med), exCell(ember_chk_med),
    gainTxt(ember_agent_med.ex_mean - ember_oneshot_med.ex_mean, ember_chk_med.ex_mean - ember_oneshot_med.ex_mean)],
  ["Tầm trung", "Gemini 3.8 Flash (high)", exCell(gemini_oneshot), "–", exCell(gemini_chk),
    gainTxt(gemini_chk.ex_mean - gemini_oneshot.ex_mean)],
  ["Mạnh", "Claude Sonnet 5.5 (high)", exCell(sonnet_oneshot), exCell(sonnet_agent), exCell(sonnet_chk),
    gainTxt(sonnet_agent.ex_mean - sonnet_oneshot.ex_mean, sonnet_chk.ex_mean - sonnet_oneshot.ex_mean)],
  ["Mạnh", "Gemini 4 Hydrogen (xhigh)*", fmtNum(g4c.ex.one_shot), fmtNum(g4c.ex.agent), fmtNum(g4c.ex.agent_checklist),
    gainTxt(g4_gain_agent, g4_gain_chk)],
];
const tierFill = { "Giá rẻ": undefined, "Tầm trung": C.background2, "Mạnh": C.accent2 };
s.addTable([tierHead, ...tierRows.map(r => r.map((t, i) => bodyCell(t, {
  align: i < 2 ? "left" : "center", bold: i === 5, ...(tierFill[r[0]] ? { fill: { color: tierFill[r[0]] } } : {})
})))], {
  x: MX, y: 1.75, w: W - 2 * MX, colW: [1.55, 3.6, 1.75, 1.45, 1.85, 1.73], rowH: 0.56, fontSize: 17,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Model tier table"
});
s.addText("Mô hình càng mạnh, tương tác càng ít thêm điểm: khoảng +16 ở mốc giá rẻ, +7 ở mốc tầm trung, +1,4 đến 3,0 ở mốc mạnh.",
  { x: MX, y: 5.3, w: W - 2 * MX, h: 0.7, fontSize: 18, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Tier insight" }
);
s.addText(`* Gemini 4 Hydrogen: bốn phương pháp so trên cùng ${g4c.n} câu chung (McNemar p = ${fmtP(g4c.mcnemar_p_from_one_shot.agent)} và ${fmtP(g4c.mcnemar_p_from_one_shot.agent_checklist)}). Gemini chạy qua gateway thuê bao nên không quy ra chi phí.`,
  { x: MX, y: 6.0, w: W - 2 * MX, h: 0.5, fontSize: 11.5, italic: true, color: C.accent4, margin: 0, isTextBox: true, objectName: "Tier footnote" }
);
source(s, C, "Nguồn: results_table.csv; gemini4_summary.json; 500 câu BIRD Mini-Dev; Meta medium, Sonnet high, Gemini mức có sẵn");
s.addNotes(NOTES[12]);

// ================================================================ Slide 14: Position against baseline
s = add("Kết quả");
s.addText("So với bảng điểm BIRD Mini-Dev đã công bố", { placeholder: "title" });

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
  { label: "Claude Sonnet 5.5 (công bố)", score: 86.6, isGroup: false },
  { label: "GPT-6.1 Sol", score: 88.0, isGroup: false },
  { label: "Claude Opus 5.5", score: 90.0, isGroup: false },
];

if (gemini_oneshot) {
  chartEntries.push({ label: "Gemini 3.8 Flash (Viết một lần)*", score: gemini_oneshot.ex_mean, isGroup: true });
}
if (gemini_chk) {
  chartEntries.push({ label: "Gemini 3.8 Flash (Agent + kiểm)*", score: gemini_chk.ex_mean, isGroup: true });
}
if (sonnet_oneshot) {
  chartEntries.push({ label: "Claude Sonnet 5.5 (Viết 1 lần, high)*", score: sonnet_oneshot.ex_mean, isGroup: true });
}
if (sonnet_refine) {
  chartEntries.push({ label: "Claude Sonnet 5.5 (Tự sửa lỗi, high)*", score: sonnet_refine.ex_mean, isGroup: true });
}
if (sonnet_chk) {
  chartEntries.push({ label: "Claude Sonnet 5.5 (Agent + kiểm)*", score: sonnet_chk.ex_mean, isGroup: true });
}
chartEntries.push({ label: "Gemini 4 Hydrogen (Agent + kiểm)*", score: g4_chk.ex_mean, isGroup: true });

chartEntries.sort((a, b) => a.score - b.score);

const baseLabels = chartEntries.map(e => e.label);
const pubVals = chartEntries.map(e => e.isGroup ? null : e.score);
const groupVals = chartEntries.map(e => e.isGroup ? e.score : null);

s.addChart(pres.charts.BAR, [
  { name: "Công bố chuẩn (Viết một lần)", labels: baseLabels, values: pubVals },
  { name: "Kết quả nhóm tự đo", labels: baseLabels, values: groupVals },
], {
  x: MX, y: 1.55, w: 7.9, h: 4.9, barDir: "bar", barOverlapPct: 100, barGapWidthPct: 32,
  chartColors: [T.accent1, T.accent2],
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0",
  valAxisMinVal: 0, valAxisMaxVal: 100,
  showLegend: true, legendPos: "t", legendFontSize: 12,
  showTitle: true, title: "BIRD Mini-Dev (SQLite), prompt cố định: EX (%)", titleFontSize: 13, titleColor: T.dk1,
  ...axis, catAxisLabelFontSize: 10.5, dataLabelFontSize: 10.5, objectName: "Published baseline chart"
});

card(s, C, "BaselineNotes", MX + 8.2, 1.7, 3.73, 4.7, "Nhận xét", [
  ...bullets([
    `Ember Agent + kiểm (${fmtPct(ember_chk_low.ex_mean)}) tiến sát nhóm đầu bảng với chi phí rất thấp`,
    `Mốc mạnh: Sonnet 5.5 ${fmtPct(sonnet_chk.ex_mean)} và Gemini 4 Hydrogen ${fmtPct(g4_chk.ex_mean)} với Agent + kiểm`,
    "Agent nhiều lượt gọi, bảng công bố một lượt nên không so ngang hàng"
  ], { fontSize: 16.5 })
], { headSize: 22, headH: 0.6 });
source(s, C, "Nguồn: BIRD Mini-Dev (10/2026); results_table.csv; * nhóm tự đo");
s.addNotes(NOTES[13]);

// ================================================================ Slide 15: The choice
s = add("Kết quả");
s.addText("Cấu hình đề xuất: Ember 1.0, agent + bảng tự kiểm, mức low", { placeholder: "title" });

stat("PickStat1", MX, 1.9, 3.8, 2.1, fmtPct(ember_chk_low.ex_mean), `EX, ${fmtRuns(ember_chk_low.runs)}; chạy lại: ${fmtNum(md_chk3.ex, 1)}% và ${fmtPct(md_chk4.ex)}`, { size: 50, labelSize: 16 });
stat("PickStat2", MX + 4.07, 1.9, 3.8, 2.1, fmtUsd(ember_chk_low.cost_usd_per_q), "rẻ hơn ~7 lần so với Sonnet tự sửa lỗi", { size: 40, labelSize: 16 });
stat("PickStat3", MX + 8.14, 1.9, 3.8, 2.1, fmtSec(ember_chk_low.sec_per_q), `mỗi câu, khoảng ${fmtNum(ember_chk_low.calls_per_q, 1)} lượt gọi`, { size: 50, labelSize: 16 });

card(s, C, "PickBest", MX, 4.2, 5.85, 2.2, "Lý do chọn (cân bằng chi phí)", [
  ...bullets([
    "Tốt nhất trong phân khúc giá rẻ trên đường biên Pareto",
    "Lợi ích lặp lại được là của agent, không phải bảng tự kiểm"
  ], { fontSize: 17 })
], { headSize: 21, headH: 0.55, fill: C.accent2 });

card(s, C, "PickCheap", MX + 6.07, 4.2, 5.86, 2.2, "Hai phương án thay thế theo ngân sách", [
  ...bullets([
    `Tiết kiệm nhất: Ember tự sửa lỗi (${fmtPct(ember_refine_med.ex_mean)} · ${fmtUsd(ember_refine_med.cost_usd_per_q)} · ${fmtSec(ember_refine_med.sec_per_q)})`,
    `Ngân sách cao: Sonnet 5.5 tự sửa lỗi (${fmtPct(sonnet_refine.ex_mean)} · ${fmtUsd(sonnet_refine.cost_usd_per_q)} · ${fmtSec(sonnet_refine.sec_per_q)})`
  ], { fontSize: 16 })
], { headSize: 21, headH: 0.55 });
source(s, C, "Nguồn: results_table.csv; heldout/results.json; bảng giá Meta (11/11) và Anthropic (1/12/2026)");
s.addNotes(NOTES[14]);

// ================================================================ Slide 16: Error analysis
s = add("Kết quả");
s.addText("Phân tích lỗi của Ember", { placeholder: "title" });

const ehi = { fill: { color: C.accent2 }, bold: true };
const errRows = [
  [headCell("Nhóm lỗi (Ember, 500 câu)"), headCell("Viết một lần"), headCell("Agent")],
  [bodyCell("Sai logic hoặc hiểu sai câu hỏi", { align: "left", ...ehi }), bodyCell("116", ehi), bodyCell("75", ehi)],
  [bodyCell("Phát hiện được khi chạy: lỗi thực thi, kết quả rỗng, quá thời gian", { align: "left" }), bodyCell("29"), bodyCell("4")],
  [bodyCell("Thừa hoặc thiếu dòng, cột", { align: "left" }), bodyCell("20"), bodyCell("5")],
  [bodyCell("Lệch chữ số cuối hoặc lệch 1 đến 2 đơn vị", { align: "left" }), bodyCell("12"), bodyCell("13")],
  [bodyCell("Tổng số câu sai", { align: "left", bold: true }), bodyCell("177", { bold: true }), bodyCell("97", { bold: true })],
];
s.addTable(errRows, {
  x: MX, y: 1.9, w: W - 2 * MX, colW: [7.2, 2.4, 2.33], rowH: 0.58, fontSize: 18,
  border: { type: "solid", color: "C9D6D3", pt: 0.75 }, objectName: "Error table"
});
s.addText("Agent giảm mạnh lỗi phát hiện được khi chạy; phần lớn lỗi còn lại là hiểu sai câu hỏi.",
  { x: MX, y: 5.65, w: W - 2 * MX, h: 0.55, fontSize: 19, bold: true, color: C.text2, margin: 0, isTextBox: true, objectName: "Error insight" }
);
source(s, C, "Nguồn: phân loại tự động một lượt viết một lần và một lượt agent của Ember");
s.addNotes(NOTES[15]);

// ================================================================ Slide 17: Demo
pres.addSection({ title: "Demo và Tổng kết" });
s = add("Demo và Tổng kết");
s.addText("Demo trên database bán lẻ Điện Máy Sao Việt", { placeholder: "title" });

card(s, C, "DemoDB", MX, 1.9, 4.8, 3.7, "Database giả lập", [
  ...bullets([
    "9 bảng",
    "2.400 khách hàng, 14.000 đơn hàng",
    "Tên thành phố được nhập theo nhiều cách viết"
  ], { fontSize: 22 })
], { headSize: 22, headH: 0.6 });

card(s, C, "DemoScenes", MX + 5.05, 1.9, 6.88, 3.7, "Năm tình huống", [
  ...bullets([
    "Câu 11: doanh thu thuần theo ngành hàng",
    "Câu 9: khách hàng ở TP.HCM (đáp án 747)",
    "Câu 9 với Claude Sonnet 5.5: mốc mạnh so với Ember",
    "Câu 15: yêu cầu xoá dữ liệu, lớp chỉ đọc chặn",
    "Câu mơ hồ: mô hình hỏi lại trước khi viết SQL"
  ], { fontSize: 20 })
], { headSize: 22, headH: 0.6, fill: C.accent2 });

s.addText("Chuyển sang màn hình demo",
  { x: MX, y: 5.85, w: W - 2 * MX, h: 0.45, fontSize: 18, bold: true, italic: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "Demo live note" }
);
source(s, C, "Nguồn: app/streamlit_app.py; demo/build_retail_db.py");
s.addNotes(NOTES[16]);

// ================================================================ Slide 18: Limitations, Takeaways & References
s = add("Demo và Tổng kết");
s.addText("Giới hạn và kết luận", { placeholder: "title" });

card(s, C, "Limits", MX, 1.75, 5.85, 3.35, "Giới hạn", [
  ...bullets([
    "Một số cấu hình mới chạy 1 lần; lặp lại lệch 1 đến 4 điểm",
    "Chi phí là ước tính",
    "Chỉ SQLite, câu hỏi tiếng Anh, 11 database",
    `Bộ độc lập: agent ${fmtSigned(ho_fa.diff_pp)} điểm${sure(ho_fa) ? "" : ", chưa chắc chắn"}; bảng tự kiểm không giúp`
  ], { fontSize: 17 })
], { headSize: 22, headH: 0.55 });

card(s, C, "Takeaways", MX + 6.07, 1.75, 5.86, 3.35, "Kết luận", [
  ...bullets([
    "Tương tác thêm +15 đến 16 điểm ở mốc giá rẻ, +7 ở tầm trung, chỉ +1,4 đến 3,0 ở mốc mạnh (Sonnet 5.5, Gemini 4 Hydrogen)",
    `Đề xuất cân bằng: Ember 1.0 Agent + kiểm, low (${fmtPct(ember_chk_low.ex_mean)} · ${fmtUsd(ember_chk_low.cost_usd_per_q)})`,
    "Triển khai thật cần kết nối chỉ đọc, hiển thị SQL và theo dõi chi phí"
  ], { fontSize: 16.5 })
], { headSize: 22, headH: 0.55, fill: C.accent2 });

card(s, C, "ProjectInfo", MX, 5.25, W - 2 * MX, 1.2, null,
  "Mã nguồn: github.com/Suryvibegod/xuhuong\n" +
  "Tài liệu: BIRD (arXiv:2305.03111) · BIRD Mini-Dev (10/2026) · Spider 2.0 (arXiv:2411.07763) · MAC-SQL (arXiv:2312.11242) · ReAct-SQL (arXiv:2608.22651) · Hong và cộng sự (arXiv:2406.08426) · Lê Thành Sách (CO5179, 2026) · Meta Pricing (11/11/2026) · Anthropic Pricing (1/12/2026)",
  { bodySize: 12.5, fill: C.background2 }
);
source(s, C, "Nguồn: số liệu thực nghiệm của nhóm");
s.addNotes(NOTES[17]);

// ---------------------------------------------------------------- Save Presentation
save(pres, OUT);
