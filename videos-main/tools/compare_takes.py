#!/usr/bin/env python3
"""Build a labelled comparison grid video from several clips (same shot, different models/treatments).

Usage: tools/compare_takes.py out.mp4 "Label A=path/a.mp4" "Label B=path/b.mp4" ... [--cols 2] [--width 960]
Each clip is scaled to the same width (16:9 cell), trimmed/padded to the longest duration, labelled,
and tiled with ffmpeg xstack. Audio is dropped.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("items", nargs="+")
    ap.add_argument("--cols", type=int, default=2)
    ap.add_argument("--width", type=int, default=960)
    a = ap.parse_args()
    w = a.width - a.width % 2
    h = (w * 9 // 16) - (w * 9 // 16) % 2
    pairs = [i.split("=", 1) for i in a.items]
    inputs, chains, labels = [], [], []
    tmp = Path(tempfile.mkdtemp())
    font = ImageFont.truetype(FONT, 26)
    n = len(pairs)
    for k, (label, path) in enumerate(pairs):
        inputs += ["-i", path]
        tag = tmp / f"label{k}.png"
        im = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        tw = d.textlength(label, font=font)
        d.rectangle((6, 6, 26 + tw, 44), fill=(0, 0, 0, 150)); d.text((16, 10), label, font=font, fill=(255, 255, 255, 255))
        im.save(tag)
        inputs += ["-loop", "1", "-i", str(tag)]
    for k in range(n):
        vi, li = 2 * k, 2 * k + 1
        chains.append(f"[{vi}:v]fps=24,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,"
                      f"tpad=stop_mode=clone:stop_duration=10[b{k}];[b{k}][{li}:v]overlay=0:0:shortest=1[v{k}]")
        labels.append(f"[v{k}]")
    layout = "|".join(f"{(k % a.cols) * w}_{(k // a.cols) * h}" for k in range(n))
    graph = ";".join(chains) + ";" + "".join(labels) + f"xstack=inputs={n}:layout={layout}:fill=black,format=yuv420p[out]"
    durs = []
    for _, path in pairs:
        d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True).stdout.strip()
        durs.append(float(d or 0))
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[out]", "-t", f"{max(durs):.2f}",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", a.out]
    if n < 2:
        sys.exit("need at least two clips")
    subprocess.run(cmd, check=True)
    print(a.out)


if __name__ == "__main__":
    main()
