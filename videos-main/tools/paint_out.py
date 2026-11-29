#!/usr/bin/env python3
"""Paint out an unwanted light (e.g. a lamp the video model added) in a LOCKED-camera take, frame by frame.

Inside a box, every warm (lamp-lit) pixel is replaced by that frame's own wall colour (sampled from a
reference strip next to the box) plus a faint ghost of the original shapes, so the patch follows lightning
flashes and grain instead of sitting there as a static dark rectangle. Edges are feathered.

Usage: tools/paint_out.py in.mp4 out.mp4 --box x0,y0,x1,y1 --ref x0,y0,x1,y1 [--flame x0,y0,x1,y1] [--warm 25] [--ghost 0.18]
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
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--box", required=True); ap.add_argument("--ref", required=True)
    ap.add_argument("--flame", default="", help="x0,y0,x1,y1 of a flame to blank out completely")
    ap.add_argument("--warm", type=float, default=25); ap.add_argument("--ghost", type=float, default=0.18)
    a = ap.parse_args()
    x0, y0, x1, y1 = map(int, a.box.split(",")); rx0, ry0, rx1, ry1 = map(int, a.ref.split(","))
    w, h, fps = probe(a.src)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a.dst], stdin=subprocess.PIPE)
    H, W = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:H, 0:W]
    edge = np.minimum.reduce([xx, W - 1 - xx, yy, (H - 1 - yy) * 2.5]).astype(float)
    alpha = np.clip(edge / 8.0, 0, 1)[..., None]
    n = 0
    while True:
        buf = dec.stdout.read(w * h * 3)
        if len(buf) < w * h * 3:
            break
        f = np.frombuffer(buf, np.uint8).reshape(h, w, 3).astype(float)
        P = f[y0:y1, x0:x1]
        mu = f[ry0:ry1, rx0:rx1].reshape(-1, 3).mean(0)
        lum = P.mean(-1, keepdims=True)
        new = mu + (lum - lum.mean()) * a.ghost
        warm = (P[..., 0] - P[..., 2]) > a.warm
        hot = P.mean(-1) > max(mu.mean() * 3.0, 110)   # the flame's white-hot core is bright but not 'warm'
        warm = warm | hot
        out = P.copy()
        out[warm] = new[warm]
        dark_niche = ~warm & (P.mean(-1) < mu.mean() * 2.2)
        out[dark_niche] = new[dark_niche]
        if a.flame:   # the flame and a small halo become plain wall colour, no ghost
            fx0, fy0, fx1, fy1 = map(int, a.flame.split(","))
            out[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0] = mu
        f[y0:y1, x0:x1] = P * (1 - alpha) + out * alpha
        enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
        n += 1
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"{a.dst}: {n} frames")


if __name__ == "__main__":
    main()
