#!/usr/bin/env python3
"""Turn an approved still keyframe into a moving shot with a slow post camera move (no generation).

Moves: push (slow zoom in), pull (slow zoom out), tilt_up / tilt_down (vertical pan inside a slightly zoomed frame),
drift (tiny lateral float), static (hold). Rendered with sub-pixel accuracy (PIL affine per frame, Lanczos) so the
move never jitters, at 24 fps 1920x1080; then tools/post_look.py adds the film look (twos, boil, paper texture).

Usage: tools/still_move.py <in.png> <out.mp4> --move push --dur 6.5 [--amount 0.08] [--no-look]
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 24
LOOK = ["--twos", "--boil", "1", "--texture", "0.22", "--offset", "1"]


def ease(t):          # smooth start and stop
    return t * t * (3 - 2 * t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--move", default="push", choices=["push", "pull", "tilt_up", "tilt_down", "drift", "static"])
    ap.add_argument("--dur", type=float, required=True); ap.add_argument("--amount", type=float, default=0.08)
    ap.add_argument("--no-look", action="store_true")
    a = ap.parse_args()
    im = Image.open(a.src).convert("RGB")
    # fit to 16:9 at 2x working resolution (cover)
    sw, sh = im.size
    scale = max(2 * W / sw, 2 * H / sh)
    im = im.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    cw, ch = im.size
    n = max(1, round(a.dur * FPS))
    with tempfile.TemporaryDirectory() as td:
        for i in range(n):
            t = ease(i / max(1, n - 1))
            z, ox, oy = 1.0, 0.0, 0.0
            if a.move == "push":
                z = 1 + a.amount * t
            elif a.move == "pull":
                z = 1 + a.amount * (1 - t)
            elif a.move in ("tilt_up", "tilt_down"):
                z = 1 + a.amount
                span = (1 - 1 / z) / 2          # max offset as a fraction of the frame
                oy = span * (1 - 2 * t) if a.move == "tilt_up" else -span * (1 - 2 * t)
            elif a.move == "drift":
                z = 1 + a.amount * 0.5
                ox = ((1 - 1 / z) / 2) * (2 * t - 1) * 0.6
            vw, vh = 2 * W / z, 2 * H / z
            cx = cw / 2 + ox * cw
            cy = ch / 2 - oy * ch
            box = (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2)
            fr = im.resize((W, H), Image.LANCZOS, box=box)
            fr.save(f"{td}/f{i:05d}.png")
        raw = Path(a.out).with_suffix(".raw.mp4") if not a.no_look else Path(a.out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{td}/f%05d.png",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(raw)], check=True)
    if not a.no_look:
        subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(raw), a.out] + LOOK, check=True,
                       stdout=subprocess.DEVNULL)
        raw.unlink()
    print(a.out)


if __name__ == "__main__":
    main()
