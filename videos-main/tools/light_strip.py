#!/usr/bin/env python3
"""Light-ramp strip: the latest start keyframe of every shot in a range, in shots.yaml (edit) order, each labelled
with its mean brightness and a bar, so a lighting build-up can be checked across a whole sequence at a glance.

Usage: tools/light_strip.py <film> <out.png> <first-shot-id> <last-shot-id> [--cols 6]
Shows <shot>-key-vN (highest N); shots without a keyframe are skipped. Brightness = mean luma 0-255.
"""
import re
import sys
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont, ImageStat

ROOT = Path(__file__).resolve().parent.parent


def latest(film: Path, sid: str) -> Path | None:
    best = None
    for f in (film / "renders" / sid).glob(f"{sid}-key-v*-codex.png"):
        m = re.search(r"-key-v(\d+)-codex\.png$", f.name)
        if m and (best is None or int(m.group(1)) > best[0]):
            best = (int(m.group(1)), f)
    return best[1] if best else None


def main() -> None:
    args = sys.argv[1:]
    cols = 6
    if "--cols" in args:
        i = args.index("--cols"); cols = int(args[i + 1]); del args[i:i + 2]
    if len(args) != 4:
        sys.exit(__doc__)
    film = ROOT / "films" / args[0]
    out, first, last = Path(args[1]), args[2], args[3]
    ids = [s["id"] for s in yaml.safe_load((film / "shots.yaml").read_text())["shots"]]
    ids = ids[ids.index(first): ids.index(last) + 1]
    tiles = [(sid, p) for sid in ids if (p := latest(film, sid))]
    W, H, pad, lab = 320, 180, 8, 44
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (W + pad) + pad, rows * (H + lab + pad) + pad), (24, 21, 18))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    for k, (sid, p) in enumerate(tiles):
        im = Image.open(p).convert("RGB")
        luma = ImageStat.Stat(im.convert("L")).mean[0]
        im = im.resize((W, H))
        x = pad + (k % cols) * (W + pad); y = pad + (k // cols) * (H + lab + pad)
        sheet.paste(im, (x, y))
        ver = re.search(r"-key-(v\d+)-", p.name).group(1)
        d.text((x, y + H + 4), f"{sid} {ver}   luma {luma:.0f}", fill=(235, 225, 205), font=font)
        d.rectangle((x, y + H + 26, x + W, y + H + 36), fill=(50, 45, 40))
        d.rectangle((x, y + H + 26, x + min(W, int(W * luma / 160)), y + H + 36), fill=(230, 170, 60))
    sheet.save(out)
    print(f"{out}: {len(tiles)} shots")


if __name__ == "__main__":
    main()
