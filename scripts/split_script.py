"""Write one read-aloud script per presenter from the common script (deliverables/video-scripts/kich-ban-video.md).

    python scripts/split_script.py

Each file holds only what that person says, slide by slide, for both videos in recording order: no timings,
delivery notes or recording instructions. In the demo, clicks are kept as short arrow lines so the reader
knows when to act. Re-run after every edit of the common script.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deliverables/video-scripts/kich-ban-video.md"
OUT = ROOT / "deliverables/video-scripts/theo-nguoi"
PEOPLE = {"Tuấn": "tuan", "Hoàng": "hoang", "Nam": "nam"}
VIDEOS = [("Video 1: Seminar", "VIDEO SEMINAR"), ("Video 2: Mini-project", "VIDEO MINI-PROJECT")]
READ = re.compile(r'^Đọc( trong lúc chờ| khi có kết quả)?: "(.*)"\s*$')


def slides(text: str, video: str) -> list[tuple[int, str, list[str]]]:
    """(slide number, speaker, paragraphs) for every slide of one video."""
    part = text.split("## " + video, 1)[1].split("\n## Video ", 1)[0]
    out = []
    for block in re.split(r"\n(?=### Slide \d+: )", part)[1:]:
        block = re.sub(r"\n---\s*$", "", block.strip())
        number = int(re.match(r"### Slide (\d+):", block).group(1))
        speaker = re.search(r"\[Người nói: (\S+)", block).group(1)
        paras = [p.strip() for p in block.split("\n\n")[1:] if p.strip()]
        out.append((number, speaker, paras))
    return out


def readable(paras: list[str]) -> list[str]:
    """Spoken text as plain paragraphs; clicks as arrow lines; drop speaker, delivery and setup notes."""
    out = []
    for p in paras:
        if p.startswith("(Thao tác: chuyển sang cửa sổ trình duyệt"):
            out.append("→ **Chuyển sang cửa sổ trình duyệt đang mở trang demo.**")
            continue
        if p.startswith("(Cách nói") and "quay lại slide 18" in p:
            out.append("→ **Xong bước 6: quay lại slide 18.** *(Trong lúc chờ mô hình, cứ đọc tiếp, không im lặng quá 5 giây.)*")
            continue
        if p.startswith(("[Người nói", "(Cách nói", "(Thao tác")):
            continue
        m = READ.match(p)
        if m:
            cue = {" trong lúc chờ": "*(trong lúc chờ)* ", " khi có kết quả": "*(khi có kết quả)* "}.get(m.group(1) or "", "")
            out.append(cue + m.group(2))
        elif re.match(r"^(Bước \d+\. )?Bấm: ", p):
            out.append("→ **" + re.sub(r"^(Bước \d+\. )?Bấm: ", r"\1Bấm: ", p) + "**")
        elif p.startswith("Dự phòng:"):
            out.append("→ *" + p + "*")
        else:
            out.append(p)
    return out


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for short, slug in PEOPLE.items():
        lines = [f"# Lời đọc của {short}", "",
                 "Đọc nguyên văn phần chữ thường. Dòng có mũi tên → là thao tác trên máy, không đọc. "
                 "Chữ trong ngoặc vuông thì đọc theo đúng thứ đang hiện trên màn hình.", ""]
        for video, title in VIDEOS:
            mine = [(n, readable(p)) for n, s, p in slides(text, video) if s == short]
            if not mine:
                continue
            lines += ["---", "", f"## {title}: slide {mine[0][0]} đến {mine[-1][0]}", ""]
            for number, paras in mine:
                lines += [f"### Slide {number}", ""]
                for p in paras:
                    lines += [p, ""]
        (OUT / f"kich-ban-{slug}.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        print(f"kich-ban-{slug}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
