// Shared deck framework for the two CO5179 decks: theme, layouts and small composition helpers.
const pptxgen = require("pptxgenjs");
const path = require("path");
const { applyTheme } = require("./apply_theme.js");
const fs = require("fs");

const THEME = {
  name: "CO5179 Data",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "17272B", lt1: "FFFFFF", dk2: "0B4F5C", lt2: "E8F3F1",
    accent1: "0B7A75", accent2: "F2A541", accent3: "D95D39", accent4: "5B8E7D", accent5: "8AA8A1", accent6: "3D5A80",
    hlink: "0B7A75", folHlink: "5B8E7D",
  },
};
const W = 13.333, H = 7.5, MX = 0.7;

function createDeck(title, footer) {
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = title;
  pres.author = "Nhóm Tuấn và những người bạn";
  pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
  const C = pres.SchemeColor;

  pres.defineSlideMaster({
    title: "TITLE_DARK", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.8, w: W - 2 * MX, h: 1.5, fontSize: 40, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: MX, y: 2.9, w: W - 2 * MX, h: 1.9, fontSize: 20, color: C.background2, valign: "top", align: "center", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "SECTION_DARK", background: { color: C.text2 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 2.6, w: W - 2 * MX, h: 1.5, fontSize: 38, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { placeholder: { options: { name: "body", type: "body", x: MX, y: 4.2, w: W - 2 * MX, h: 1.2, fontSize: 20, color: C.background2, valign: "top", margin: 0 }, text: "" } },
    ],
  });
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: C.background1 },
    objects: [
      { placeholder: { options: { name: "title", type: "title", x: MX, y: 0.45, w: W - 2 * MX, h: 1.05, fontSize: 30, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
      { text: { text: footer, options: { x: MX, y: 7.0, w: 8, h: 0.3, fontSize: 10, color: C.accent5, margin: 0 } } },
    ],
    slideNumber: { x: W - MX - 0.6, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
  });
  return { pres, C };
}

// A tinted rounded card with an optional heading. Returns nothing; draws on the slide.
function card(s, C, name, x, y, w, h, heading, body, o = {}) {
  s.addShape("roundRect", { x, y, w, h, rectRadius: 0.12, fill: { color: o.fill || C.background2 }, line: { color: o.fill || C.background2, width: 0 }, objectName: `${name} card` });
  const pad = 0.22;
  let top = y + pad;
  if (heading) {
    s.addText(heading, { x: x + pad, y: top, w: w - 2 * pad, h: o.headH || 0.5, fontSize: o.headSize || 20, bold: true, color: o.headColor || C.text2, valign: "top", margin: 0, isTextBox: true, objectName: `${name} heading` });
    top += (o.headH || 0.5) + 0.08;
  }
  if (body) {
    s.addText(body, { x: x + pad, y: top, w: w - 2 * pad, h: y + h - pad - top, fontSize: o.bodySize || 16, color: o.bodyColor || C.text1, valign: "top", margin: 0, isTextBox: true, paraSpaceAfter: 6, objectName: `${name} body` });
  }
}

// Numbered circle, the deck's repeated motif.
function badge(s, C, name, x, y, label, o = {}) {
  const d = o.d || 0.55;
  s.addShape("ellipse", { x, y, w: d, h: d, fill: { color: o.fill || C.accent2 }, line: { color: o.fill || C.accent2, width: 0 }, objectName: `${name} badge` });
  s.addText(String(label), { x, y, w: d, h: d, fontSize: o.size || 18, bold: true, color: o.color || C.text1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: `${name} badge label` });
}

function bullets(items, o = {}) {
  return items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, ...o } }));
}

function source(s, C, text) {
  s.addText(text, { x: MX, y: 6.55, w: W - 2 * MX, h: 0.35, fontSize: 11, fontFace: "Calibri", align: "left", valign: "mid", italic: true, color: C.accent4, margin: 0, isTextBox: true, objectName: "Source note" });
}

function arrow(s, C, name, x, y, w) {
  s.addShape("rightArrow", { x, y, w, h: 0.4, fill: { color: C.accent5 }, line: { color: C.accent5, width: 0 }, objectName: `${name} arrow` });
}

const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", titleFontFace: "+mn-lt", legendFontFace: "+mn-lt" };

function notesFor(section) {
  const text = fs.readFileSync(path.join(__dirname,"../video-scripts/kich-ban-video.md"),"utf8");
  const body = text.split("## " + section)[1].split(/\n## Video /)[0];
  const chunks = body.split(/\n### Slide \d+: [^\n]+\n/).slice(1).map(t => t.replace(/\n---\s*$/, "").trim());
  if (chunks.length !== 18) throw new Error("Expected 18 narration blocks for " + section);
  return chunks;
}

async function save(pres, file) {
  fs.mkdirSync(path.dirname(file), {recursive:true});
  await pres.writeFile({ fileName: file });
  await applyTheme(file, THEME);
  console.log("wrote", file);
}

module.exports = { createDeck, card, badge, bullets, source, arrow, save, THEME, W, H, MX, chartText, notesFor };
