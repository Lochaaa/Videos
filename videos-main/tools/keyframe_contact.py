#!/usr/bin/env python3
"""Review page of the LATEST keyframe per shot: tools/keyframe_contact.py <film> <out.png> <scene-prefix ...>"""
import re
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
film, out, prefixes = ROOT / "films" / sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
shots = [s for s in yaml.safe_load((film / "shots.yaml").read_text())["shots"] if any(s["id"].startswith(p) for p in prefixes)]
F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 20)
W, H, cols = 640, 360, 3
o = Image.new("RGB", (cols * W, ((len(shots) + cols - 1) // cols) * (H + 28)), (20, 20, 20))
d = ImageDraw.Draw(o)
for k, s in enumerate(shots):
    x, y = (k % cols) * W, (k // cols) * (H + 28)
    keys = sorted((film / "renders" / s["id"]).glob(f"{s['id']}-key-v*-codex.png"), key=lambda p: int(re.search(r"-key-v(\d+)", p.name).group(1)))
    tag = re.search(r"-key-(v\d+)", keys[-1].name).group(1) if keys else "-"
    d.text((x + 4, y + 3), f"{s['id']} {tag}: {s['beat']}"[:62], font=F, fill=(240, 220, 180))
    if keys:
        im = Image.open(keys[-1]).convert("RGB"); im.thumbnail((W, H)); o.paste(im, (x, y + 28))
    else:
        d.text((x + 20, y + 150), "MISSING", font=F, fill=(255, 80, 80))
o.save(out)
print(out)
