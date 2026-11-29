#!/usr/bin/env python3
"""Labelled storyboard strip(s) for a film section: frames in a grid, each with shot id, duration and beat.
Usage: tools/storyboard_strip.py <film> <section-number> <tag> -> films/<film>/storyboard/frames/S<nn>-strip-<tag>[-pK].png"""
import sys, textwrap
from pathlib import Path
import yaml
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
film, sec, tag = sys.argv[1], int(sys.argv[2]), sys.argv[3]
F = ROOT / "films" / film
shots = [s for s in yaml.safe_load((F / "shots.yaml").read_text())["shots"] if int(s["id"][1:3]) == sec]
W, H, PAD, TXT, COLS, PER = 480, 270, 10, 64, 4, 24
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15); bold = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 16)
except Exception:
    font = bold = ImageFont.load_default()
out = F / "storyboard" / "frames"; out.mkdir(parents=True, exist_ok=True)
pages = [shots[i:i + PER] for i in range(0, len(shots), PER)]
paths = []
for k, page in enumerate(pages, 1):
    rows = (len(page) + COLS - 1) // COLS
    img = Image.new("RGB", (COLS * (W + PAD) + PAD, rows * (H + TXT + PAD) + PAD), (245, 240, 230))
    d = ImageDraw.Draw(img)
    for i, s in enumerate(page):
        x = PAD + (i % COLS) * (W + PAD); y = PAD + (i // COLS) * (H + TXT + PAD)
        ks = sorted((F / "renders" / s["id"]).glob("key-*.png"), key=lambda q: q.stat().st_mtime)
        p = ks[-1] if ks else F / "renders" / s["id"] / f"key-{tag}.png"   # newest keyframe of the shot
        if p.exists():
            im = Image.open(p).convert("RGB"); im.thumbnail((W, H)); img.paste(im, (x + (W - im.width) // 2, y + (H - im.height) // 2))
        else:
            d.rectangle([x, y, x + W, y + H], outline=(180, 160, 140)); d.text((x + 10, y + H // 2), "missing", fill=(150, 60, 60), font=font)
        dur = float(s.get("duration_s") or 0) + float(s.get("breath_s") or 0)
        d.text((x, y + H + 4), f"{s['id']}  {dur:.1f}s  {'VIDEO' if s.get('gen') == 'video' else 'still'}", fill=(40, 30, 20), font=bold)
        for j, line in enumerate(textwrap.wrap(str(s.get("beat", "")), 58)[:2]):
            d.text((x, y + H + 24 + j * 18), line, fill=(70, 60, 50), font=font)
    path = out / f"S{sec:02d}-strip-{tag}{'' if len(pages) == 1 else f'-p{k}'}.png"
    img.save(path); paths.append(path)
print("\n".join(str(p) for p in paths))
