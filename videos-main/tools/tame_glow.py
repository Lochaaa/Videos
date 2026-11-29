#!/usr/bin/env python3
"""Tame a body 'glow' in a take: inside a box, compress over-bright warm highlights so skin, hands or a mark read as
LIT by the light, not as giving off light. Pixels below the threshold are untouched; the box edge is feathered.

Usage: tools/tame_glow.py in.mp4 out.mp4 --box x0,y0,x1,y1 [--thresh 150] [--keep 0.35] [--desat 0.25]
  --thresh  luma above which a pixel counts as glow (0-255)
  --keep    how much of the excess above the threshold is kept (0 = flat, 1 = unchanged)
  --desat   how much the tamed highlight is pulled toward grey (removes the 'hot' orange)
"""
import argparse
import json
import subprocess

import numpy as np


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                          "-of", "json", p], capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"], s["r_frame_rate"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst"); ap.add_argument("--box", required=True)
    ap.add_argument("--thresh", type=float, default=150); ap.add_argument("--keep", type=float, default=0.35)
    ap.add_argument("--desat", type=float, default=0.25)
    a = ap.parse_args()
    x0, y0, x1, y1 = map(int, a.box.split(","))
    w, h, fps = probe(a.src)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a.dst], stdin=subprocess.PIPE)
    H, W = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]).astype(float)
    feather = np.clip(edge / 24.0, 0, 1)
    n = 0
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(float)
        P = f[y0:y1, x0:x1]
        L = 0.299 * P[..., 0] + 0.587 * P[..., 1] + 0.114 * P[..., 2]
        warm = (P[..., 0] - P[..., 2]) > 30
        over = np.clip(L - a.thresh, 0, None)
        Lt = np.where(warm, L - over * (1 - a.keep), L)
        scale = (Lt / np.maximum(L, 1e-3))[..., None]
        Q = P * scale
        grey = Q.mean(-1, keepdims=True)
        amt = (np.clip(over / 40.0, 0, 1) * a.desat * warm)[..., None]
        Q = Q * (1 - amt) + grey * amt
        m = feather[..., None]
        f[y0:y1, x0:x1] = P * (1 - m) + Q * m
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{a.dst}: {n} frames")


if __name__ == "__main__":
    main()
