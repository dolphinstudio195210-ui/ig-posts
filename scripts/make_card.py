#!/usr/bin/env python3
"""Render a 1080x1350 text card (JPEG) for Instagram.

Usage: python scripts/make_card.py --text-file work/card.txt --out work/card.jpg [--style 0-4]
Needs Pillow and a CJK font (set FONT_PATH, or put NotoSansTC-Bold.otf/.ttf in fonts/).
"""
import argparse
import datetime
import os
import sys

from PIL import Image, ImageDraw, ImageFont

STYLES = [  # top, bottom, text
    ((188, 214, 238), (92, 138, 196), (255, 255, 255)),   # sea blue
    ((255, 226, 196), (244, 150, 120), (70, 40, 40)),     # sunset
    ((206, 236, 214), (96, 168, 140), (255, 255, 255)),   # mint
    ((226, 214, 244), (140, 120, 200), (255, 255, 255)),  # lavender
    ((250, 244, 226), (226, 206, 170), (70, 55, 40)),     # cream
]
W, H = 1080, 1350
FONT_CANDIDATES = [
    os.environ.get("FONT_PATH", ""),
    "fonts/NotoSansTC-Bold.otf",
    "fonts/NotoSansTC-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
    "C:/Windows/Fonts/msjhbd.ttc",
]


def find_font():
    for p in FONT_CANDIDATES:
        if p and os.path.exists(p):
            return p
    sys.exit("No CJK font found. Set FONT_PATH or add fonts/NotoSansTC-Bold.otf")


def wrap(draw, text, font, max_w):
    lines = []
    for para in text.splitlines():
        cur = ""
        for ch in para:
            if draw.textlength(cur + ch, font=font) <= max_w:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--style", type=int, default=-1)
    a = ap.parse_args()

    text = open(a.text_file, encoding="utf-8").read().strip()
    style = a.style if a.style >= 0 else datetime.date.today().timetuple().tm_yday % len(STYLES)
    top, bottom, fg = STYLES[style % len(STYLES)]

    img = Image.new("RGB", (W, H))
    px = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        px.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))

    over = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(over)
    for box in [(700, 80, 1120, 500), (-160, 900, 400, 1460), (520, 1050, 900, 1430)]:
        od.ellipse(box, fill=(255, 255, 255, 45))
    img = Image.alpha_composite(img.convert("RGBA"), over).convert("RGB")
    d = ImageDraw.Draw(img)

    fpath = find_font()
    box_w, box_h = 860, 830
    size = 72
    while size >= 30:
        font = ImageFont.truetype(fpath, size)
        lines = wrap(d, text, font, box_w)
        lh = int(size * 1.45)
        if lh * len(lines) <= box_h:
            break
        size -= 4
    y0 = 260 + (box_h - lh * len(lines)) // 2
    for i, line in enumerate(lines):
        w = d.textlength(line, font=font)
        d.text(((W - w) / 2, y0 + i * lh), line, font=font, fill=fg)

    small = ImageFont.truetype(fpath, 34)
    mark = "dolphin_otis890520"
    d.text(((W - d.textlength(mark, font=small)) / 2, 1235), mark, font=small, fill=fg)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    img.save(a.out, "JPEG", quality=92)
    print("OK", a.out)


if __name__ == "__main__":
    main()
