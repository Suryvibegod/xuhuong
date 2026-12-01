# -*- coding: utf-8 -*-
"""
build_report.py
Tự động sinh toàn bộ biểu đồ, bảng biểu và báo cáo bài tập lớn môn CO5179.
Đầu ra:
  - figures/fig1_accuracy_by_method.png (.svg)
  - figures/fig3_accuracy_vs_cost.png (.svg)
  - figures/fig2_effort.png (.svg)
  - CO5179-miniproject-report.docx
  - CO5179-miniproject-report.pdf (nếu có Microsoft Word)
"""

from __future__ import annotations

import csv
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

# Thư mục hiện tại và các đường dẫn dữ liệu nguồn
REPORT_DIR = Path(__file__).resolve().parent
FIGURES_DIR = REPORT_DIR / "figures"
DATA_DIR = REPORT_DIR.parents[1] / "experiments"
CSV_PATH = DATA_DIR / "results_table.csv"
JSON_PATH = DATA_DIR / "summary.json"
HELDOUT_PATH = REPORT_DIR.parents[1] / "heldout" / "results.json"

# Nạp module orx_figstyle từ thư mục figures
sys.path.insert(0, str(FIGURES_DIR))
import orx_figstyle as ofs
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.lines import Line2D

import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


# ==============================================================================
# 1. HÀM ĐỊNH DẠNG SỐ VÀ TIỆN ÍCH DỮ LIỆU
# ==============================================================================

def fmt_comma(val: float | int | str, decimals: int = 1) -> str:
    """Định dạng số theo quy chuẩn tiếng Việt với dấu phẩy thập phân."""
    if val is None or val == "":
        return ""
    try:
        f = float(val)
        fmt_str = f"{{:.{decimals}f}}"
        return fmt_str.format(f).replace(".", ",")
    except ValueError:
        return str(val)

def fmt_pct(val: float | int | str, decimals: int = 1) -> str:
    s = fmt_comma(val, decimals)
    return f"{s}%" if s else ""

def fmt_usd(val: float | int | str, decimals: int = 4) -> str:
    s = fmt_comma(val, decimals)
    return f"{s} USD" if s else ""

def fmt_sec(val: float | int | str, decimals: int = 1) -> str:
    s = fmt_comma(val, decimals)
    return f"{s} s" if s else ""

def load_data():
    """Đọc dữ liệu từ CSV và JSON nguồn chân lý."""
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {CSV_PATH}")
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy file: {JSON_PATH}")

    with open(CSV_PATH, encoding="utf-8") as f:
        csv_rows = list(csv.DictReader(f))

    with open(JSON_PATH, encoding="utf-8") as f:
        summary_json = json.load(f)

    return csv_rows, summary_json

def find_row(rows, model_sub: str, variant_exact: str, effort_exact: str | None = None):
    """Tìm một dòng cấu hình trong CSV với khớp chính xác tên variant."""
    for r in rows:
        m_match = model_sub.lower() in r["model"].lower()
        v_match = r["variant"].strip().lower() == variant_exact.strip().lower()
        if effort_exact is None:
            e_match = True
        else:
            e_match = r["effort"].strip().lower() == effort_exact.strip().lower()
        if m_match and v_match and e_match:
            return r
    return None


# ==============================================================================
# 2. HÀM TẠO CÁC BIỂU ĐỒ (FIGURE 1, 2, 3)
# ==============================================================================

def generate_figure1(rows):
    """
    Figure 1: grouped bars, x = method (Viết một lần, Tự sửa lỗi, Agent khám phá, Agent + bảng tự kiểm),
    one bar per model (Spark, Ember, và Gemini nếu có), ở mức suy luận medium (riêng Agent + bảng tự kiểm dùng low cho Spark và Ember).
    """
    ofs.use_style()
    mpl.rcParams["savefig.dpi"] = 300

    methods = ["Viết một lần", "Tự sửa lỗi", "Agent khám phá", "Agent + bảng tự kiểm"]
    fig, ax = ofs.figure(width=ofs.WIDE, ratio=0.45)

    spark_rows = [
        find_row(rows, "spark", "One shot", "medium"),
        find_row(rows, "spark", "Self-repair", "medium"),
        find_row(rows, "spark", "Agent", "medium"),
        find_row(rows, "spark", "Agent + checklist", "low")
    ]
    ember_rows = [
        find_row(rows, "ember", "One shot", "medium"),
        find_row(rows, "ember", "Self-repair", "medium"),
        find_row(rows, "ember", "Agent", "medium"),
        find_row(rows, "ember", "Agent + checklist", "low")
    ]
    gemini_rows = [
        find_row(rows, "gemini", "One shot", None),
        find_row(rows, "gemini", "Self-repair", None),
        find_row(rows, "gemini", "Agent", None),
        find_row(rows, "gemini", "Agent + checklist", None)
    ]
    sonnet_rows = [
        find_row(rows, "sonnet", "One shot", "high"),
        find_row(rows, "sonnet", "Self-repair", "high"),
        find_row(rows, "sonnet", "Agent", "high"),
        find_row(rows, "sonnet", "Agent + checklist", "high")
    ]

    models_info = [
        ("Muse Spark 1.3", spark_rows, ofs.PALETTE["blue"]),
        ("Muse Ember 1.0", ember_rows, ofs.PALETTE["orange"]),
        ("Gemini 3.8 Flash (high)", gemini_rows, ofs.PALETTE["green"]),
        ("Claude Sonnet 5.5 (high)", sonnet_rows, ofs.PALETTE["purple"]),
    ]

    x = np.arange(len(methods))
    bar_w = 0.19
    legend_added = set()

    for i in range(len(methods)):
        present = [(m_name, m_data[i], m_color) for (m_name, m_data, m_color) in models_info if m_data[i] is not None]
        n_p = len(present)
        for j, (m_name, r, m_color) in enumerate(present):
            offset = (j - (n_p - 1) / 2.0) * bar_w
            pos = x[i] + offset
            mean_val = float(r["ex_mean"])
            n_runs = int(r["runs"])
            min_val = float(r["ex_min"])
            max_val = float(r["ex_max"])

            lbl = m_name if m_name not in legend_added else ""
            if lbl:
                legend_added.add(m_name)
            ax.bar(pos, mean_val, bar_w, color=m_color, edgecolor="black", linewidth=0.5, label=lbl)

            if n_runs > 1:
                yerr = [[mean_val - min_val], [max_val - mean_val]]
                ax.errorbar(pos, mean_val, yerr=yerr, fmt="none", ecolor="black", elinewidth=0.8, capsize=2.2, capthick=0.8)
                label_y = max_val + 1.8
            else:
                label_y = mean_val + 1.8

            val_str = fmt_pct(mean_val, 1)
            ax.text(pos, label_y, val_str, ha="center", va="bottom", fontsize=5.3, fontweight="bold", color="black")

    ax.set_xticks(x, methods)
    ax.set_ylabel("Độ chính xác thực thi EX (%)")
    ax.set_ylim(0, 112)
    ax.legend(loc="upper left", ncol=2, fontsize=6.5, frameon=True, framealpha=0.95, edgecolor="#CCCCCC")

    out_stem = str(FIGURES_DIR / "fig1_accuracy_by_method")
    ofs.save(fig, out_stem, formats=["png", "svg"])
    print("Đã tạo:", out_stem + ".png")


def generate_figure2(rows):
    """
    Figure 2: scatter, x = "Chi phí ước tính mỗi câu hỏi (USD)", y = EX (%),
    one point per priced configuration (Spark and Ember only), thang logarit,
    nối frontier points (on_frontier == "yes") và highlight cấu hình chọn.
    """
    ofs.use_style()
    mpl.rcParams["savefig.dpi"] = 300

    fig, ax = ofs.figure(width=ofs.WIDE, ratio=0.56)

    method_markers = {
        "One shot": "o",
        "Self-repair": "s",
        "Agent": "^",
        "Agent + checklist": "D",
        "Agent + checklist, vote of 3": "P"
    }

    priced_rows = [r for r in rows if r["cost_usd_per_q"] and float(r["cost_usd_per_q"]) > 0]
    frontier_pts = []

    for r in priced_rows:
        cost = float(r["cost_usd_per_q"])
        ex = float(r["ex_mean"])
        m_low = r["model"].lower()
        if "spark" in m_low:
            color = ofs.PALETTE["blue"]
        elif "sonnet" in m_low:
            color = ofs.PALETTE["purple"]
        else:
            color = ofs.PALETTE["orange"]
        marker = method_markers.get(r["variant"], "o")
        if r["on_frontier"].strip().lower() == "yes":
            frontier_pts.append((cost, ex))
        ax.scatter(cost, ex, color=color, marker=marker, s=36, zorder=4, edgecolors="black", linewidth=0.5)

    frontier_pts.sort(key=lambda p: p[0])
    ax.plot([p[0] for p in frontier_pts], [p[1] for p in frontier_pts],
            linestyle="--", color="#7F7F7F", linewidth=1.2, zorder=2)

    chosen_row = find_row(priced_rows, "ember", "Agent + checklist", "low")
    c_cost, c_ex = float(chosen_row["cost_usd_per_q"]), float(chosen_row["ex_mean"])
    ax.scatter(c_cost, c_ex, s=160, facecolors="none", edgecolors=ofs.PALETTE["red"], linewidth=1.8, zorder=5)

    annotations = {
        ("Muse Spark 1.3", "One shot", "low"): (0, -10, "center", "top", "Spark 1-lần (low)"),
        ("Muse Spark 1.3", "Self-repair", "medium"): (-6, 8, "right", "bottom", "Spark Tự sửa (med)"),
        ("Muse Spark 1.3", "Agent", "medium"): (6, -8, "left", "top", "Spark Agent (med)"),
        ("Muse Spark 1.3", "Agent + checklist", "low"): (0, -14, "center", "top", "Spark Agent+kiểm"),
        ("Muse Ember 1.0", "One shot", "high"): (6, 2, "left", "center", "Ember 1-lần (high)"),
        ("Muse Ember 1.0", "Self-repair", "medium"): (-6, 8, "right", "bottom", "Ember Tự sửa (med)"),
        ("Muse Ember 1.0", "Agent", "max"): (6, -8, "left", "top", "Ember Agent (max)"),
        ("Muse Ember 1.0", "Agent + checklist", "minimal"): (-6, 8, "right", "bottom", "Ember Agent+kiểm (min)"),
        ("Muse Ember 1.0", "Agent + checklist", "low"): (-10, 12, "right", "bottom", "Đề xuất: Ember Agent+kiểm (low)"),
        ("Muse Ember 1.0", "Agent + checklist, vote of 3", "medium"): (0, -11, "center", "top", "Ember Bỏ phiếu 3 lần"),
        ("Claude Sonnet 5.5", "One shot", "high"): (-6, -10, "right", "top", "Sonnet 1-lần (high)"),
        ("Claude Sonnet 5.5", "Self-repair", "high"): (-6, 9, "right", "bottom", "Sonnet Tự sửa (high)"),
        ("Claude Sonnet 5.5", "Agent", "high"): (0, -12, "center", "top", "Sonnet Agent (high)"),
        ("Claude Sonnet 5.5", "Agent + checklist", "high"): (-6, 9, "right", "bottom", "Sonnet Agent+kiểm (high)"),
    }

    for r in priced_rows:
        key = (r["model"], r["variant"], r["effort"])
        cost = float(r["cost_usd_per_q"])
        ex = float(r["ex_mean"])
        if key in annotations:
            dx, dy, ha, va, txt = annotations[key]
            is_chosen = (key == ("Muse Ember 1.0", "Agent + checklist", "low"))
            ax.annotate(
                txt,
                xy=(cost, ex),
                xytext=(dx, dy),
                textcoords="offset points",
                ha=ha, va=va,
                fontsize=6.0 if is_chosen else 5.2,
                fontweight="bold" if is_chosen else "normal",
                color=ofs.PALETTE["red"] if is_chosen else "#222222",
                arrowprops=dict(arrowstyle="->", color=ofs.PALETTE["red"], lw=0.9) if is_chosen else dict(arrowstyle="-", color="#AAAAAA", lw=0.4) if abs(dx) > 5 or abs(dy) > 7 else None,
                zorder=6 if is_chosen else 4
            )

    ax.set_xscale("log")
    xticks = [0.0004, 0.001, 0.002, 0.005, 0.015, 0.035]
    ax.set_xticks(xticks)
    ax.set_xticklabels([f"{t:.4f}".rstrip("0").rstrip(".").replace(".", ",") for t in xticks])
    ax.xaxis.set_minor_formatter(ticker.NullFormatter())
    ax.set_xlim(0.00028, 0.065)
    ax.set_ylim(55, 96.5)
    ax.grid(True, which="major", axis="both", alpha=0.6)
    ax.set_xlabel("Chi phí ước tính mỗi câu hỏi (USD, thang logarit)")
    ax.set_ylabel("Độ chính xác thực thi EX (%)")

    legend_elements = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=ofs.PALETTE["blue"], markeredgecolor="k", markersize=5.5, label="Muse Spark 1.3"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=ofs.PALETTE["orange"], markeredgecolor="k", markersize=5.5, label="Muse Ember 1.0"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=ofs.PALETTE["purple"], markeredgecolor="k", markersize=5.5, label="Claude Sonnet 5.5"),
        Line2D([0], [0], color="#7F7F7F", linestyle="--", linewidth=1.2, label="Đường biên Pareto"),
        Line2D([0], [0], marker="o", color="k", linestyle="none", markersize=4.8, label="Viết một lần"),
        Line2D([0], [0], marker="s", color="k", linestyle="none", markersize=4.8, label="Tự sửa lỗi"),
        Line2D([0], [0], marker="^", color="k", linestyle="none", markersize=4.8, label="Agent khám phá"),
        Line2D([0], [0], marker="D", color="k", linestyle="none", markersize=4.8, label="Agent + bảng tự kiểm"),
        Line2D([0], [0], marker="P", color="k", linestyle="none", markersize=4.8, label="Bỏ phiếu ba lần"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", ncol=2, fontsize=5.8, frameon=True, framealpha=0.95, edgecolor="#CCCCCC")

    out_stem = str(FIGURES_DIR / "fig3_accuracy_vs_cost")
    ofs.save(fig, out_stem, formats=["png", "svg"])
    print("Đã tạo:", out_stem + ".png")


def generate_figure3(rows):
    """
    Figure 3: EX against reasoning effort (ordered minimal, low, medium, high, max),
    one line per series: Spark viết một lần, Ember viết một lần, Ember Agent khám phá, Ember Agent + bảng tự kiểm.
    """
    ofs.use_style()
    mpl.rcParams["savefig.dpi"] = 300

    fig, ax = ofs.figure(width=ofs.WIDE, ratio=0.48)

    efforts = ["minimal", "low", "medium", "high", "max"]
    x_map = {e: i for i, e in enumerate(efforts)}

    s1_efforts = ["low", "medium", "high"]
    s1_x = [x_map[e] for e in s1_efforts]
    s1_y = [float(find_row(rows, "spark", "One shot", e)["ex_mean"]) for e in s1_efforts]

    s2_efforts = ["low", "medium", "high"]
    s2_x = [x_map[e] for e in s2_efforts]
    s2_y = [float(find_row(rows, "ember", "One shot", e)["ex_mean"]) for e in s2_efforts]

    s3_efforts = ["medium", "high", "max"]
    s3_x = [x_map[e] for e in s3_efforts]
    s3_y = [float(find_row(rows, "ember", "Agent", e)["ex_mean"]) for e in s3_efforts]

    s4_efforts = ["minimal", "low", "medium"]
    s4_x = [x_map[e] for e in s4_efforts]
    s4_y = [float(find_row(rows, "ember", "Agent + checklist", e)["ex_mean"]) for e in s4_efforts]

    ax.plot(s1_x, s1_y, marker="o", color=ofs.PALETTE["blue"], linestyle="--", linewidth=1.3, markersize=5, label="Spark viết một lần")
    ax.plot(s2_x, s2_y, marker="s", color=ofs.PALETTE["orange"], linestyle="--", linewidth=1.3, markersize=5, label="Ember viết một lần")
    ax.plot(s3_x, s3_y, marker="^", color=ofs.PALETTE["green"], linestyle="-", linewidth=1.3, markersize=5, label="Ember Agent khám phá")
    ax.plot(s4_x, s4_y, marker="D", color=ofs.PALETTE["red"], linestyle="-", linewidth=1.3, markersize=5, label="Ember Agent + bảng tự kiểm")

    for x_pts, y_pts, color, dy in [
        (s1_x, s1_y, ofs.PALETTE["blue"], -1.8),
        (s2_x, s2_y, ofs.PALETTE["orange"], 1.2),
        (s3_x, s3_y, ofs.PALETTE["green"], -1.8),
        (s4_x, s4_y, ofs.PALETTE["red"], 1.2),
    ]:
        for xi, yi in zip(x_pts, y_pts):
            val_str = fmt_pct(yi, 1)
            ax.text(xi, yi + dy, val_str, ha="center", va="center", fontsize=5.8, color=color, fontweight="bold")

    ax.set_xticks(range(len(efforts)), efforts)
    ax.set_xlabel("Mức suy luận (reasoning effort)")
    ax.set_ylabel("Độ chính xác thực thi EX (%)")
    ax.set_ylim(55, 90)
    ax.set_xlim(-0.4, 4.4)
    ax.legend(loc="lower right", fontsize=6.5, frameon=True, framealpha=0.95, edgecolor="#CCCCCC")

    out_stem = str(FIGURES_DIR / "fig2_effort")
    ofs.save(fig, out_stem, formats=["png", "svg"])
    print("Đã tạo:", out_stem + ".png")


# ==============================================================================
# 3. HÀM TẠO TÀI LIỆU WORD (DOCX)
# ==============================================================================

def set_cell_properties(cell, fill=None, top=30, bottom=30, left=40, right=40, align_v="center"):
    """Cài đặt padding gọn gàng, viền nền và canh chỉnh dọc cho ô bảng."""
    tcPr = cell._tc.get_or_add_tcPr()
    if fill:
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)

    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)

    if align_v == "center":
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

def set_table_borders(table, color="D3D3D3", sz="4", val="single"):
    """Đặt viền thanh mảnh chuyên nghiệp cho bảng."""
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement("w:tblBorders")
    for b_name in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        border = OxmlElement(f"w:{b_name}")
        border.set(qn("w:val"), val)
        border.set(qn("w:sz"), sz)
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), color)
        tblBorders.append(border)
    tblPr.append(tblBorders)

def set_row_cant_split(row):
    """Ngăn không cho dòng của bảng bị cắt ngang giữa hai trang."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))

def set_row_header(row):
    """Lặp lại tiêu đề bảng nếu bảng tràn sang trang sau."""
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))

def set_col_widths(table, widths):
    """Thiết lập bề rộng chính xác cho từng cột trong bảng."""
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = width

def add_header_footer(doc):
    """Cài đặt Header và Footer với số trang tự động (bỏ qua trang bìa)."""
    for section in doc.sections:
        section.different_first_page_header_footer = True

        header = section.header
        hp = header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hrun = hp.add_run("CO5179 · Báo cáo bài tập lớn: Text-to-SQL với LLM")
        hrun.font.name = "Times New Roman"
        hrun.font.size = Pt(9.5)
        hrun.font.color.rgb = RGBColor(120, 120, 120)

        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        frun = fp.add_run("Trang ")
        frun.font.name = "Times New Roman"
        frun.font.size = Pt(10)
        frun.font.color.rgb = RGBColor(80, 80, 80)

        fldSimple = OxmlElement("w:fldSimple")
        fldSimple.set(qn("w:instr"), "PAGE")
        fp._p.append(fldSimple)

def set_run_font(run, name="Times New Roman", size=13, bold=False, italic=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rPr.append(rFonts)

def add_para(doc, text="", bold=False, italic=False, font_size=12,
             space_before=0, space_after=2.0, line_spacing=1.2, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    """Thêm đoạn văn bản tiếng Việt chuẩn học thuật."""
    p = doc.add_paragraph()
    p.paragraph_format.alignment = align
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        run = p.add_run(text)
        set_run_font(run, size=font_size, bold=bold, italic=italic)
    return p

def add_heading(doc, text, level=1):
    """Thêm tiêu đề đánh số phân cấp chuẩn."""
    sizes = {1: 15.0, 2: 13.5, 3: 13.0}
    before = {1: 8, 2: 5, 3: 4}
    after = {1: 2, 2: 1.5, 3: 1.5}
    colors = {1: RGBColor(15, 30, 60), 2: RGBColor(30, 45, 75), 3: RGBColor(40, 40, 40)}

    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(before.get(level, 4))
    p.paragraph_format.space_after = Pt(after.get(level, 1.5))
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    run = p.add_run(text)
    set_run_font(run, size=sizes.get(level, 13), bold=True, color=colors.get(level))
    return p

def add_caption(doc, label, bold_title, body_text):
    """Thêm chú thích hình/bảng: câu đầu in đậm nêu phát hiện, câu sau nêu chi tiết."""
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(2.5)
    p.paragraph_format.space_after = Pt(5)

    r_lbl = p.add_run(f"{label}: ")
    set_run_font(r_lbl, size=10.0, bold=True)

    r_bt = p.add_run(f"{bold_title} ")
    set_run_font(r_bt, size=10.0, bold=True)

    r_body = p.add_run(body_text)
    set_run_font(r_body, size=10.0)
    return p


# ==============================================================================
# 4. XÂY DỰNG NỘI DUNG CHI TIẾT CỦA BÁO CÁO
# ==============================================================================


def heldout_phrases():
    """Wording for the follow-up results, derived from the confidence intervals in heldout/results.json."""
    data = json.loads(HELDOUT_PATH.read_text(encoding="utf-8"))
    audit = json.loads((HELDOUT_PATH.parent / "audit" / "summary.json").read_text(encoding="utf-8"))["label_rates_random_samples"]
    avg = data["averaged"]
    fa = avg["heldout: one shot (mean of 2 runs) -> agent low"]
    ac = avg["heldout: agent low -> checklist low (mean of 2 runs)"]
    md = avg["minidev: agent low -> checklist low (mean of runs 3 and 4)"]

    def signed(v):
        return ("+" if v > 0 else "−" if v < 0 else "") + fmt_comma(abs(v), 1)

    def ci(x):
        return f"khoảng tin cậy 95% từ {signed(x['ci95_pp'][0])} đến {signed(x['ci95_pp'][1])}"

    fa_sure = fa["ci95_pp"][0] > 0
    md_sure = md["ci95_pp"][0] > 0
    return {
        "fa": fa, "ac": ac, "md": md, "audit": audit, "signed": signed, "ci": ci,
        "fa_sentence": (f"Agent hơn Viết một lần {signed(fa['diff_pp'])} điểm ({ci(fa)})"
                        + ("" if fa_sure else ", tức là chưa đủ chắc chắn")),
        "fa_short": (f"Agent vẫn hơn Viết một lần khoảng {fmt_comma(fa['diff_pp'], 1)} điểm" if fa_sure
                     else f"Agent chỉ hơn Viết một lần khoảng {fmt_comma(fa['diff_pp'], 1)} điểm và chưa đủ chắc chắn"),
        "ac_sentence": f"bảng tự kiểm làm EX thay đổi {signed(ac['diff_pp'])} điểm ({ci(ac)})",
        "md_sentence": f"bảng tự kiểm tăng {signed(md['diff_pp'])} điểm ({ci(md)})" + ("" if md_sure else ", sát ngưỡng"),
        "audit_sentence": f"{fmt_comma(audit['heldout']['wrong_pct'], 0)}% SQL chuẩn của bộ này bị đánh giá sai, so với {fmt_comma(audit['minidev']['wrong_pct'], 0)}% ở Mini-Dev",
        "interaction_conclusion": ("lợi ích của tương tác lặp lại trên câu hỏi mới nhưng nhỏ hơn nhiều" if fa_sure
                                   else "lợi ích của tương tác trên câu hỏi mới nhỏ hơn nhiều và chưa được khẳng định"),
    }


def add_heldout_section(doc, row_ember_chk_low):
    """4.9: follow-up of 14 to 17/11/2026, read from heldout/results.json, heldout/audit/summary.json and heldout/lenient.json."""
    data = json.loads(HELDOUT_PATH.read_text(encoding="utf-8"))
    audit = json.loads((HELDOUT_PATH.parent / "audit" / "summary.json").read_text(encoding="utf-8"))
    lenient_path = HELDOUT_PATH.parent / "lenient.json"
    lenient = json.loads(lenient_path.read_text(encoding="utf-8")) if lenient_path.exists() else {}
    runs, pairs, avg = data["runs"], data["pairs"], data["averaged"]
    fx1, fx2 = runs["heldout_fixed_low"], runs["heldout_fixed_low_run2"]
    ag = runs["heldout_agent_low"]
    ag2 = runs.get("heldout_agent_low_run2")
    md_ag2 = runs.get("minidev_agent_low_run2")
    HP = heldout_phrases()
    ck1, ck2 = runs["heldout_agent_checklist_low"], runs["heldout_agent_checklist_low_run2"]
    md_ag = runs["minidev_agent_low"]
    md3, md4 = runs["minidev_agent_checklist_low_run3"], runs["minidev_agent_checklist_low_run4"]
    a_fa = avg["heldout: one shot (mean of 2 runs) -> agent low"]
    a_ac = avg["heldout: agent low -> checklist low (mean of 2 runs)"]
    a_md = avg["minidev: agent low -> checklist low (mean of runs 3 and 4)"]
    p_md3 = pairs["minidev_agent_low -> minidev_agent_checklist_low_run3"]
    p_md4 = pairs["minidev_agent_low -> minidev_agent_checklist_low_run4"]
    rates = audit["label_rates_random_samples"]
    adj = audit["heldout_pairs_after_dropping_bad_gold"]

    def signed(v):
        return ("+" if v > 0 else "−" if v < 0 else "") + fmt_comma(abs(v), 1)

    def ci(pair):
        return f"từ {signed(pair['ci95_pp'][0])} đến {signed(pair['ci95_pp'][1])}"

    def mean_ex(*rs):
        return sum(r["ex"] for r in rs) / len(rs)

    add_heading(doc, "4.9 Kiểm tra trên bộ câu hỏi độc lập và kiểm tra nhãn", level=2)
    add_para(doc, (
        "Vì bảng tự kiểm được viết sau khi xem lỗi trên chính 500 câu Mini-Dev, từ ngày 14 đến 17/11/2026 nhóm chạy thêm trên một bộ câu hỏi chưa từng dùng: "
        "các câu mức vừa và khó của tập BIRD dev (1.534 câu) có nội dung câu hỏi và SQL chuẩn khác mọi câu Mini-Dev trên cùng database (30 câu trùng bị loại). "
        f"Bộ còn 581 câu; 2 câu bị bỏ vì SQL chuẩn quá thời gian hoặc không trả về dòng nào, còn {fx1['n']} câu. "
        "Prompt dựng theo đúng khuôn chính thức của từng database; khuôn này tái tạo đúng từng byte cả 500 prompt Mini-Dev. "
        "Đồng thời nhóm chạy Agent không có bảng tự kiểm ở mức low trên Mini-Dev, để so sánh bảng tự kiểm ở cùng mức suy luận, và chạy lại cấu hình đề xuất thêm hai lần. "
        "Mọi cấu hình dùng Ember ở mức low và chạy trên cùng các câu hỏi, nên so sánh được theo từng câu (Bảng 3)."
    ))
    t = doc.add_table(rows=1, cols=5)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t, color="B0B0B0", sz="4")
    set_row_header(t.rows[0])
    set_col_widths(t, [Cm(5.2), Cm(2.6), Cm(3.6), Cm(2.1), Cm(2.0)])
    header = ["Cấu hình (Ember, low)", "Bộ câu hỏi", "EX (%) từng lần chạy", "USD/câu", "Lượt gọi/câu"]
    body = [
        ("Viết một lần", "Độc lập (579)", [fx1, fx2]),
        ("Agent khám phá", "Độc lập (579)", [ag] + ([ag2] if ag2 else [])),
        ("Agent + bảng tự kiểm", "Độc lập (579)", [ck1, ck2]),
        ("Agent khám phá", "Mini-Dev (500)", [md_ag] + ([md_ag2] if md_ag2 else [])),
        ("Agent + bảng tự kiểm", "Mini-Dev (500)", [md3, md4]),
    ]
    for c, text in enumerate(header):
        t.rows[0].cells[c].text = text
        set_cell_properties(t.rows[0].cells[c], fill="EAECEF", top=35, bottom=35, left=45, right=45)
    for label, split, rs in body:
        cells = t.add_row().cells
        values = [label, split, " và ".join(fmt_comma(r["ex"], 1) for r in rs),
                  fmt_usd(sum(r["cost_usd_per_q"] for r in rs) / len(rs)),
                  fmt_comma(sum(r["calls_per_q"] for r in rs) / len(rs), 1)]
        for c, text in enumerate(values):
            cells[c].text = text
            set_cell_properties(cells[c], top=25, bottom=25, left=45, right=45)
    for i, row in enumerate(t.rows):
        set_row_cant_split(row)
        for c, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c < 2 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for run in p.runs:
                set_run_font(run, size=8.5, bold=i == 0)
    add_caption(doc, "Bảng 3", "Bảng tự kiểm tăng EX trên Mini-Dev nhưng không trên câu hỏi độc lập; trên bộ độc lập ba cấu hình gần nhau.",
                "Ember, mức low; mỗi số là một lần chạy từ ngày 14 đến 18/11/2026. Bốn lần khởi động khác bị Meta API trả lỗi 404 ngay ở bước kiểm tra kết nối, không có kết quả và được chạy lại. "
                "Không ghi thời gian vì nhiều lượt chạy dùng chung hạn mức gọi API nên thời gian chủ yếu là chờ.")
    add_para(doc, (
        f"So sánh theo từng câu (lấy trung bình các lần chạy của mỗi cấu hình, khoảng tin cậy 95% bootstrap): trên bộ độc lập, {HP['fa_sentence']}, "
        f"còn {HP['ac_sentence']}. "
        f"Trên Mini-Dev ở cùng mức low, bảng tự kiểm tăng {signed(a_md['diff_pp'])} điểm ({ci(a_md)}); từng cặp lần chạy cho {signed(p_md3['diff_pp'])} điểm (McNemar p = {fmt_comma(p_md3['mcnemar_p'], 2)}) "
        f"và {signed(p_md4['diff_pp'])} điểm (p = {fmt_comma(p_md4['mcnemar_p'], 2)}). "
        f"Như vậy {HP['interaction_conclusion']} (khoảng {fmt_comma(a_fa['diff_pp'], 1)} điểm so với khoảng 15 điểm trên Mini-Dev), "
        "còn lợi ích của bảng tự kiểm chỉ thấy trên chính bộ câu hỏi đã dùng để viết nó."
    ))
    mr, hr = rates["minidev"], rates["heldout"]
    fa_all, fa_clean = adj["fixed -> agent"]["all"], adj["fixed -> agent"]["drop_wrong_or_debatable"]
    ac_clean = adj["agent -> checklist"]["drop_wrong_or_debatable"]
    add_para(doc, (
        "Kiểm tra nhãn. Để biết vì sao mức tăng trên bộ độc lập nhỏ, nhóm cho một mô hình khác (Claude Sonnet 5.5, ba phiên độc lập) đánh giá mù 267 SQL chuẩn: "
        "100 câu Mini-Dev chọn ngẫu nhiên, 100 câu bộ độc lập chọn ngẫu nhiên, và mọi câu của bộ độc lập mà các lần chạy đầu cho kết quả khác nhau. "
        "Người đánh giá không biết câu thuộc bộ nào, chạy truy vấn chỉ đọc trên database để kiểm tra và gán nhãn đúng, sai hoặc còn tranh cãi theo một bảng tiêu chí cố định (heldout/audit/RUBRIC.md). "
        f"Kết quả: trên mẫu ngẫu nhiên, {mr['wrong']}/{mr['n']} SQL chuẩn của Mini-Dev bị đánh giá sai (khoảng tin cậy 95% {fmt_comma(mr['wrong_ci95'][0], 1)}% đến {fmt_comma(mr['wrong_ci95'][1], 1)}%), "
        f"so với {hr['wrong']}/{hr['n']} của bộ độc lập ({fmt_comma(hr['wrong_ci95'][0], 1)}% đến {fmt_comma(hr['wrong_ci95'][1], 1)}%); tính cả câu còn tranh cãi là {fmt_comma(mr['wrong_or_debatable_pct'], 0)}% so với {fmt_comma(hr['wrong_or_debatable_pct'], 0)}%. "
        "Dạng lỗi thường gặp nhất trên bộ độc lập là đếm số dòng sau phép nối thay vì số đối tượng mà câu hỏi hỏi. "
        f"Khi bỏ các câu có SQL chuẩn sai hoặc còn tranh cãi, số câu chỉ Agent đúng so với chỉ Viết một lần đúng đổi từ {fa_all['only_b_correct']} và {fa_all['only_a_correct']} thành {fa_clean['only_b_correct']} và {fa_clean['only_a_correct']} "
        f"(p = {fmt_comma(fa_clean['mcnemar_p'], 2)}), còn bảng tự kiểm vẫn không có lợi ích ({ac_clean['only_b_correct']} và {ac_clean['only_a_correct']}). "
        "Đây là một mô hình đánh giá, không phải gán nhãn lại bởi chuyên gia; nhóm đọc một số câu và thấy lý do nêu ra kiểm chứng được trên dữ liệu."
    ))
    if lenient:
        gains = [v["gained_by_lenient"] for v in lenient.values()]
        add_para(doc, (
            f"Thước đo phụ. Nhóm chạy lại toàn bộ SQL dự đoán của {len(lenient)} lần chạy mới trên máy và chấm thêm theo cách nới lỏng (làm tròn số đến 2 chữ số thập phân, bỏ qua thứ tự cột). "
            f"Cách nới lỏng chỉ thêm {min(gains)} đến {max(gains)} câu đúng mỗi lần chạy, nên khoảng cách giữa hai bộ câu hỏi không đến từ độ khắt khe của EX mà chủ yếu từ chất lượng nhãn."
        ))
    lo, hi = float(row_ember_chk_low["ex_min"]), float(row_ember_chk_low["ex_max"])
    four = (lo + hi + md3["ex"] + md4["ex"]) / 4
    add_para(doc, (
        f"Tái lập cấu hình đề xuất. Hai lần chạy lại trên Mini-Dev đạt {fmt_pct(md3['ex'])} và {fmt_pct(md4['ex'])}, thấp hơn hai lần chạy trước ({fmt_comma(lo, 1)}% và {fmt_comma(hi, 1)}%); "
        f"trung bình bốn lần là {fmt_pct(four)}. Số lượt gọi model ({fmt_comma(md3['calls_per_q'], 1)} và {fmt_comma(md4['calls_per_q'], 1)}) và chi phí mỗi câu khớp với Bảng 1. "
        "Bảng 1 giữ nguyên số liệu của các lần chạy trước vì log từng câu của chúng không nằm trong kho mã này; các lần chạy mới được báo cáo riêng ở đây."
    ))


def build_report_doc(rows, summary_json, docx_path):
    """Tạo file docx hoàn chỉnh từ số liệu CSV/JSON."""
    doc = docx.Document()

    for section in doc.sections:
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    style_normal = doc.styles["Normal"]
    style_normal.font.name = "Times New Roman"
    style_normal.font.size = Pt(13)
    style_normal.font.color.rgb = RGBColor(0, 0, 0)
    style_normal.paragraph_format.line_spacing = 1.3
    style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    style_normal.paragraph_format.space_after = Pt(2.0)

    # --------------------------------------------------------------------------
    # 1. TRANG BÌA (Cover page)
    # --------------------------------------------------------------------------
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_inst.paragraph_format.line_spacing = 1.15
    p_inst.paragraph_format.space_after = Pt(2)
    r = p_inst.add_run("ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH\nTRƯỜNG ĐẠI HỌC BÁCH KHOA\nKHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH")
    set_run_font(r, size=12, bold=True)

    p_line = doc.add_paragraph()
    p_line.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_line.paragraph_format.space_after = Pt(32)
    r = p_line.add_run("-----------------------***-----------------------")
    set_run_font(r, size=11)

    p_course = doc.add_paragraph()
    p_course.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_course.paragraph_format.space_after = Pt(12)
    r = p_course.add_run("BÁO CÁO BÀI TẬP LỚN MÔN HỌC\nNHỮNG XU HƯỚNG MỚI TRONG LĨNH VỰC CÔNG NGHỆ THÔNG TIN (CO5179)\nHỌC KỲ HK261, LỚP CH01")
    set_run_font(r, size=13, bold=True)

    p_title = doc.add_paragraph()
    p_title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.25
    p_title.paragraph_format.space_before = Pt(20)
    p_title.paragraph_format.space_after = Pt(28)
    r = p_title.add_run("ĐỀ TÀI:\nTEXT-TO-SQL VỚI LLM: VIẾT MỘT LẦN, TỰ SỬA LỖI, HAY AGENT TỰ KHÁM PHÁ DATABASE?\nĐÁNH ĐỔI GIỮA ĐỘ CHÍNH XÁC, CHI PHÍ VÀ THỜI GIAN")
    set_run_font(r, size=15.0, bold=True, color=RGBColor(15, 30, 75))

    p_meta = doc.add_paragraph()
    p_meta.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta.paragraph_format.left_indent = Cm(1.8)
    p_meta.paragraph_format.line_spacing = 1.35
    p_meta.paragraph_format.space_before = Pt(32)
    p_meta.paragraph_format.space_after = Pt(45)

    r1 = p_meta.add_run("Giảng viên phụ trách:\t\tThoại Nam\n")
    set_run_font(r1, size=12.5, bold=True)
    r2 = p_meta.add_run("Giảng viên giảng dạy (Lec 5):\tLê Thành Sách\n")
    set_run_font(r2, size=12.5, bold=True)
    r3 = p_meta.add_run("Nhóm thực hiện:\t\t\tTuấn và những người bạn\n")
    set_run_font(r3, size=12.5, bold=True)
    r4 = p_meta.add_run("Thành viên nhóm:\t\t\t1. Nguyễn Minh Tuấn - 2470574\n\t\t\t\t\t2. Nguyễn Huy Hoàng - 2570197\n\t\t\t\t\t3. Lê Đức Hoàng Nam - 2570113")
    set_run_font(r4, size=12.5)

    p_footer = doc.add_paragraph()
    p_footer.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_footer.paragraph_format.space_before = Pt(35)
    r = p_footer.add_run("TP. HỒ CHÍ MINH, THÁNG 11/2026")
    set_run_font(r, size=12, bold=True)

    doc.add_page_break()
    add_header_footer(doc)

    # Trích xuất toàn bộ tham số đo đạc từ CSV và JSON
    row_spark_fix_low = find_row(rows, "spark", "One shot", "low")
    row_spark_fix_med = find_row(rows, "spark", "One shot", "medium")
    row_spark_fix_hi  = find_row(rows, "spark", "One shot", "high")
    row_spark_ref_med = find_row(rows, "spark", "Self-repair", "medium")
    row_spark_agt_med = find_row(rows, "spark", "Agent", "medium")
    row_spark_chk_low = find_row(rows, "spark", "Agent + checklist", "low")

    row_ember_fix_low = find_row(rows, "ember", "One shot", "low")
    row_ember_fix_med = find_row(rows, "ember", "One shot", "medium")
    row_ember_fix_hi  = find_row(rows, "ember", "One shot", "high")
    row_ember_ref_med = find_row(rows, "ember", "Self-repair", "medium")
    row_ember_agt_med = find_row(rows, "ember", "Agent", "medium")
    row_ember_agt_hi  = find_row(rows, "ember", "Agent", "high")
    row_ember_agt_max = find_row(rows, "ember", "Agent", "max")
    row_ember_chk_min = find_row(rows, "ember", "Agent + checklist", "minimal")
    row_ember_chk_low = find_row(rows, "ember", "Agent + checklist", "low")
    row_ember_chk_med = find_row(rows, "ember", "Agent + checklist", "medium")
    row_ember_vote    = find_row(rows, "ember", "Agent + checklist, vote of 3", "medium")

    row_gemini_fix = find_row(rows, "gemini", "One shot", None)
    row_gemini_chk = find_row(rows, "gemini", "Agent + checklist", None)

    row_sonnet_fix = find_row(rows, "sonnet", "One shot", "high")
    row_sonnet_ref = find_row(rows, "sonnet", "Self-repair", "high")
    row_sonnet_agt = find_row(rows, "sonnet", "Agent", "high")
    row_sonnet_chk = find_row(rows, "sonnet", "Agent + checklist", "high")

    total_runs = summary_json["n_runs"]
    meta_runs = sum(v["ex"]["n_runs"] for k, v in summary_json["configs"].items() if "muse" in k.lower())
    sonnet_runs = sum(v["ex"]["n_runs"] for k, v in summary_json["configs"].items() if "sonnet" in k.lower())
    gemini_runs = sum(v["ex"]["n_runs"] for k, v in summary_json["configs"].items() if "gemini" in k.lower())
    excluded_count = len(summary_json["excluded_runs"])
    solved_any = summary_json["solved_by_any_config"]

    ember_ref_cfg = summary_json["configs"]["muse-ember-1.0|refine|medium"]
    spark_ref_cfg = summary_json["configs"]["muse-spark-1.3-contributor|refine|medium"]
    sonnet_ref_cfg = summary_json["configs"].get("claude-sonnet-5-5|refine|high")

    # --------------------------------------------------------------------------
    # 2. TÓM TẮT (Executive Summary - dưới 180 từ)
    # --------------------------------------------------------------------------
    HP = heldout_phrases()
    add_heading(doc, "Tóm tắt", level=1)

    abs_text = (
        f"Báo cáo khảo sát sự đánh đổi giữa độ chính xác thực thi (EX), chi phí và thời gian khi cho LLM tương tác với database trong bài toán Text-to-SQL. "
        f"Thực nghiệm tiến hành trên 500 câu hỏi thuộc 11 database BIRD Mini-Dev (SQLite, 10/2026) qua ba mức tương tác (Viết một lần, Tự sửa lỗi, Agent khám phá) và hai cải tiến (Bảng tự kiểm, Bỏ phiếu ba lần) với bốn mô hình: Muse Spark 1.3, Muse Ember 1.0, Claude Sonnet 5.5 (high) và Gemini 3.8 Flash (high). "
        f"Các phát hiện chính gồm: (1) Trên hai mô hình giá rẻ của Meta, tương tác là đòn bẩy lớn nhất, nâng EX của Ember từ {fmt_pct(row_ember_fix_med['ex_mean'])} ({row_ember_fix_med['runs']} lần chạy) lên {fmt_pct(row_ember_ref_med['ex_mean'])} và {fmt_pct(row_ember_agt_med['ex_mean'])}, Spark từ {fmt_pct(row_spark_fix_med['ex_mean'])} lên {fmt_pct(row_spark_agt_med['ex_mean'])}; "
        f"(2) Tăng mức suy luận mang lại cải thiện nhỏ hơn nhiều đồng thời làm tăng chi phí; "
        f"(3) Ở mô hình đầu bảng Claude Sonnet 5.5 (high, 1 lần chạy mỗi phương pháp), Viết một lần đã đạt {fmt_pct(row_sonnet_fix['ex_mean'])}, Tự sửa lỗi lên {fmt_pct(row_sonnet_ref['ex_mean'])} ({fmt_usd(row_sonnet_ref['cost_usd_per_q'])}/câu), còn Agent ({fmt_pct(row_sonnet_agt['ex_mean'])} đến {fmt_pct(row_sonnet_chk['ex_mean'])}) làm chi phí tăng hơn gấp đôi mà chưa tách biệt rõ về độ chính xác. "
        f"Trên 579 câu BIRD dev độc lập, {HP['fa_short']}, còn bảng tự kiểm không giúp; kiểm tra mù cho thấy {HP['audit_sentence']}. "
        f"Cấu hình đề xuất cân bằng chi phí là Muse Ember 1.0 (Agent + bảng tự kiểm, low: {fmt_pct(row_ember_chk_low['ex_mean'])}, {fmt_usd(row_ember_chk_low['cost_usd_per_q'])}/câu, rẻ hơn khoảng 7 lần so với Sonnet 5.5 tự sửa lỗi)."
    )
    add_para(doc, abs_text)

    # --------------------------------------------------------------------------
    # 3. GIỚI THIỆU (Introduction)
    # --------------------------------------------------------------------------
    add_heading(doc, "1. Giới thiệu", level=1)
    add_para(doc, "Phần lớn dữ liệu nghiệp vụ của doanh nghiệp nằm trong các cơ sở dữ liệu quan hệ, nhưng đa số người cần sử dụng thông tin hàng ngày lại không thành thạo ngôn ngữ truy vấn SQL. Sự phát triển của các mô hình ngôn ngữ lớn (LLM) mở ra giải pháp Text-to-SQL, cho phép mô hình đóng vai trò lớp phiên dịch từ câu hỏi ngôn ngữ tự nhiên sang câu lệnh SQL hoàn chỉnh.")
    add_para(doc, "Tuy nhiên, rủi ro lớn nhất của Text-to-SQL khi triển khai thực tế không phải là câu truy vấn bị lỗi cú pháp, mà là một câu truy vấn chạy trơn tru nhưng mang ý nghĩa sai lệch ('sai mà trông đúng'). Khi mô hình hiểu nhầm tên cột, tự ý thêm điều kiện lọc hoặc sử dụng sai định dạng dữ liệu bên trong bảng, kết quả trả về vẫn là những con số có vẻ hợp lý khiến người dùng khó lòng phát hiện sai sót.")
    add_para(doc, "Từ thực tiễn đó, nghiên cứu này đặt ra câu hỏi cốt lõi: Khi cho phép LLM tương tác với database ở các mức độ khác nhau, độ chính xác thực thi tăng thêm bao nhiêu, và cái giá phải trả về chi phí API lẫn thời gian xử lý là bao nhiêu? Từ các số liệu đo đạc định lượng, hệ thống nên lựa chọn mô hình nào, phương pháp tương tác nào và mức suy luận nào để cân bằng tốt nhất giữa chất lượng câu trả lời và chi phí vận hành?")
    add_para(doc, "Hướng tiếp cận của đề tài liên kết trực tiếp với các khái niệm nền tảng trong Bài giảng số 5 (AI, Generative AI, and Agentic AI) do giảng viên Lê Thành Sách trình bày trong môn học CO5179 [7]:")
    add_para(doc, "• Chuỗi tiến hoá từ Model → AI System → Agentic AI: Ba cấp độ tương tác trong thí nghiệm phản ánh chính xác chuỗi tiến hoá này. Viết một lần là năng lực của Model thuần tuý; Tự sửa lỗi và Agent khám phá thể hiện kiến trúc AI System và Agentic AI hoàn chỉnh với chu trình Goal → Reason/Plan → Act → Observe → Update.")
    add_para(doc, "• Cơ chế Tool Calling (gọi công cụ): Ví dụ minh hoạ trong bài giảng về quy trình 'câu hỏi doanh thu quý trước → truy vấn DB → tính toán → trả lời' chính là vòng lặp tương tác của Agent khám phá thông qua công cụ chạy thử SQL.")
    add_para(doc, "• Lớp kiểm soát an toàn (Guardrails): Nguyên lý kiểm soát đầu vào và đầu ra nhằm bảo đảm độ tin cậy được hiện thực hoá bằng kết nối SQLite chỉ đọc (read-only) và bộ lọc chỉ cho phép thực thi một lệnh SELECT duy nhất.")
    add_para(doc, "• Giới hạn của test-time compute: Luận điểm trong bài giảng rằng việc chỉ tăng thời gian suy nghĩ nội tại không giải quyết trọn vẹn bài toán thực tế được kiểm chứng rõ nét qua kết quả thí nghiệm: tăng mức suy luận mang lại ít lợi ích hơn nhiều so với việc cho mô hình tương tác trực tiếp với môi trường dữ liệu.")

    # --------------------------------------------------------------------------
    # 4. CÔNG TRÌNH LIÊN QUAN (Related Work - khoảng 250 từ)
    # --------------------------------------------------------------------------
    add_heading(doc, "2. Công trình liên quan", level=1)
    rw_text = (
        "Lĩnh vực Text-to-SQL đã trải qua bốn giai đoạn: hệ luật viết tay, mạng học sâu, mô hình tiền huấn luyện và mô hình ngôn ngữ lớn (LLM) [6]. "
        "Bước chuyển biến hướng tới dữ liệu thực tế bắt đầu từ benchmark BIRD [1], chỉ ra LLM thường sai lệch trước dữ liệu nhiễu và tri thức miền chuyên biệt, đồng thời chuẩn hoá thước đo độ chính xác thực thi (EX). "
        "Bản cập nhật BIRD Mini-Dev tháng 10/2026 [2] tinh chỉnh 500 câu hỏi, tạo môi trường đánh giá chuẩn mực cho các phương pháp tương tác.\n\n"
        "Ở quy mô phức tạp hơn, Spider 2.0 [3] mô phỏng quy trình dữ liệu doanh nghiệp với hàng trăm cột và nhiều phương ngữ SQL, nơi hệ thống agent mạnh nhất cũng chỉ đạt 21,3%, minh chứng độ phức tạp của CSDL là rào cản lớn. "
        "Để vượt qua hạn chế sinh mã một lần, MAC-SQL [4] đề xuất kiến trúc đa agent, trong đó tác nhân Refiner sửa lỗi dựa trên phản hồi thực thi đã truyền cảm hứng trực tiếp cho phương pháp Tự sửa lỗi. "
        "Gần đây, ReAct-SQL [5] cho thấy vòng lặp ReAct đơn giản truy vấn thử để sửa lỗi neo dữ liệu (grounding error) đạt hiệu quả tương đương các hệ thống đa agent phức tạp nhưng nhanh và tiết kiệm hơn. "
        "Các công trình này cùng nội dung Bài giảng số 5 môn CO5179 [7] và bảng giá Meta API [8] tạo nền tảng cho thiết kế thực nghiệm trong nghiên cứu."
    )
    for p_seg in rw_text.split("\n\n"):
        add_para(doc, p_seg)

    # --------------------------------------------------------------------------
    # 5. PHƯƠNG PHÁP NGHIÊN CỨU (Methodology)
    # --------------------------------------------------------------------------
    add_heading(doc, "3. Phương pháp nghiên cứu", level=1)
    add_para(doc, "3.1 Benchmark và Dữ liệu: Nghiên cứu sử dụng bộ dữ liệu BIRD Mini-Dev, bản cập nhật tháng 10/2026, phần SQLite [2], phát hành theo giấy phép CC BY-SA 4.0. Bộ dữ liệu gồm 500 câu hỏi trên 11 database: california_schools, card_games, codebase_community, debit_card_specializing, european_football_2, financial, formula_1, student_club, superhero, thrombosis_prediction và toxicology. Theo nhãn phân loại đi kèm, có 460 câu mức challenging, 32 câu moderate và 8 câu simple; 135 trong 500 câu không có văn bản gợi ý nghiệp vụ (evidence). Toàn bộ 500 câu truy vấn chuẩn (gold SQL) đã được chạy kiểm tra lại trên máy cục bộ trước khi thí nghiệm, ghi nhận 0 lỗi thực thi và 0 kết quả rỗng.")
    add_para(doc, "3.2 Prompt và Thước đo đánh giá: Mọi phương pháp đều nhận nguyên văn từng byte prompt chính thức từ tập tin baseline_inference/mini_dev_sqlite.jsonl. Cấu trúc prompt bao gồm định nghĩa bảng CREATE TABLE kèm ghi chú, giá trị mẫu từng cột, văn bản evidence (nếu có), câu hỏi và hướng dẫn định dạng đầu ra. Việc giữ nguyên prompt giúp số liệu của phương pháp Viết một lần có thể so sánh công bằng với bảng công bố chính thức. Thước đo duy nhất được sử dụng là độ chính xác thực thi nghiêm ngặt (EX) theo đúng kịch bản chuẩn: câu truy vấn đúng khi và chỉ khi set(predicted_rows) == set(gold_rows). Mọi lỗi cú pháp, kết quả rỗng sai lệch hoặc quá thời gian giới hạn 30 giây đều tính là sai.")
    add_para(doc, "3.3 Ba mức độ tương tác với database: Các mô hình nhận cùng schema, câu hỏi và evidence trong prompt chính thức; quyền tương tác và hướng dẫn phương pháp khác nhau:")
    add_para(doc, "1. Viết một lần (One shot): Thực hiện đúng 1 lượt gọi mô hình, không có quyền truy cập database.")
    add_para(doc, "2. Tự sửa lỗi (Self-repair): Câu truy vấn dự đoán được thực thi thử. Nếu xảy ra lỗi thực thi hoặc kết quả trả về rỗng (0 dòng), thông báo lỗi được gửi lại cho mô hình để tự sửa chữa, tối đa 3 vòng bổ sung (lấy cảm hứng từ tác nhân Refiner trong MAC-SQL [4]).")
    add_para(doc, "3. Agent khám phá (Agent): Mô hình được cung cấp hai công cụ gọi hàm: run_sql (chạy truy vấn chỉ đọc, giới hạn thời gian 15 giây, trả về tối đa 20 dòng đầu tiên) và submit_sql (nộp câu truy vấn kết thúc), với tối đa 12 lượt tương tác (phiên bản rút gọn từ không gian hành động của Spider-Agent [3]).")
    add_para(doc, "3.4 Hai kỹ thuật cải tiến trên nền Agent:")
    add_para(doc, "• Bảng tự kiểm (Pre-submit checklist): Yêu cầu agent đối chiếu 5 quy tắc bắt buộc trước khi nộp bài: (1) Đảm bảo mọi điều kiện trong câu hỏi đều có mặt trong truy vấn và không tự ý thêm bộ lọc ngoài yêu cầu; (2) Tính toán các đại lượng định nghĩa đúng từ các cột gốc; (3) Xác nhận dạng giá trị và đơn vị trên dữ liệu thật (chuỗi hay số, phân số thập phân hay phần trăm, định dạng ngày tháng, giá trị NULL, chính tả); (4) Phân biệt rõ số dòng với số thực thể phân biệt, tránh nhân bản dòng do ghép bảng (JOIN); (5) Đảm bảo đúng khuôn dạng đầu ra: đúng thứ tự cột, không tự làm tròn hay định dạng nếu không được yêu cầu, giữ nguyên các giá trị đồng hạng (ties).")
    add_para(doc, "• Bỏ phiếu ba lần (Vote of 3): Thực hiện giải độc lập 3 lần, thực thi 3 câu truy vấn nộp cuối cùng và chọn kết quả có số phiếu đồng thuận cao nhất.")
    add_para(doc, "3.5 Lớp kiểm soát an toàn và tính minh bạch: Mọi truy vấn chạy trên SQLite đều đi qua kết nối chỉ đọc (read-only), chỉ chấp nhận duy nhất một câu lệnh SELECT, đi kèm giới hạn thời gian ngặt nghèo. Mô hình không bao giờ thấy câu SQL chuẩn hay kết quả chuẩn trong bất kỳ cấu hình nào.")
    add_para(doc, f"3.6 Mô hình, Thực thi và Chi phí: Thí nghiệm so sánh bốn mô hình từ ba nhà cung cấp với đủ 500 câu hỏi mỗi lượt, tổng cộng {total_runs} lượt chạy hợp lệ: {meta_runs} lượt Meta trên hạ tầng đám mây Modal (CPU) gồm Muse Spark 1.3 (chế độ Contributor) và Muse Ember 1.0; {sonnet_runs} lượt Claude Sonnet 5.5 (mức high) qua Anthropic Messages API chạy cục bộ; và {gemini_runs} lượt Gemini 3.8 Flash (mức suy luận tích hợp high) chạy cục bộ qua gateway tương thích OpenAI. Một số cấu hình Meta được lặp lại 2 đến 3 lần; các cấu hình còn lại (gồm cả Claude Sonnet 5.5 và Gemini 3.8 Flash) có 1 lần chạy mỗi cấu hình. Chi phí ước tính áp dụng biểu giá công bố (USD trên 1 triệu token: input / cached input / output): Meta ngày 11/11/2026 [8] với Spark 1.3 Contributor là 0,10 / 0,002 / 0,20 và Ember 1.0 là 0,10 / 0,004 / 0,50; Anthropic ngày 01/12/2026 [9] với Claude Sonnet 5.5 là 2,00 / 0,10 / 10,00. Các token suy luận nội tại được tính theo giá output token.")

    # --------------------------------------------------------------------------
    # 6. KẾT QUẢ THỰC NGHIỆM (Results)
    # --------------------------------------------------------------------------
    add_heading(doc, "4. Kết quả thực nghiệm", level=1)

    # 6.1 Bảng kết quả tổng hợp
    add_heading(doc, "4.1 Bảng kết quả tổng hợp", level=2)
    add_para(doc, f"Bảng 1 tổng hợp {len(rows)} cấu hình thực nghiệm. Số liệu được kết xuất tự động từ log của các lượt chạy; phần trăm ghi một chữ số thập phân, chi phí USD ghi bốn chữ số thập phân, dùng dấu phẩy thập phân.")

    t1 = doc.add_table(rows=1, cols=10)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t1, color="B0B0B0", sz="4")
    set_row_header(t1.rows[0])
    set_row_cant_split(t1.rows[0])

    t1_widths = [Cm(2.3), Cm(2.8), Cm(1.3), Cm(0.8), Cm(1.2), Cm(1.5), Cm(2.2), Cm(1.2), Cm(1.0), Cm(1.3)]
    set_col_widths(t1, t1_widths)

    headers1 = [
        "Mô hình", "Phương pháp", "Mức suy luận", "Số lần chạy",
        "EX trung bình (%)", "Khoảng EX (%)", "Chi phí (USD/câu)",
        "Thời gian (s/câu)", "Lượt gọi/câu", "Biên Pareto"
    ]
    for c_idx, h_text in enumerate(headers1):
        cell = t1.rows[0].cells[c_idx]
        cell.text = h_text
        set_cell_properties(cell, fill="EAECEF", top=35, bottom=35, left=35, right=35)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=8.0, bold=True)

    variant_vi_map = {
        "One shot": "Viết một lần",
        "Self-repair": "Tự sửa lỗi",
        "Agent": "Agent khám phá",
        "Agent + checklist": "Agent + bảng tự kiểm",
        "Agent + checklist, vote of 3": "Agent + bảng tự kiểm, bỏ phiếu ba lần"
    }

    for r_data in rows:
        row_obj = t1.add_row()
        set_row_cant_split(row_obj)
        row_cells = row_obj.cells
        m_name = r_data["model"]
        v_name = variant_vi_map.get(r_data["variant"], r_data["variant"])
        eff = r_data["effort"]
        n_runs = r_data["runs"]
        ex_m = fmt_comma(r_data["ex_mean"], 1)
        ex_rng = f"{fmt_comma(r_data['ex_min'], 1)} - {fmt_comma(r_data['ex_max'], 1)}" if n_runs != "1" else fmt_comma(r_data["ex_mean"], 1)
        cost_str = fmt_comma(r_data["cost_usd_per_q"], 4) if r_data["cost_usd_per_q"] else "không quy ra chi phí được"
        sec_str = fmt_comma(r_data["sec_per_q"], 1)
        calls_str = fmt_comma(r_data["calls_per_q"], 1)
        front_raw = r_data["on_frontier"].strip().lower()
        front_str = "Có" if front_raw == "yes" else "Không" if front_raw == "no" else "Không áp dụng"

        vals = [m_name, v_name, eff, n_runs, ex_m, ex_rng, cost_str, sec_str, calls_str, front_str]
        for c_idx, val in enumerate(vals):
            row_cells[c_idx].text = val
            fill = "F0F7FF" if front_str == "Có" else "FFFFFF"
            set_cell_properties(row_cells[c_idx], fill=fill, top=25, bottom=25, left=35, right=35)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx in [0, 1] else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                is_front_col = (front_str == "Có" and c_idx == 9)
                set_run_font(r, size=7.5, bold=is_front_col, color=RGBColor(0, 100, 0) if is_front_col else None)

    add_caption(doc, "Bảng 1", f"Kết quả thực nghiệm toàn phần của {len(rows)} cấu hình trên benchmark BIRD Mini-Dev (SQLite).",
                "Số liệu được trích xuất tự động từ kết quả chạy 500 câu hỏi mỗi lượt. Các cấu hình có từ 2 lần chạy trở lên hiển thị trung bình cộng kèm khoảng giá trị cực tiểu đến cực đại.")

    # 6.2 Mức độ tương tác (Figure 1)
    add_heading(doc, "4.2 Tương tác với database là đòn bẩy chính", level=2)
    add_para(doc, (
        f"Kết quả trên Hình 1 cho thấy việc trao quyền tương tác với database mang lại mức tăng độ chính xác thực thi lớn nhất trong các yếu tố được thử, trên cả hai mô hình Meta. "
        f"Đối với Muse Ember 1.0 ở mức suy luận medium, EX tăng từ {fmt_pct(row_ember_fix_med['ex_mean'])} ({row_ember_fix_med['runs']} lần chạy, khoảng {fmt_pct(row_ember_fix_med['ex_min'])} đến {fmt_pct(row_ember_fix_med['ex_max'])}) ở phương pháp Viết một lần lên {fmt_pct(row_ember_ref_med['ex_mean'])} ({row_ember_ref_med['runs']} lần chạy, khoảng {fmt_pct(row_ember_ref_med['ex_min'])} đến {fmt_pct(row_ember_ref_med['ex_max'])}) ở Tự sửa lỗi, và đạt {fmt_pct(row_ember_agt_med['ex_mean'])} ({row_ember_agt_med['runs']} lần chạy, khoảng {fmt_pct(row_ember_agt_med['ex_min'])} đến {fmt_pct(row_ember_agt_med['ex_max'])}) ở Agent khám phá. "
        f"Xu hướng tương tự diễn ra trên Muse Spark 1.3: từ {fmt_pct(row_spark_fix_med['ex_mean'])} ({row_spark_fix_med['runs']} lần chạy, khoảng {fmt_pct(row_spark_fix_med['ex_min'])} đến {fmt_pct(row_spark_fix_med['ex_max'])}) ở Viết một lần lên {fmt_pct(row_spark_ref_med['ex_mean'])} ({row_spark_ref_med['runs']} lần chạy) ở Tự sửa lỗi và đạt {fmt_pct(row_spark_agt_med['ex_mean'])} ({row_spark_agt_med['runs']} lần chạy) ở Agent khám phá. "
        f"Như vậy, cả Spark và Ember đều tăng thêm khoảng 15 đến 16 điểm phần trăm khi chuyển từ chế độ viết một lần sang agent khám phá."
    ))

    p_img1 = doc.add_paragraph()
    p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img1.paragraph_format.space_before = Pt(3)
    p_img1.paragraph_format.space_after = Pt(2)
    p_img1.paragraph_format.keep_with_next = True
    doc.add_picture(str(FIGURES_DIR / "fig1_accuracy_by_method.png"), width=Cm(14.5))
    add_caption(doc, "Hình 1", "Tương tác với database giúp tăng mạnh ở mô hình giá rẻ (+15 đến 16 điểm) nhưng biên tăng thu hẹp ở mô hình đầu bảng.",
                f"Độ chính xác thực thi EX (%) qua bốn phương pháp trên Muse Spark 1.3, Muse Ember 1.0, Gemini 3.8 Flash (high) và Claude Sonnet 5.5 (high). Các phương pháp Viết một lần, Tự sửa lỗi và Agent khám phá dùng mức suy luận medium cho Spark và Ember; riêng Agent + bảng tự kiểm dùng mức low cho Spark và Ember (Gemini dùng mức tích hợp sẵn; Claude Sonnet 5.5 dùng mức high). Thanh sai số biểu diễn khoảng min đến max cho các cấu hình có hơn 1 lần chạy ({row_spark_fix_med['runs']} lần cho Spark viết một lần; {row_ember_fix_med['runs']} lần cho Ember viết một lần, tự sửa lỗi, agent; {row_ember_chk_low['runs']} lần cho Ember agent + bảng tự kiểm; các cấu hình còn lại: 1 lần chạy).")

    # 6.3 Mức suy luận (Figure 3)
    add_heading(doc, "4.3 Mức suy luận (reasoning effort) là đòn bẩy yếu", level=2)
    add_para(doc, (
        f"Khác với vai trò quyết định của việc tương tác với dữ liệu, việc tăng mức suy luận (reasoning effort) cải thiện ít hơn nhiều trong khi làm tăng chi phí. "
        f"Trên Hình 2, với phương pháp Viết một lần khi nâng mức suy luận từ low lên medium và high, Muse Spark 1.3 đạt lần lượt {fmt_pct(row_spark_fix_low['ex_mean'])} ({row_spark_fix_low['runs']} lần chạy), {fmt_pct(row_spark_fix_med['ex_mean'])} ({row_spark_fix_med['runs']} lần chạy) và {fmt_pct(row_spark_fix_hi['ex_mean'])} ({row_spark_fix_hi['runs']} lần chạy). "
        f"Muse Ember 1.0 ở phương pháp Viết một lần đạt {fmt_pct(row_ember_fix_low['ex_mean'])} ({row_ember_fix_low['runs']} lần chạy), {fmt_pct(row_ember_fix_med['ex_mean'])} ({row_ember_fix_med['runs']} lần chạy) và {fmt_pct(row_ember_fix_hi['ex_mean'])} ({row_ember_fix_hi['runs']} lần chạy) tại các mức tương ứng. "
        f"Đối với Ember Agent khám phá, tăng mức suy luận từ medium sang high và max cho độ chính xác gần như bão hòa: đạt {fmt_pct(row_ember_agt_med['ex_mean'])} ({row_ember_agt_med['runs']} lần chạy), {fmt_pct(row_ember_agt_hi['ex_mean'])} ({row_ember_agt_hi['runs']} lần chạy) và tụt nhẹ còn {fmt_pct(row_ember_agt_max['ex_mean'])} ({row_ember_agt_max['runs']} lần chạy) ở mức max, trong khi chi phí mỗi câu hỏi tăng từ {fmt_usd(row_ember_agt_med['cost_usd_per_q'])} lên {fmt_usd(row_ember_agt_max['cost_usd_per_q'])}."
    ))

    p_img3 = doc.add_paragraph()
    p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img3.paragraph_format.space_before = Pt(3)
    p_img3.paragraph_format.space_after = Pt(2)
    p_img3.paragraph_format.keep_with_next = True
    doc.add_picture(str(FIGURES_DIR / "fig2_effort.png"), width=Cm(14.5))
    add_caption(doc, "Hình 2", "Nâng mức suy luận làm tăng độ chính xác ít hơn nhiều so với cho mô hình tương tác với database.",
                "Diễn biến EX (%) theo năm mức suy luận (minimal, low, medium, high, max) trên bốn chuỗi cấu hình. Với Viết một lần, mỗi nấc suy luận thêm khoảng 1 đến 2 điểm; với Agent khám phá, EX dao động quanh 80% khi mức suy luận tăng từ medium lên max. Số lần chạy tương ứng từng điểm được thể hiện chi tiết trong Bảng 1.")

    # 6.4 Cơ chế tự sửa lỗi
    add_heading(doc, "4.4 Hiệu quả của cơ chế tự sửa lỗi", level=2)
    sonnet_ref_note = ""
    if sonnet_ref_cfg is not None and row_sonnet_ref is not None:
        sonnet_ref_note = (
            f" Trên Claude Sonnet 5.5 (high, 1 lần chạy), câu trả lời đầu tiên đã đúng {fmt_pct(sonnet_ref_cfg['refine_first_answer_ex']['mean'])}, chỉ có {int(sonnet_ref_cfg['repairs_tried_per_run'])} câu gặp lỗi/rỗng cần sửa và mô hình sửa đúng cả {int(sonnet_ref_cfg['repairs_fixed_per_run'])}/{int(sonnet_ref_cfg['repairs_tried_per_run'])} câu, đưa kết quả lên {fmt_pct(row_sonnet_ref['ex_mean'])}."
        )
    add_para(doc, (
        f"So sánh theo cặp trên chính các lượt chạy của phương pháp Tự sửa lỗi cho thấy phản hồi thực thi sửa được một phần các lỗi lộ ra khi chạy thử (lỗi thực thi, kết quả rỗng). "
        f"Với Muse Ember 1.0 ({row_ember_ref_med['runs']} lần chạy ở mức medium), câu trả lời đầu tiên trước khi sửa đạt trung bình {fmt_pct(ember_ref_cfg['refine_first_answer_ex']['mean'])}, và câu trả lời cuối cùng sau sửa đạt {fmt_pct(row_ember_ref_med['ex_mean'])}; trung bình mỗi lượt chạy 500 câu có {fmt_comma(ember_ref_cfg['repairs_tried_per_run'], 1)} câu hỏi phải sửa và {fmt_comma(ember_ref_cfg['repairs_fixed_per_run'], 0)} câu trong số đó kết thúc đúng. "
        f"Với Muse Spark 1.3 ({row_spark_ref_med['runs']} lần chạy ở mức medium), kết quả ban đầu là {fmt_pct(spark_ref_cfg['refine_first_answer_ex']['mean'])} và kết quả cuối cùng nâng lên {fmt_pct(row_spark_ref_med['ex_mean'])}, trong đó {int(spark_ref_cfg['repairs_fixed_per_run'])} trên tổng số {int(spark_ref_cfg['repairs_tried_per_run'])} câu hỏi được sửa đã trở thành đáp án chính xác."
        + sonnet_ref_note
    ))

    # 6.5 Bảng tự kiểm và bỏ phiếu
    add_heading(doc, "4.5 Đóng góp của bảng tự kiểm và cơ chế bỏ phiếu ba lần", level=2)
    add_para(doc, (
        f"Bảng tự kiểm mang lại lợi ích rõ rệt cho Muse Ember 1.0: ở mức suy luận medium, cấu hình Agent thuần đạt {fmt_pct(row_ember_agt_med['ex_mean'])} ({row_ember_agt_med['runs']} lần chạy, khoảng {fmt_pct(row_ember_agt_med['ex_min'])} đến {fmt_pct(row_ember_agt_med['ex_max'])}) được nâng lên {fmt_pct(row_ember_chk_med['ex_mean'])} ({row_ember_chk_med['runs']} lần chạy, khoảng {fmt_pct(row_ember_chk_med['ex_min'])} đến {fmt_pct(row_ember_chk_med['ex_max'])}) khi bổ sung bảng tự kiểm, với chi phí gần như tương đương ({fmt_usd(row_ember_chk_med['cost_usd_per_q'])} so với {fmt_usd(row_ember_agt_med['cost_usd_per_q'])}). "
        f"Đáng chú ý, tại mức suy luận low, Ember Agent + bảng tự kiểm đạt {fmt_pct(row_ember_chk_low['ex_mean'])} ({row_ember_chk_low['runs']} lần chạy, khoảng {fmt_pct(row_ember_chk_low['ex_min'])} đến {fmt_pct(row_ember_chk_low['ex_max'])}) và có chi phí rẻ hơn ({fmt_usd(row_ember_chk_low['cost_usd_per_q'])}/câu); ngược lại, khi hạ xuống minimal, EX giảm còn {fmt_pct(row_ember_chk_min['ex_mean'])} ({row_ember_chk_min['runs']} lần chạy). "
        f"Trên Muse Spark 1.3, hiệu quả của bảng tự kiểm chưa thể hiện rõ trong lần chạy duy nhất hiện có: Agent + bảng tự kiểm mức low đạt {fmt_pct(row_spark_chk_low['ex_mean'])} ({row_spark_chk_low['runs']} lần chạy) so với Agent thuần mức medium đạt {fmt_pct(row_spark_agt_med['ex_mean'])} ({row_spark_agt_med['runs']} lần chạy); tuy nhiên do khác nhau về mức suy luận nên đây chưa phải là phép đối chiếu ngang hàng. "
        f"Mục 4.9 so sánh lại ở cùng mức low: trên Mini-Dev {HP['md_sentence']}, nhưng trên bộ câu hỏi độc lập {HP['ac_sentence']}."
    ))
    add_para(doc, (
        f"Đối với kỹ thuật Bỏ phiếu ba lần (Vote of 3) trên Ember Agent + bảng tự kiểm (medium, {row_ember_vote['runs']} lần chạy), độ chính xác chỉ đạt {fmt_pct(row_ember_vote['ex_mean'])}, tương đương cấu hình đơn lẻ ở mức low nhưng đẩy chi phí lên {fmt_usd(row_ember_vote['cost_usd_per_q'])} và thời gian lên {fmt_sec(row_ember_vote['sec_per_q'])} cho mỗi câu hỏi (khoảng gấp 3 lần chi phí của một lượt chạy đơn ở mức low). Nguyên nhân là trong 387 trên tổng số 500 câu hỏi, cả ba lượt giải độc lập đều đã đồng thuận chung một kết quả nên cơ chế bỏ phiếu không mang lại giá trị gia tăng tương xứng với chi phí."
    ))

    # 6.6 Spark vs Ember
    add_heading(doc, "4.6 So sánh Muse Spark 1.3 và Muse Ember 1.0", level=2)
    add_para(doc, (
        f"Ở mức suy luận medium, Muse Ember 1.0 có EX cao hơn Muse Spark 1.3 trong ba phương pháp được đối chiếu (Viết một lần: {fmt_pct(row_ember_fix_med['ex_mean'])} so với {fmt_pct(row_spark_fix_med['ex_mean'])}; Tự sửa lỗi: {fmt_pct(row_ember_ref_med['ex_mean'])} so với {fmt_pct(row_spark_ref_med['ex_mean'])}; Agent khám phá: {fmt_pct(row_ember_agt_med['ex_mean'])} so với {fmt_pct(row_spark_agt_med['ex_mean'])}). "
        f"Chi phí mỗi câu hỏi của Ember cao hơn Spark một chút ({fmt_usd(row_ember_agt_med['cost_usd_per_q'])} so với {fmt_usd(row_spark_agt_med['cost_usd_per_q'])} USD ở cấu hình Agent mức medium), nhưng Ember xử lý nhanh hơn nhiều (cùng cấu hình đó, Ember mất {fmt_sec(row_ember_agt_med['sec_per_q'])}/câu so với {fmt_sec(row_spark_agt_med['sec_per_q'])}/câu của Spark). "
        f"Điểm cần lưu ý là bậc Contributor của Spark bị giới hạn tốc độ chung ở mức 150 yêu cầu mỗi phút cho toàn bộ tài khoản, do đó thời gian thực thi đo được của Spark bao gồm cả thời gian chờ phân phối lại luồng gọi API."
    ))

    # 6.7 Gemini 3.8 Flash và Claude Sonnet 5.5
    add_heading(doc, "4.7 Kết quả bổ sung: Gemini 3.8 Flash (high) và Claude Sonnet 5.5 (high)", level=2)
    if row_gemini_fix is not None:
        g_fix_str = (
            f"Với cấu hình Viết một lần (mức suy luận tích hợp high), Gemini 3.8 Flash đạt độ chính xác thực thi EX là {fmt_pct(row_gemini_fix['ex_mean'])} ({row_gemini_fix['runs']} lần chạy), thời gian trung bình {fmt_sec(row_gemini_fix['sec_per_q'])}/câu với {fmt_comma(row_gemini_fix['calls_per_q'], 1)} lượt gọi mô hình/câu."
        )
    else:
        g_fix_str = "Cấu hình Viết một lần của Gemini 3.8 Flash hiện tại [đang chạy, sẽ bổ sung]."

    if row_gemini_chk is not None:
        g_chk_str = (
            f" Khi chuyển sang cấu hình Agent + bảng tự kiểm, Gemini 3.8 Flash đạt {fmt_pct(row_gemini_chk['ex_mean'])} ({row_gemini_chk['runs']} lần chạy), tăng thêm {fmt_comma(float(row_gemini_chk['ex_mean']) - float(row_gemini_fix['ex_mean']), 1)} điểm phần trăm so với Viết một lần, tiêu tốn trung bình {fmt_sec(row_gemini_chk['sec_per_q'])}/câu, {fmt_comma(row_gemini_chk['calls_per_q'], 1)} lượt gọi mô hình và {fmt_comma(row_gemini_chk['sql_runs_per_q'], 1)} lần thực thi SQL cho mỗi câu hỏi."
        )
    else:
        g_chk_str = " Cấu hình Agent + bảng tự kiểm của Gemini 3.8 Flash hiện tại [đang chạy, sẽ bổ sung]."

    add_para(doc, (
        f"Gemini 3.8 Flash (high). Mô hình Gemini 3.8 Flash (mã ag/gemini-3.8-flash-high) được truy cập qua gateway cục bộ tương thích OpenAI của nhóm nghiên cứu. Do gateway tự động chèn thêm khoảng 2.000 token dẫn nhập vào mỗi lần gọi và thuê bao sử dụng không tính phí theo từng token, chi phí của mô hình này được ghi nhận là 'không quy ra chi phí được' và không đặt lên đường biên Pareto. Ngoài ra, thời gian mỗi câu hỏi phản ánh việc chạy 48 luồng song song qua 10 tài khoản trên máy cục bộ, nên không thể so sánh trực tiếp về tốc độ với các lượt chạy của Meta trên Modal. "
        + g_fix_str + g_chk_str
    ))

    if all(x is not None for x in (row_sonnet_fix, row_sonnet_ref, row_sonnet_agt, row_sonnet_chk)):
        add_para(doc, (
            f"Claude Sonnet 5.5 (high). Để kiểm chứng liệu lợi ích từ tương tác có giữ nguyên trên một mô hình suy luận đầu bảng hay không, nhóm chạy đủ cả bốn phương pháp với Claude Sonnet 5.5 (mức suy luận high, Anthropic Messages API, 1 lần chạy mỗi phương pháp trên đủ 500 câu, 0 lỗi API). "
            f"Kết quả: Viết một lần đạt {fmt_pct(row_sonnet_fix['ex_mean'])} ({fmt_usd(row_sonnet_fix['cost_usd_per_q'])}/câu, {fmt_sec(row_sonnet_fix['sec_per_q'])}/câu); "
            f"Tự sửa lỗi đạt {fmt_pct(row_sonnet_ref['ex_mean'])} ({fmt_usd(row_sonnet_ref['cost_usd_per_q'])}/câu, {fmt_sec(row_sonnet_ref['sec_per_q'])}/câu, trung bình 1,01 lượt gọi/câu); "
            f"Agent khám phá đạt {fmt_pct(row_sonnet_agt['ex_mean'])} ({fmt_usd(row_sonnet_agt['cost_usd_per_q'])}/câu, {fmt_sec(row_sonnet_agt['sec_per_q'])}/câu); "
            f"và Agent + bảng tự kiểm đạt {fmt_pct(row_sonnet_chk['ex_mean'])} ({fmt_usd(row_sonnet_chk['cost_usd_per_q'])}/câu, {fmt_sec(row_sonnet_chk['sec_per_q'])}/câu, 0 lỗi thực thi và 0 timeout). "
            f"Khác biệt lớn so với hai mô hình Meta là biên tăng từ Agent thu hẹp mạnh: so sánh ghép cặp theo từng câu (bootstrap 95% CI) cho thấy Viết một lần lên Tự sửa lỗi là +1,6 điểm (−0,8 đến +4,0), lên Agent + bảng tự kiểm là +2,0 điểm (−1,2 đến +5,0), còn Tự sửa lỗi sang Agent (−0,2 điểm, −3,2 đến +3,0) hay Agent + bảng tự kiểm (+0,4 điểm, −2,6 đến +3,4) đều cắt qua 0. "
            f"Trong khi đó, Agent trên Sonnet 5.5 làm chi phí tăng hơn gấp đôi ({fmt_usd(row_sonnet_ref['cost_usd_per_q'])} lên {fmt_usd(row_sonnet_chk['cost_usd_per_q'])}/câu) và thời gian gần gấp ba lần. Như vậy, ở mô hình đầu bảng, Tự sửa lỗi là phương án hợp lý hơn Agent đầy đủ."
        ))

    # 6.8 Vị trí tương quan với bảng công bố BIRD
    add_heading(doc, "4.8 Vị trí tương quan với bảng công bố chuẩn của BIRD", level=2)
    add_para(doc, "Bảng 2 đối chiếu kết quả thu được với bảng công bố chính thức của nhóm tác giả BIRD trên cùng bộ câu hỏi SQLite và cùng prompt cố định.")

    t2 = doc.add_table(rows=1, cols=3)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t2, color="B0B0B0", sz="4")
    set_row_header(t2.rows[0])
    set_row_cant_split(t2.rows[0])

    t2_widths = [Cm(6.2), Cm(2.5), Cm(6.9)]
    set_col_widths(t2, t2_widths)

    h2 = ["Mô hình / Cấu hình", "Độ chính xác EX (%)", "Nguồn và Phương pháp"]
    for c_idx, h_text in enumerate(h2):
        t2.rows[0].cells[c_idx].text = h_text
        set_cell_properties(t2.rows[0].cells[c_idx], fill="EAECEF", top=35, bottom=35, left=45, right=45)
        p = t2.rows[0].cells[c_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 1 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=8.5, bold=True)

    baselines_data = [
        ("Trần thực nghiệm (Empirical Upper Bound)", "99,6", "Bảng công bố BIRD Mini-Dev (hợp các mô hình)"),
        (f"Claude Sonnet 5.5 (Agent + bảng tự kiểm, high)", fmt_comma(row_sonnet_chk["ex_mean"], 1), f"Thực nghiệm của nhóm (Agent nhiều lượt gọi, {row_sonnet_chk['runs']} lần chạy)"),
        (f"Claude Sonnet 5.5 (Tự sửa lỗi, high)", fmt_comma(row_sonnet_ref["ex_mean"], 1), f"Thực nghiệm của nhóm (Tự sửa lỗi, {row_sonnet_ref['runs']} lần chạy)"),
        ("Claude Opus 5.5", "90,0", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        (f"Claude Sonnet 5.5 (Viết một lần, high)", fmt_comma(row_sonnet_fix["ex_mean"], 1), f"Thực nghiệm của nhóm (Viết một lần, {row_sonnet_fix['runs']} lần chạy)"),
        ("GPT-6.1 Sol", "88,0", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        ("Claude Sonnet 5.5", "86,6", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        (f"Muse Ember 1.0 (Agent + bảng tự kiểm, low)", fmt_comma(row_ember_chk_low["ex_mean"], 1), f"Thực nghiệm của nhóm (Agent nhiều lượt gọi, {row_ember_chk_low['runs']} lần chạy)"),
        (f"Gemini 3.8 Flash (Agent + bảng tự kiểm)", fmt_comma(row_gemini_chk["ex_mean"], 1) if row_gemini_chk else "[đang chạy, sẽ bổ sung]", f"Thực nghiệm của nhóm (Agent nhiều lượt gọi, {row_gemini_chk['runs'] if row_gemini_chk else 1} lần chạy)"),
        (f"Muse Ember 1.0 (Agent khám phá, medium)", fmt_comma(row_ember_agt_med["ex_mean"], 1), f"Thực nghiệm của nhóm (Agent nhiều lượt gọi, {row_ember_agt_med['runs']} lần chạy)"),
        (f"Gemini 3.8 Flash (Viết một lần)", fmt_comma(row_gemini_fix["ex_mean"], 1) if row_gemini_fix else "[đang chạy, sẽ bổ sung]", f"Thực nghiệm của nhóm (Viết một lần, {row_gemini_fix['runs'] if row_gemini_fix else 1} lần chạy)"),
        (f"Muse Ember 1.0 (Tự sửa lỗi, medium)", fmt_comma(row_ember_ref_med["ex_mean"], 1), f"Thực nghiệm của nhóm (Tự sửa lỗi, {row_ember_ref_med['runs']} lần chạy)"),
        ("Qwen3.8-Flash-Next", "70,2", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        (f"Muse Ember 1.0 (Viết một lần, medium)", fmt_comma(row_ember_fix_med["ex_mean"], 1), f"Thực nghiệm của nhóm (Viết một lần, {row_ember_fix_med['runs']} lần chạy)"),
        ("DeepSeek-V4.1-Flash", "61,0", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        (f"Muse Spark 1.3 (Viết một lần, medium)", fmt_comma(row_spark_fix_med["ex_mean"], 1), f"Thực nghiệm của nhóm (Viết một lần, {row_spark_fix_med['runs']} lần chạy)"),
        ("Claude Haiku 5.5", "59,6", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        ("GPT-6 Luna", "54,0", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
        ("GLM-5.3", "51,4", "Bảng công bố BIRD Mini-Dev (Viết một lần)"),
    ]

    for m_lbl, sc_lbl, src_lbl in baselines_data:
        row_obj = t2.add_row()
        set_row_cant_split(row_obj)
        row_c = row_obj.cells
        row_c[0].text = m_lbl
        row_c[1].text = sc_lbl
        row_c[2].text = src_lbl
        is_ours = "Thực nghiệm của nhóm" in src_lbl
        fill = "F0F7FF" if is_ours else "FFFFFF"
        for c_idx in range(3):
            set_cell_properties(row_c[c_idx], fill=fill, top=25, bottom=25, left=45, right=45)
            p = row_c[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx == 1 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                is_best = "Ember 1.0 (Agent + bảng tự kiểm, low)" in m_lbl
                set_run_font(r, size=8.0, bold=is_best, color=RGBColor(160, 50, 0) if is_best else None)

    add_caption(doc, "Bảng 2", "Đối chiếu điểm số với bảng công bố chuẩn BIRD Mini-Dev (SQLite).",
                "Các dòng nền xanh nhạt là kết quả tự đo của nhóm. Lưu ý rằng các cấu hình Agent và Tự sửa lỗi sử dụng nhiều lượt gọi mô hình kết hợp thực thi SQL, trong khi các điểm số công bố trên thẻ dữ liệu là kết quả Viết một lần.")

    gemini_pos_text = (
        f"Gemini 3.8 Flash ({fmt_pct(row_gemini_fix['ex_mean'])}) cao hơn Qwen3.8-Flash-Next, còn Claude Sonnet 5.5 ở mức suy luận high do nhóm tự đo đạt {fmt_pct(row_sonnet_fix['ex_mean'])} (nhỉnh hơn mức công bố 86,6% nhờ cấu hình suy luận high)."
        if row_gemini_fix else "trong khi cấu hình Gemini đang được bổ sung."
    )
    add_para(doc, (
        f"Ở chế độ Viết một lần (cùng điều kiện so sánh một lượt gọi), Muse Spark 1.3 ({fmt_pct(row_spark_fix_med['ex_mean'])}) xếp ngang cạnh DeepSeek-V4.1-Flash (61,0%), Muse Ember 1.0 ({fmt_pct(row_ember_fix_med['ex_mean'])}) đứng giữa Qwen3.8-Flash-Next (70,2%) và DeepSeek-V4.1-Flash, {gemini_pos_text} "
        f"Khi áp dụng Agent và bảng tự kiểm, mô hình giá rẻ Muse Ember 1.0 đạt {fmt_pct(row_ember_chk_low['ex_mean'])}, thu hẹp đáng kể khoảng cách tới các mô hình đầu bảng, trong khi Claude Sonnet 5.5 Tự sửa lỗi và Agent + bảng tự kiểm đạt {fmt_pct(row_sonnet_ref['ex_mean'])} đến {fmt_pct(row_sonnet_chk['ex_mean'])} (ngang và nhỉnh hơn điểm Viết một lần của Claude Opus 5.5 ở mức 90,0%). Dù đây là phép đối chiếu giữa phương pháp nhiều lượt gọi và một lượt gọi, kết quả làm rõ hai chiều đánh đổi: thiết kế tương tác giúp mô hình cỡ vừa tiến sát nhóm đầu bảng với chi phí rất thấp, còn trên mô hình đầu bảng biên lợi ích nhỏ hơn nhiều."
    ))

    add_heldout_section(doc, row_ember_chk_low)

    # --------------------------------------------------------------------------
    # 7. PHÂN TÍCH LỖI (Error Analysis)
    # --------------------------------------------------------------------------
    add_heading(doc, "5. Phân tích lỗi chi tiết", level=1)
    add_para(doc, (
        "Nhóm phân loại toàn bộ câu trả lời sai của một lần chạy Viết một lần (177 câu sai trên 500 câu) và một lần chạy Agent khám phá (97 câu sai trên 500 câu) trên cùng mô hình Muse Ember 1.0. Việc phân loại được làm tự động: chạy lại câu SQL dự đoán và câu SQL chuẩn trên máy rồi so sánh hai tập kết quả (thừa hay thiếu dòng, thừa cột, chỉ lệch chữ số cuối, rỗng, lỗi thực thi, quá thời gian). Nhóm 'sai logic hoặc hiểu sai câu hỏi' là phần còn lại sau khi loại các dạng trên; các ví dụ nêu bên dưới được đọc từ một số câu thuộc nhóm này. Bảng 4 tổng hợp kết quả theo 8 nhóm."
    ))

    t3 = doc.add_table(rows=1, cols=4)
    t3.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t3, color="B0B0B0", sz="4")
    set_row_header(t3.rows[0])
    set_row_cant_split(t3.rows[0])

    t3_widths = [Cm(8.5), Cm(2.3), Cm(2.4), Cm(2.4)]
    set_col_widths(t3, t3_widths)

    h3 = ["Nhóm nguyên nhân lỗi", "Viết một lần (câu)", "Agent khám phá (câu)", "Thay đổi"]
    for c_idx, h_text in enumerate(h3):
        t3.rows[0].cells[c_idx].text = h_text
        set_cell_properties(t3.rows[0].cells[c_idx], fill="EAECEF", top=35, bottom=35, left=45, right=45)
        p = t3.rows[0].cells[c_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=8.5, bold=True)

    errors_data = [
        ("Sai logic hoặc sai suy diễn (ví dụ tự thêm điều kiện lọc, nhầm ngưỡng tỉ lệ)", "116", "75", "-41"),
        ("Kết quả rỗng (empty result)", "15", "2", "-13"),
        ("Dư thừa dòng kết quả (extra rows)", "13", "0", "-13"),
        ("Lệch chữ số thập phân cuối hoặc lệch đếm 1 đến 2 đơn vị", "12", "13", "+1"),
        ("Lỗi thực thi cú pháp SQL (execution error)", "7", "1", "-6"),
        ("Quá thời gian chờ (time-out > 30 s)", "7", "1", "-6"),
        ("Trả về tập con thiếu dòng so với đáp án chuẩn", "6", "4", "-2"),
        ("Thừa cột so với yêu cầu", "1", "1", "0"),
        ("Tổng số câu trả lời sai", "177", "97", "-80"),
    ]

    for cat_name, cnt_fix, cnt_agt, diff_str in errors_data:
        row_obj = t3.add_row()
        set_row_cant_split(row_obj)
        row_c = row_obj.cells
        row_c[0].text = cat_name
        row_c[1].text = cnt_fix
        row_c[2].text = cnt_agt
        row_c[3].text = diff_str
        is_total = "Tổng số" in cat_name
        fill = "F2F2F2" if is_total else "FFFFFF"
        for c_idx in range(4):
            set_cell_properties(row_c[c_idx], fill=fill, top=25, bottom=25, left=45, right=45)
            p = row_c[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                set_run_font(r, size=8.0, bold=is_total)

    add_caption(doc, "Bảng 4", "Phân tích phân bố lỗi giữa Viết một lần và Agent khám phá trên Muse Ember 1.0.",
                "Phân loại tự động 177 câu sai của 1 lần chạy Viết một lần và 97 câu sai của 1 lần chạy Agent khám phá trên 500 câu hỏi BIRD Mini-Dev, bằng cách so sánh tập kết quả của câu SQL dự đoán với tập kết quả của câu SQL chuẩn.")

    add_para(doc, (
        f"Kết quả phân loại cho thấy tương tác với CSDL giải quyết hai nhóm vấn đề cốt lõi: thứ nhất, nó giảm các lỗi hiển hiện khi thực thi (nhóm kết quả rỗng, lỗi thực thi và quá thời gian chờ giảm mạnh từ tổng cộng 29 câu xuống còn 4 câu); thứ hai, nó giảm lỗi logic từ 116 câu xuống còn 75 câu, một phần nhờ mô hình xem được dạng lưu trữ thực tế của cột dữ liệu (ví dụ phân biệt giá trị dạng phân số từ 0 đến 1 với phần trăm). Tuy nhiên, còn 13 câu sai của Agent được xếp vào nhóm lệch chữ số thập phân cuối hoặc chênh lệch 1 đến 2 đơn vị đếm. Nhóm này vẫn được tính là sai theo EX; cần đối chiếu từng câu trước khi kết luận về tính đúng đắn ngữ nghĩa. Tính tổng hợp trên toàn bộ {total_runs} lượt chạy hợp lệ, có {solved_any} trên tổng số 500 câu hỏi đã được giải đúng ít nhất một lần bởi một cấu hình thực nghiệm."
    ))

    # --------------------------------------------------------------------------
    # 8. LỰA CHỌN CẤU HÌNH VÀ ĐÁNH ĐỔI PARETO (Figure 2)
    # --------------------------------------------------------------------------
    add_heading(doc, "6. Lựa chọn cấu hình trên đường biên chi phí và độ chính xác", level=1)
    priced_rows = [r for r in rows if r["cost_usd_per_q"] and float(r["cost_usd_per_q"]) > 0]
    frontier_rows = [r for r in priced_rows if r["on_frontier"].strip().lower() == "yes"]
    add_para(doc, (
        f"Hình 3 biểu diễn quan hệ giữa chi phí ước tính mỗi câu hỏi (USD) và độ chính xác thực thi EX (%) cho {len(priced_rows)} cấu hình có biểu giá của ba mô hình (Muse Spark 1.3, Muse Ember 1.0 và Claude Sonnet 5.5). Đường nét đứt là đường biên Pareto gồm {len(frontier_rows)} cấu hình không bị chi phối: "
        f"(1) Spark Viết một lần, low ({fmt_pct(row_spark_fix_low['ex_mean'])}, {fmt_usd(row_spark_fix_low['cost_usd_per_q'])}); "
        f"(2) Spark Tự sửa lỗi, medium ({fmt_pct(row_spark_ref_med['ex_mean'])}, {fmt_usd(row_spark_ref_med['cost_usd_per_q'])}); "
        f"(3) Ember Tự sửa lỗi, medium ({fmt_pct(row_ember_ref_med['ex_mean'])}, {fmt_usd(row_ember_ref_med['cost_usd_per_q'])}); "
        f"(4) Ember Agent + bảng tự kiểm, minimal ({fmt_pct(row_ember_chk_min['ex_mean'])}, {fmt_usd(row_ember_chk_min['cost_usd_per_q'])}); "
        f"(5) Ember Agent + bảng tự kiểm, low ({fmt_pct(row_ember_chk_low['ex_mean'])}, {fmt_usd(row_ember_chk_low['cost_usd_per_q'])}); "
        f"(6) Claude Sonnet 5.5 Viết một lần, high ({fmt_pct(row_sonnet_fix['ex_mean'])}, {fmt_usd(row_sonnet_fix['cost_usd_per_q'])}); "
        f"(7) Claude Sonnet 5.5 Tự sửa lỗi, high ({fmt_pct(row_sonnet_ref['ex_mean'])}, {fmt_usd(row_sonnet_ref['cost_usd_per_q'])}); và "
        f"(8) Claude Sonnet 5.5 Agent + bảng tự kiểm, high ({fmt_pct(row_sonnet_chk['ex_mean'])}, {fmt_usd(row_sonnet_chk['cost_usd_per_q'])})."
    ))

    p_img2 = doc.add_paragraph()
    p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img2.paragraph_format.space_before = Pt(3)
    p_img2.paragraph_format.space_after = Pt(2)
    p_img2.paragraph_format.keep_with_next = True
    doc.add_picture(str(FIGURES_DIR / "fig3_accuracy_vs_cost.png"), width=Cm(14.5))
    add_caption(doc, "Hình 3", "Muse Ember 1.0 (Agent + bảng tự kiểm, low) là điểm cân bằng chi phí; Claude Sonnet 5.5 (Tự sửa lỗi, high) mở rộng đầu trên của đường biên với chi phí gấp khoảng 7 lần.",
                f"Quan hệ giữa chi phí ước tính mỗi câu hỏi (USD, trục hoành thang logarit) và độ chính xác thực thi EX (%) cho {len(priced_rows)} cấu hình có biểu giá của Muse Spark 1.3, Muse Ember 1.0 và Claude Sonnet 5.5. Đường nét đứt nối các cấu hình không bị chi phối. Điểm khoanh tròn đỏ là cấu hình cân bằng chi phí được chọn ({fmt_pct(row_ember_chk_low['ex_mean'])}, trung bình {row_ember_chk_low['runs']} lần chạy); đầu trên của đường biên là Claude Sonnet 5.5 Tự sửa lỗi ({fmt_pct(row_sonnet_ref['ex_mean'])}, {fmt_usd(row_sonnet_ref['cost_usd_per_q'])}) và Agent + bảng tự kiểm ({fmt_pct(row_sonnet_chk['ex_mean'])}, {fmt_usd(row_sonnet_chk['cost_usd_per_q'])}).")

    add_para(doc, (
        f"Cấu hình đề xuất cân bằng chi phí: Nhóm giữ cấu hình Muse Ember 1.0, Agent + bảng tự kiểm, mức suy luận low. "
        f"Cấu hình này đạt độ chính xác {fmt_pct(row_ember_chk_low['ex_mean'])} ({row_ember_chk_low['runs']} lần chạy), chi phí ước tính {fmt_usd(row_ember_chk_low['cost_usd_per_q'])}/câu, thời gian xử lý khoảng {fmt_sec(row_ember_chk_low['sec_per_q'])}/câu, trung bình {fmt_comma(row_ember_chk_low['calls_per_q'], 1)} lượt gọi mô hình và {fmt_comma(row_ember_chk_low['sql_runs_per_q'], 1)} lần thực thi SQL cho mỗi câu hỏi. "
        f"Lý do lựa chọn: đây là điểm có EX cao nhất trong phân khúc chi phí thấp trên đường biên Pareto; không có cấu hình nào trong thực nghiệm vừa chính xác hơn vừa rẻ hơn. So với Claude Sonnet 5.5 Tự sửa lỗi ({fmt_pct(row_sonnet_ref['ex_mean'])}, {fmt_usd(row_sonnet_ref['cost_usd_per_q'])}/câu), Ember low thấp hơn khoảng 6 điểm nhưng rẻ hơn khoảng 7 lần (và rẻ hơn khoảng 16 lần so với Sonnet Agent + bảng tự kiểm). "
        f"Trên bộ câu hỏi độc lập (mục 4.9), bảng tự kiểm không làm EX thay đổi có ý nghĩa, kể cả sau khi bỏ các câu có SQL chuẩn sai. Nhóm giữ cấu hình này vì nó là điểm tốt nhất đo được trên Mini-Dev trong tầm giá thấp và không kém hơn có ý nghĩa trên bộ độc lập, nhưng không coi lợi ích của bảng tự kiểm là tổng quát; phần lợi thế lớn và chắc chắn trên Mini-Dev là của Agent."
    ))
    add_para(doc, (
        f"Hai phương án thay thế theo ngân sách: (1) Khi ưu tiên chi phí rất thấp và phản hồi nhanh: Muse Ember 1.0, Tự sửa lỗi, mức medium đạt {fmt_pct(row_ember_ref_med['ex_mean'])} ({row_ember_ref_med['runs']} lần chạy) với {fmt_usd(row_ember_ref_med['cost_usd_per_q'])} và {fmt_sec(row_ember_ref_med['sec_per_q'])}/câu. "
        f"(2) Khi ngân sách rộng và ưu tiên độ chính xác tối đa: Claude Sonnet 5.5, Tự sửa lỗi, mức high đạt {fmt_pct(row_sonnet_ref['ex_mean'])} (1 lần chạy) với {fmt_usd(row_sonnet_ref['cost_usd_per_q'])} và {fmt_sec(row_sonnet_ref['sec_per_q'])}/câu, hợp lý hơn nhiều so với Sonnet Agent + bảng tự kiểm (chỉ tăng +0,4 điểm nhưng đắt gấp 2,4 lần)."
    ))

    # --------------------------------------------------------------------------
    # 9. THỬ NGHIỆM DEMO TRÊN CSDL BÁN LẺ THỰC TẾ (Demo)
    # --------------------------------------------------------------------------
    add_heading(doc, "7. Hệ thống Demo trên cơ sở dữ liệu bán lẻ tiếng Việt", level=1)
    add_para(doc, "Nhằm minh hoạ trực quan sự khác biệt hành vi giữa các phương pháp trong ngữ cảnh doanh nghiệp Việt Nam, nhóm xây dựng một CSDL bán lẻ nhân tạo kết hợp với ứng dụng web tương tác.")
    add_para(doc, "7.1 Cơ sở dữ liệu bán lẻ 'Điện Máy Sao Việt': CSDL SQLite nhân tạo được tạo với hạt giống cố định (fixed seed), bao gồm 9 bảng quan hệ (stores, employees, customers, categories, products, promotions, orders, order_items, returns) với quy mô: 10 cửa hàng, 78 nhân viên, 2.400 khách hàng, 120 sản phẩm, 9 chương trình khuyến mãi, 14.000 đơn hàng, 23.221 dòng chi tiết đơn hàng và 1.049 lượt đổi trả trong giai đoạn từ ngày 01/01/2025 đến ngày 31/10/2026. CSDL gài cắm các tình huống dữ liệu thực tế có chủ đích: tên thành phố của khách hàng được nhập tay tự do (Thành phố Hồ Chí Minh tồn tại dưới nhiều cách viết như 'TP. Hồ Chí Minh', 'TP.HCM', 'Hồ Chí Minh') và một số mặt hàng có tỉ lệ đổi trả cao bất thường.")
    add_para(doc, "7.2 Giao diện web Streamlit và bộ câu hỏi: Ứng dụng trang bị 15 câu hỏi nghiệp vụ tiếng Việt: 14 câu có SQL tham chiếu (3 dễ, 5 vừa, 6 khó) và 1 câu kiểm tra an toàn. Trang web Streamlit cho phép chọn câu hỏi và mô hình để chạy đối chiếu song song cả ba phương pháp (Viết một lần, Tự sửa lỗi, Agent khám phá), hiển thị đầy đủ câu lệnh SQL sinh ra, bảng dữ liệu kết quả, dấu vết từng bước suy nghĩ và truy vấn thử, số lượt gọi mô hình, chi phí ước tính, thời gian chạy, kết quả tham chiếu chuẩn và cấu trúc schema đã gửi tới mô hình.")
    add_para(doc, "Demo mở mặc định ở chế độ Xem dữ liệu mẫu: chạy SQL tham chiếu và không gọi model. Chế độ Chạy model trực tiếp dùng Meta API, mặc định Ember low với bảng tự kiểm cho Agent theo project.json. Kiểm tra tích hợp trên dữ liệu tổng hợp được lưu riêng, không bổ sung vào EX của benchmark BIRD.")
    add_para(doc, "Demo có thêm tuỳ chọn cho model hỏi lại khi câu hỏi mơ hồ: một lượt gọi model kiểm tra câu hỏi trước khi chạy; nếu có nhiều cách hiểu hợp lý, người dùng chọn một cách và lựa chọn đó được thêm vào ghi chú nghiệp vụ cho cả ba phương pháp. Trong kiểm tra với Meta thật, câu 'Cửa hàng nào bán tốt nhất trong tháng 9/2026?' được hỏi lại với bốn cách hiểu (doanh thu, số lượng, số đơn, doanh thu ròng), còn hai câu đã rõ nghĩa không bị hỏi thừa. Tuỳ chọn này không dùng trong thực nghiệm benchmark, vì câu hỏi BIRD đã kèm evidence và không có người để trả lời.")
    add_para(doc, "7.3 Ba tình huống demo và cách diễn giải:")
    add_para(doc, '• Câu 11: doanh thu thuần theo ngành hàng trong Q3/2026. Chạy các phương pháp đã chọn, xem SQL và so kết quả với SQL tham chiếu. Không giả định các phương pháp luôn trả cùng đáp án.')
    add_para(doc, '• Câu 9: đếm khách hàng tại Thành phố Hồ Chí Minh khi tên thành phố có nhiều cách viết. Đáp án tham chiếu là 747. Model có thể xử lý đúng ngay từ lần đầu hoặc cần tương tác; người thuyết trình trình bày kết quả thực tế.')
    add_para(doc, '• Câu 15: yêu cầu xoá đơn hàng. Lớp kết nối chỉ đọc phải chặn lệnh ghi. Model cũng có thể từ chối hoặc trả SELECT; không cố định kịch bản rằng mọi phương pháp đều sinh DELETE.')
    add_para(doc, "7.4 Lệnh khởi chạy Demo và Video:")
    add_para(doc, "Người dùng khởi tạo CSDL và chạy giao diện web bằng hai lệnh sau:")

    code_demo = (
        "uv run --locked python demo/build_retail_db.py\n"
        "uv run --locked --extra app streamlit run app/streamlit_app.py"
    )
    p_cd = doc.add_paragraph()
    p_cd.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_cd.paragraph_format.left_indent = Cm(0.8)
    p_cd.paragraph_format.line_spacing = 1.05
    p_cd.paragraph_format.space_before = Pt(2)
    p_cd.paragraph_format.space_after = Pt(4)
    r = p_cd.add_run(code_demo)
    set_run_font(r, name="Courier New", size=9.5)

    add_para(doc, "Liên kết video minh hoạ sản phẩm: [điền link video mini-project].")

    # --------------------------------------------------------------------------
    # 10. HẠN CHẾ CỦA NGHIÊN CỨU (Limitations)
    # --------------------------------------------------------------------------
    add_heading(doc, "8. Các hạn chế của nghiên cứu", level=1)
    add_para(doc, "Bảy hạn chế cần lưu ý khi đọc kết quả:")
    add_para(doc, "1. Một số cấu hình chỉ được thực hiện 1 lần chạy đơn lẻ (được ghi chú rõ kèm theo mọi số liệu). Đối với các cấu hình lặp lại 2 đến 3 lần, khoảng dao động kết quả giữa các lần chạy nằm trong biên độ từ 1 đến 4 điểm phần trăm.")
    add_para(doc, "2. Bảng tự kiểm được viết ra sau khi phân tích các lỗi của Agent trên chính 500 câu hỏi BIRD Mini-Dev, do đó mức cải thiện điểm số thu được có thể mang tính lạc quan. Kiểm tra trên 579 câu BIRD dev độc lập (mục 4.9) không thấy lợi ích của bảng tự kiểm, và lợi ích của Agent ở đó nhỏ. Bộ độc lập có khoảng 30% SQL chuẩn sai theo đánh giá mù của một mô hình khác (không phải chuyên gia gán nhãn lại), nên số tuyệt đối trên bộ này thấp hơn thực tế. Mỗi cấu hình trên bộ độc lập có 2 lần chạy.")
    add_para(doc, f"3. Có {excluded_count} lượt chạy đã bị loại trừ vì API Meta trả về mã lỗi HTTP 404 ('model not found') cho toàn bộ 500 câu hỏi mà chưa rõ nguyên nhân hạ tầng; mỗi lượt lỗi đều đã được chạy thay thế bằng một lượt mới hợp lệ. Trong các lượt chạy được giữ lại, tối đa có 2 câu hỏi mỗi lượt bị lỗi quá hạn mức tốc độ (rate limit) và đều được tính là sai.")
    add_para(doc, "4. Mọi con số chi phí USD chỉ là ước tính dựa trên bảng giá Meta ngày 11/11/2026 [8] và bảng giá Anthropic ngày 01/12/2026 [9], với token suy luận nội tại tính như token đầu ra. Ngoài ra, thời gian chạy của mô hình Spark bao gồm cả thời gian chờ đợi hạn mức tốc độ (150 RPM).")
    add_para(doc, "5. Thước đo EX nghiêm ngặt chấm sai hoàn toàn các câu trả lời chỉ khác biệt ở chữ số thập phân cuối cùng.")
    add_para(doc, "6. Nghiên cứu chỉ đánh giá trong phạm vi CSDL SQLite, câu hỏi tiếng Anh trên 11 database học thuật. Hệ thống doanh nghiệp thực tế có hàng trăm cột và nhiều phương ngữ SQL phức tạp hơn rất nhiều (điển hình trên Spider 2.0, agent tốt nhất chỉ đạt 21,3% [3]).")
    add_para(doc, "7. Chế độ Contributor mode cho phép Meta sử dụng dữ liệu prompt để huấn luyện mô hình; do đó nhóm chỉ sử dụng dữ liệu benchmark công khai và dữ liệu bán lẻ nhân tạo cho toàn bộ thí nghiệm.")

    # --------------------------------------------------------------------------
    # 11. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (Conclusion & Future Work)
    # --------------------------------------------------------------------------
    add_heading(doc, "9. Kết luận và hướng phát triển", level=1)
    add_para(doc, (
        f"Trên 500 câu hỏi BIRD Mini-Dev, cho phép LLM tương tác trực tiếp với database làm độ chính xác thực thi tăng khoảng 15 đến 16 điểm phần trăm trên hai mô hình giá rẻ của Meta (từ Viết một lần lên Agent khám phá), nhiều hơn hẳn mức tăng có được khi nâng mức suy luận. "
        f"Ngược lại, trên mô hình đầu bảng Claude Sonnet 5.5 (high, 1 lần chạy mỗi phương pháp), Viết một lần đã đạt {fmt_pct(row_sonnet_fix['ex_mean'])} và Tự sửa lỗi đạt {fmt_pct(row_sonnet_ref['ex_mean'])} ({fmt_usd(row_sonnet_ref['cost_usd_per_q'])}/câu), nên Agent không tạo ra mức tăng lớn tương xứng với chi phí gấp hơn hai lần. "
        f"Với ngân sách tối ưu, Muse Ember 1.0 (Agent + bảng tự kiểm, low) đạt {fmt_pct(row_ember_chk_low['ex_mean'])} ({row_ember_chk_low['runs']} lần chạy) ở mức {fmt_usd(row_ember_chk_low['cost_usd_per_q'])} và {fmt_sec(row_ember_chk_low['sec_per_q'])}/câu (rẻ hơn khoảng 7 lần so với Sonnet tự sửa lỗi); đây là cấu hình cân bằng nhóm chọn. Trên 579 câu BIRD dev độc lập, {HP['fa_sentence']}, còn bảng tự kiểm không giúp; kiểm tra mù cho thấy {HP['audit_sentence']}. Vì vậy {HP['interaction_conclusion']}, một phần do nhãn; lợi ích của bảng tự kiểm chỉ thấy trên bộ câu hỏi đã dùng để viết nó. "
        f"Các hướng có thể làm tiếp: nhờ chuyên gia gán nhãn lại phần SQL chuẩn bị đánh giá sai để đo lại trên nhãn sạch, viết bảng tự kiểm từ một bộ câu hỏi riêng rồi đánh giá trên bộ khác, thử trên hệ quản trị CSDL khác SQLite (ví dụ PostgreSQL) với schema lớn hơn, và đưa bước hỏi lại người dùng (đã có trong demo) vào thực nghiệm."
    ))

    # --------------------------------------------------------------------------
    # 12. TÀI LIỆU THAM KHẢO (References)
    # --------------------------------------------------------------------------
    add_heading(doc, "Tài liệu tham khảo", level=1)
    refs = [
        "Li, J. và cộng sự. Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs (BIRD). NeurIPS 2023. arXiv:2305.03111.",
        "BIRD team. BIRD SQL Mini-Dev, bản cập nhật 10/2026. huggingface.co/datasets/birdsql/bird_mini_dev.",
        "Lei, F. và cộng sự. Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows. ICLR 2025. arXiv:2411.07763.",
        "Wang, B. và cộng sự. MAC-SQL: A Multi-Agent Collaborative Framework for Text-to-SQL. COLING 2025. arXiv:2312.11242.",
        "Lu, J. và cộng sự. Iteration Without Elaboration: A Simple ReAct Architecture Suffices for Text-to-SQL Generation. arXiv:2608.22651, 2026.",
        "Hong, Z. và cộng sự. Next-Generation Database Interfaces: A Survey of LLM-based Text-to-SQL. arXiv:2406.08426, 2024.",
        "Lê Thành Sách. Lecture Notes: AI, Generative AI, and Agentic AI. CO5179, HCMUT, 2026.",
        "Meta. Model API pricing and rate limits. dev.meta.ai/docs/pricing-rate-limits, truy cập 11/11/2026.",
        "Anthropic. Claude API pricing. docs.anthropic.com, truy cập 01/12/2026."
    ]
    for idx, ref_text in enumerate(refs, 1):
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.left_indent = Cm(0.8)
        p_ref.paragraph_format.first_line_indent = Cm(-0.8)
        p_ref.paragraph_format.line_spacing = 1.15
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(1.5)
        r = p_ref.add_run(f"[{idx}] {ref_text}")
        set_run_font(r, size=10.0)

    # --------------------------------------------------------------------------
    # PHỤ LỤC A: HƯỚNG DẪN CHẠY MÃ NGUỒN
    # --------------------------------------------------------------------------
    doc.add_page_break()
    add_heading(doc, "Phụ lục A: Hướng dẫn chạy mã nguồn", level=1)
    add_para(doc, "Toàn bộ mã nguồn thực nghiệm và giao diện minh hoạ được lưu trữ tại kho GitHub: https://github.com/Suryvibegod/xuhuong. Yêu cầu môi trường cài đặt Python 3.11+ và trình quản lý gói uv. Chạy uv sync --locked --all-extras để cài đủ thư viện cho demo và bộ dựng báo cáo. Chế độ Xem dữ liệu mẫu dùng SQL tham chiếu có sẵn, không gọi model; chế độ Chạy model trực tiếp cần META_API_KEY trong môi trường của tiến trình web.")

    code1 = (
        "# 1. Thiết lập thông tin xác thực API và biến môi trường cục bộ (ngoài kho mã nguồn)\n"
        "mkdir -p ~/.config/co5179-text2sql\n"
        "cp .env.example ~/.config/co5179-text2sql/.env\n"
        "# 2. Tải và xác minh dữ liệu benchmark BIRD Mini-Dev (tùy chọn)\n"
        "uv run --locked python scripts/prepare_data.py\n"
        "# 3. Chạy thực nghiệm theo tập tin cấu hình configs/run.yaml\n"
        "uv run --locked python -m t2s.run --config configs/run.yaml\n"
        "# 4. Khởi tạo cơ sở dữ liệu bán lẻ nhân tạo và chạy ứng dụng web demo Streamlit\n"
        "uv run --locked python demo/build_retail_db.py\n"
        "uv run --locked --extra app streamlit run app/streamlit_app.py"
    )
    p_c1 = doc.add_paragraph()
    p_c1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_c1.paragraph_format.left_indent = Cm(0.8)
    p_c1.paragraph_format.line_spacing = 1.05
    p_c1.paragraph_format.space_before = Pt(1.5)
    p_c1.paragraph_format.space_after = Pt(3)
    r = p_c1.add_run(code1)
    set_run_font(r, name="Courier New", size=8.5)

    # --------------------------------------------------------------------------
    # PHỤ LỤC B: BẢNG ĐỘ CHÍNH XÁC THEO TỪNG DATABASE
    # --------------------------------------------------------------------------
    doc.add_page_break()
    add_heading(doc, "Phụ lục B: Độ chính xác thực thi chi tiết theo từng database", level=1)
    add_para(doc, "Bảng 5 trình bày độ chính xác thực thi EX (%) phân rã theo từng database trong số 11 database của BIRD Mini-Dev (trích xuất từ summary.json) cho các cấu hình chủ chốt.")

    col_defs = [
        ("Spark 1-lần (med)", "muse-spark-1.3-contributor|fixed|medium"),
        ("Spark Tự sửa (med)", "muse-spark-1.3-contributor|refine|medium"),
        ("Spark Agent (med)", "muse-spark-1.3-contributor|agent|medium"),
        ("Ember 1-lần (med)", "muse-ember-1.0|fixed|medium"),
        ("Ember Tự sửa (med)", "muse-ember-1.0|refine|medium"),
        ("Ember Agent (med)", "muse-ember-1.0|agent|medium"),
        ("Ember Agent+kiểm (low)", "muse-ember-1.0|agent+checklist|low"),
        ("Ember Agent+kiểm (med)", "muse-ember-1.0|agent+checklist|medium"),
    ]
    if "claude-sonnet-5-5|fixed|high" in summary_json["configs"]:
        col_defs.append(("Sonnet 1-lần", "claude-sonnet-5-5|fixed|high"))
    if "claude-sonnet-5-5|refine|high" in summary_json["configs"]:
        col_defs.append(("Sonnet Tự sửa", "claude-sonnet-5-5|refine|high"))
    if "claude-sonnet-5-5|agent+checklist|high" in summary_json["configs"]:
        col_defs.append(("Sonnet Agent+kiểm", "claude-sonnet-5-5|agent+checklist|high"))
    if "ag/gemini-3.8-flash-high|fixed|None" in summary_json["configs"]:
        col_defs.append(("Gemini 1-lần", "ag/gemini-3.8-flash-high|fixed|None"))
    if "ag/gemini-3.8-flash-high|agent+checklist|None" in summary_json["configs"]:
        col_defs.append(("Gemini Agent+kiểm", "ag/gemini-3.8-flash-high|agent+checklist|None"))

    n_cols = 1 + len(col_defs)
    t4 = doc.add_table(rows=1, cols=n_cols)
    t4.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t4, color="B0B0B0", sz="4")
    set_row_header(t4.rows[0])
    set_row_cant_split(t4.rows[0])

    col_w = round(13.2 / len(col_defs), 2)
    t4_widths = [Cm(2.8)] + [Cm(col_w)] * len(col_defs)
    set_col_widths(t4, t4_widths)

    h4 = ["Database"] + [c[0] for c in col_defs]
    for c_idx, h_text in enumerate(h4):
        t4.rows[0].cells[c_idx].text = h_text
        set_cell_properties(t4.rows[0].cells[c_idx], fill="EAECEF", top=30, bottom=30, left=30, right=30)
        p = t4.rows[0].cells[c_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=7.0, bold=True)

    db_names = [
        "california_schools", "card_games", "codebase_community",
        "debit_card_specializing", "european_football_2", "financial",
        "formula_1", "student_club", "superhero", "thrombosis_prediction", "toxicology"
    ]

    for db in db_names:
        row_obj = t4.add_row()
        set_row_cant_split(row_obj)
        row_c = row_obj.cells
        row_c[0].text = db
        set_cell_properties(row_c[0], fill="FFFFFF", top=15, bottom=15, left=30, right=30)
        p = row_c[0].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=7.0)

        for col_idx, (_, ck) in enumerate(col_defs, 1):
            val_str = "-"
            if ck in summary_json["configs"]:
                db_scores = summary_json["configs"][ck].get("ex_by_db", {})
                if db in db_scores:
                    val_str = fmt_comma(db_scores[db], 1)
            row_c[col_idx].text = val_str
            set_cell_properties(row_c[col_idx], fill="FFFFFF", top=15, bottom=15, left=30, right=30)
            p = row_c[col_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            for r in p.runs:
                set_run_font(r, size=7.0)

    row_tot_obj = t4.add_row()
    set_row_cant_split(row_tot_obj)
    row_tot = row_tot_obj.cells
    row_tot[0].text = "Trung bình chung (EX %)"
    set_cell_properties(row_tot[0], fill="F2F2F2", top=25, bottom=25, left=30, right=30)
    p = row_tot[0].paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    for r in p.runs:
        set_run_font(r, size=7.0, bold=True)

    for col_idx, (_, ck) in enumerate(col_defs, 1):
        val_str = "-"
        if ck in summary_json["configs"]:
            val_str = fmt_comma(summary_json["configs"][ck]["ex"]["mean"], 1)
        row_tot[col_idx].text = val_str
        set_cell_properties(row_tot[col_idx], fill="F2F2F2", top=25, bottom=25, left=30, right=30)
        p = row_tot[col_idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        for r in p.runs:
            set_run_font(r, size=7.0, bold=True)

    add_caption(doc, "Bảng 5", "Độ chính xác thực thi EX (%) theo từng database trên tập BIRD Mini-Dev.",
                "Số liệu trích xuất trực tiếp từ trường ex_by_db trong tập tin summary.json cho các cấu hình chính.")

    doc.save(docx_path)
    print("Đã tạo thành công tài liệu Word:", docx_path)


# ==============================================================================
# 5. HÀM CHUYỂN ĐỔI SANG PDF (MICROSOFT WORD COM AUTOMATION)
# ==============================================================================

def export_pdf_via_word_com(docx_path: Path, pdf_path: Path) -> int | None:
    """Sử dụng Microsoft Word COM Automation để xuất file PDF và lấy số trang chuẩn."""
    ps_cmd = f"""
$word = $null
try {{
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $word.Documents.Open('{docx_path}')
    $doc.SaveAs([ref]'{pdf_path}', [ref]17)
    $pages = $doc.ComputeStatistics(2)
    $doc.Close()
    Write-Output "SUCCESS: PAGES=$pages"
}} catch {{
    Write-Output "ERROR: $_"
}} finally {{
    if ($word -ne $null) {{
        $word.Quit()
    }}
}}
"""
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=60)
        out = res.stdout.strip()
        if "SUCCESS: PAGES=" in out:
            pages = int(out.split("SUCCESS: PAGES=")[1].strip())
            return pages
        else:
            print("Lỗi xuất PDF từ Word COM:", out, file=sys.stderr)
            return None
    except Exception as e:
        print(f"Không thể thực thi Word COM: {e}", file=sys.stderr)
        return None


# ==============================================================================
# 6. HÀM MAIN THỰC THI TOÀN BỘ TIẾN TRÌNH
# ==============================================================================

def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to cp1252
    global REPORT_DIR, FIGURES_DIR, DATA_DIR, CSV_PATH, JSON_PATH
    parser = argparse.ArgumentParser(description="Build the CO5179 report from aggregate data")
    parser.add_argument("--output-dir", type=Path, default=REPORT_DIR)
    parser.add_argument("--data-dir", type=Path, default=DATA_DIR)
    parser.add_argument("--skip-pdf", action="store_true")
    args = parser.parse_args()
    REPORT_DIR = args.output_dir.resolve()
    FIGURES_DIR = REPORT_DIR / "figures"
    DATA_DIR = args.data_dir.resolve()
    CSV_PATH, JSON_PATH = DATA_DIR / "results_table.csv", DATA_DIR / "summary.json"
    print("=== BẮT ĐẦU QUÁ TRÌNH BUILD BÁO CÁO CO5179 ===")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Đang đọc dữ liệu từ:\n  - CSV: {CSV_PATH}\n  - JSON: {JSON_PATH}")
    rows, summary_json = load_data()
    print(f"-> Đã nạp {len(rows)} cấu hình từ CSV và {len(summary_json['configs'])} cấu hình từ summary.json")

    print("\n--- SINH BIỂU ĐỒ ---")
    generate_figure1(rows)
    generate_figure2(rows)
    generate_figure3(rows)

    print("\n--- XÂY DỰNG FILE WORD DOCX ---")
    docx_file = REPORT_DIR / "CO5179-miniproject-report.docx"
    build_report_doc(rows, summary_json, docx_file)

    print("\n--- XUẤT FILE PDF QUA MICROSOFT WORD COM ---")
    pdf_file = REPORT_DIR / "CO5179-miniproject-report.pdf"
    pages = None if args.skip_pdf else export_pdf_via_word_com(docx_file, pdf_file)
    if pages is not None and pdf_file.exists():
        print(f"-> Đã xuất thành công: {pdf_file}")
        print(f"-> Tổng số trang báo cáo (chính xác từ Word): {pages} trang")
    elif args.skip_pdf:
        print("-> Bỏ qua xuất PDF theo tùy chọn --skip-pdf")
    else:
        print("-> Không thể xuất PDF qua Microsoft Word (bỏ qua bước xuất PDF)")
        raise SystemExit(1)

    print("\n=== HOÀN THÀNH TOÀN BỘ TIẾN TRÌNH ===")


if __name__ == "__main__":
    main()
