#!/usr/bin/env python3
"""Review strips for motion takes: one row per shot with frames at the start, 1/3, 2/3 and end of the take,
labelled, so identity drift, mark sliding, morphing and light changes can be checked at a glance.

Usage: tools/take_strips.py <film> <out.png> <take-glob-suffix> <shot-id or prefix ...> [--n 4]
  --n 8 for a mark check: a namam or mark can change for a moment (e.g. in a lightning flash) between 4 samples
  e.g. tools/take_strips.py mudhal-alvars dailies/takes-s01s02.png take-01-seedance-raw.mp4 S01 S02
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent


def dur(p: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def frame(p: Path, t: float, tmp: Path) -> Image.Image:
    f = tmp / f"f{t:.3f}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(p), "-frames:v", "1", str(f)], check=True)
    return Image.open(f).convert("RGB")


def main() -> None:
    args = sys.argv[1:]
    n = 4
    if "--n" in args:
        i = args.index("--n"); n = int(args[i + 1]); del args[i:i + 2]
    if len(args) < 4:
        sys.exit(__doc__)
    film = ROOT / "films" / args[0]
    out, suffix, sel = Path(args[1]), args[2], args[3:]
    takes = sorted(p for p in (film / "renders").glob(f"*/*-{suffix}") if any(p.parent.name.startswith(s) for s in sel))
    W, H, lab = (384, 216, 24) if n <= 4 else (240, 135, 24)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 16)
    sheet = Image.new("RGB", (n * (W + 6) + 6, len(takes) * (H + lab + 6) + 6), (24, 21, 18))
    d = ImageDraw.Draw(sheet)
    with tempfile.TemporaryDirectory() as td:
        for r, p in enumerate(takes):
            T = dur(p)
            y = 6 + r * (H + lab + 6)
            d.text((6, y + 2), f"{p.parent.name}  {p.name}  ({T:.1f}s)", fill=(235, 225, 205), font=font)
            for c, t in enumerate([0.05 + (T - 0.15) * j / (n - 1) for j in range(n)]):
                im = frame(p, t, Path(td)).resize((W, H))
                sheet.paste(im, (6 + c * (W + 6), y + lab))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{out}: {len(takes)} takes")


if __name__ == "__main__":
    main()
