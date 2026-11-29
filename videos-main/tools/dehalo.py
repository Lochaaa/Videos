#!/usr/bin/env python3
"""Flatten a glow on the WALL behind a figure (reads as a halo) without touching the figure.

Per frame: wall pixels are picked by colour (bright cream/yellow wall: luma > --lmin, R-G < --rg, R-B > --rb) inside a
soft ellipse centred behind the head; up to --k of each is replaced (Gaussian falloff) by itself times --tint, which takes
the cream glow to the warm ochre of the wall further out. Skin (more orange), hair, the white clay
marks (low saturation) and saturated cloth fail the colour test and are left alone. Locked-camera shots only.

Usage: tools/dehalo.py in.mp4 out.mp4 --center X,Y --radius RX,RY [--k 0.7 --lmin 150 --rg 38 --rb 60 --tint 0.87,0.66,0.40]
"""
import argparse, subprocess
import numpy as np
from PIL import Image, ImageFilter
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("out")
ap.add_argument("--center", required=True); ap.add_argument("--radius", required=True)
ap.add_argument("--k", type=float, default=0.32); ap.add_argument("--lmin", type=float, default=150)
ap.add_argument("--rg", type=float, default=38); ap.add_argument("--rb", type=float, default=60)
ap.add_argument("--tint", default="0.87,0.66,0.40", help="per-channel multiplier at full strength (cream -> ochre)")
a = ap.parse_args(); a.tint = [float(v) for v in a.tint.split(",")]
cx, cy = map(float, a.center.split(",")); rx, ry = map(float, a.radius.split(","))
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "csv=p=0", a.src], capture_output=True, text=True, check=True).stdout.strip().split(",")
W, H, fps = int(probe[0]), int(probe[1]), probe[2]
yy, xx = np.mgrid[0:H, 0:W]
G = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))[..., None].astype(np.float32)
dec = subprocess.Popen([FF, "-v", "error", "-i", a.src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", a.out], stdin=subprocess.PIPE)
n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    L = 0.299 * r + 0.587 * g + 0.114 * b
    wall = ((L > a.lmin) & ((r - g) < a.rg) & ((r - b) > a.rb)).astype(np.uint8) * 255
    m = np.asarray(Image.fromarray(wall).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
    w = m * G * a.k
    # pull the cream glow toward the warm ochre of the wall further out (keeps the hue; never greys it)
    o = f * (1 - w) + f * np.array(a.tint, np.float32) * w
    enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.wait()
print(a.out, n, "frames")
