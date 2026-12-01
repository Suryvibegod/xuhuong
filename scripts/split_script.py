"""Write one script file per presenter from the common script (deliverables/video-scripts/kich-ban-video.md).

    python scripts/split_script.py

Each file holds that person's slides from both videos, in recording order, with the speaker line, the spoken
text and the delivery note copied unchanged. Re-run after every edit of the common script.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deliverables/video-scripts/kich-ban-video.md"
OUT = ROOT / "deliverables/video-scripts/theo-nguoi"
PEOPLE = {"Tuấn": ("tuan", "Nguyễn Minh Tuấn"), "Hoàng": ("hoang", "Nguyễn Huy Hoàng"), "Nam": ("nam", "Lê Đức Hoàng Nam")}
VIDEOS = [("Video 1: Seminar", "seminar"), ("Video 2: Mini-project", "mini")]
ORDER = {"seminar": ["Tuấn", "Hoàng", "Nam"], "mini": ["Hoàng", "Nam", "Tuấn"]}


def slides(text: str, video: str) -> list[tuple[str, str, str]]:
    """(heading, speaker, section text) for every slide of one video."""
    part = text.split("## " + video, 1)[1].split("\n## Video ", 1)[0]
    out = []
    for block in re.split(r"\n(?=### Slide \d+: )", part)[1:]:
        block = re.sub(r"\n---\s*$", "", block.strip()).strip()
        speaker = re.search(r"\[Người nói: (\S+)", block).group(1)
        out.append((block.splitlines()[0][4:], speaker, block))
    return out


def main() -> int:
    text = SOURCE.read_text(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    for short, (slug, full) in PEOPLE.items():
        lines = [f"# Kịch bản của {full}", "",
                 "Tách tự động từ `deliverables/video-scripts/kich-ban-video.md` bằng `scripts/split_script.py`; "
                 "khi sửa lời thì sửa file chung rồi chạy lại script. Đọc nguyên văn phần lời; dòng \"(Cách nói: ...)\" "
                 "và các dòng \"Bấm\" là chỉ dẫn, không đọc.", ""]
        for video, key in VIDEOS:
            mine = [(h, b) for h, s, b in slides(text, video) if s == short]
            if not mine:
                continue
            order = ORDER[key]
            pos = order.index(short)
            before = f"nối ngay sau đoạn của {order[pos - 1]}" if pos else "mở đầu video"
            after = f"đoạn của {order[pos + 1]} nối ngay sau" if pos < 2 else "kết thúc video"
            first, last = re.match(r"Slide (\d+)", mine[0][0]).group(1), re.match(r"Slide (\d+)", mine[-1][0]).group(1)
            lines += [f"## {video}: slide {first} đến {last} (đoạn {pos + 1} của 3)", "",
                      f"Tên file khi ghi: `{key}-{pos + 1}-{slug}`. Đoạn này {before}; {after}. "
                      "Bắt đầu ghi ở slide đầu của đoạn, im lặng một giây rồi đọc; đọc xong câu cuối im lặng một giây rồi dừng.", ""]
            for _, block in mine:
                lines += [block, ""]
        (OUT / f"kich-ban-{slug}.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        print(f"kich-ban-{slug}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
