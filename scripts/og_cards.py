#!/usr/bin/env python3
"""Generate simple Open Graph cards for BatchOne.

No AI image model: these cards are deterministic, readable and tiny.
Run:
    .venv/Scripts/python.exe scripts/og_cards.py --out temp/og
"""
from __future__ import annotations

import argparse
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_REGULAR = ROOT / "site" / "static" / "fonts" / "Lora-Variable.ttf"
FONT_ITALIC = ROOT / "site" / "static" / "fonts" / "Lora-Italic-Variable.ttf"

W, H = 1200, 630
BG = "#fdfdfd"
INK = "#1b1a18"
MUTED = "#625d55"
ACCENT = "#b14a2e"
RULE = "#d9d4cc"


def fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int, start: int, minimum: int) -> ImageFont.FreeTypeFont:
    size = start
    while size > minimum:
        font = ImageFont.truetype(str(FONT_REGULAR), size)
        if max(draw.textlength(line, font=font) for line in text.splitlines()) <= max_width:
            return font
        size -= 2
    return ImageFont.truetype(str(FONT_REGULAR), minimum)


def render(title: str, subtitle: str, stat: str, label: str, out: Path) -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # top mark and label
    d.rectangle((72, 54, 92, 74), fill=ACCENT)
    d.text((108, 56), label.upper(), font=ImageFont.truetype(str(FONT_REGULAR), 18), fill=MUTED)

    # accent bar
    d.rectangle((72, 150, 78, 300), fill=ACCENT)

    # title: wrap by character budget, then shrink until it fits 3 lines
    wrapped = textwrap.fill(title, width=28)
    title_font = fit_font(d, wrapped, 980, 64, 46)
    lines = wrapped.splitlines()
    if len(lines) > 3:
        wrapped = textwrap.fill(title, width=34)
        title_font = fit_font(d, wrapped, 980, 54, 42)
        lines = wrapped.splitlines()[:3]
    y = 145
    for line in lines:
        d.text((108, y), line, font=title_font, fill=INK)
        y += int(title_font.size * 1.08) + 4

    # subtitle
    sub_font = ImageFont.truetype(str(FONT_ITALIC), 28)
    d.text((72, 500), subtitle, font=sub_font, fill=MUTED)

    # stat at bottom right
    if stat:
        stat_font = ImageFont.truetype(str(FONT_REGULAR), 40)
        sw = d.textlength(stat, font=stat_font)
        d.text((W - 72 - sw, 488), stat, font=stat_font, fill=ACCENT)

    # footer
    d.line((72, 548, W - 72, 548), fill=RULE, width=1)
    footer = ImageFont.truetype(str(FONT_REGULAR), 20)
    d.text((72, 570), "batchone.dev", font=footer, fill=INK)
    d.text((W - 72 - d.textlength("local inference notes", font=footer), 570), "local inference notes", font=footer, fill=MUTED)

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "PNG", optimize=True)
    print(f"{out} ({out.stat().st_size} bytes)")


CARDS = [
    # file name, title, subtitle, stat, label
    ("qwen35b-a3b.png", "Qwen 35B-A3B on a V100", "MoE cache, 16 GB VRAM, 64K context", "80.1 tok/s", "BatchOne / tests"),
    ("minimax-h3.png", "MiniMax H3 on a V100", "FP16 patch and Sol-Attn in ComfyUI", "1.52×", "BatchOne / guide"),
    ("v100-models.png", "Tests on a V100", "Qwen, Gemma, Bonsai, Spark, LFM3", "7 models", "BatchOne / tests"),
    ("qwen-flash-next.png", "Qwen Flash Next at 512K", "Strata, YaRN and a 16 GB V100", "512K", "BatchOne / notes"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="temp/og", help="output directory")
    ap.add_argument("--title")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--stat", default="")
    ap.add_argument("--label", default="BatchOne")
    ap.add_argument("--name", default="card.png")
    args = ap.parse_args()

    out = ROOT / args.out
    if args.title:
        render(args.title, args.subtitle, args.stat, args.label, out / args.name)
        return
    for name, title, subtitle, stat, label in CARDS:
        render(title, subtitle, stat, label, out / name)


if __name__ == "__main__":
    main()
