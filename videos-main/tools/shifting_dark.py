#!/usr/bin/env python3
""""The darkness shifting around": the unseen presence felt as moving darkness, never a shape (free post effect).

Director 2026-11-18 (huddle, ~1:31-1:40): the Lord jostles the three for space; keep Him unseen ("pressure and light"
only, gita respect rules) but let the darkness itself move. Only DARK pixels (the room between and behind the saints)
are touched, weighted toward the centre of the frame (the middle of their circle):
  * slow drifting patches of deeper / lighter dark (low-frequency noise, keys every --period frames, eased in time)
  * a faint heat-haze warp of the same dark areas (max --warp px), so the dark seems to stir
Faces, bodies and the door light (bright pixels) are left alone, so no figure, face or silhouette can appear.
Optional --gain darkens the whole take first (per-channel R,G,B). Run on the RAW take, then tools/post_look.py.

Usage: tools/shifting_dark.py in.mp4 out.mp4 [--amount 0.55] [--warp 4] [--period 18] [--center 640,330]
                              [--spread 380,260] [--gain 0.7,0.72,0.8] [--ramp 0:24] [--seed 7]
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FF = FF if Path(FF).exists() else "ffmpeg"


def read_all(p: Path) -> np.ndarray:
    w, h = (int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                            "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip().split(",")[:2])
    r = subprocess.run([FF, "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)


def field(rng: np.random.Generator, n_keys: int, w: int, h: int, gw: int = 9, gh: int = 6) -> list[np.ndarray]:
    """n_keys smooth random fields in [-1, 1] (a coarse grid upsampled bicubically)."""
    out = []
    for _ in range(n_keys):
        g = rng.uniform(-1, 1, (gh, gw)).astype(np.float32)
        im = Image.fromarray(((g + 1) * 127.5).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out.append(np.asarray(im, np.float32) / 127.5 - 1)
    return out


def at(keys: list[np.ndarray], i: int, period: int) -> np.ndarray:
    k, t = divmod(i, period)
    t = t / period
    t = t * t * (3 - 2 * t)   # ease, so the drift has no visible beat
    return keys[k] * (1 - t) + keys[k + 1] * t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--amount", type=float, default=0.55); ap.add_argument("--warp", type=float, default=4.0)
    ap.add_argument("--period", type=int, default=18); ap.add_argument("--center", default="640,330")
    ap.add_argument("--spread", default="380,260"); ap.add_argument("--gain", default="")
    ap.add_argument("--ramp", default="", help="a:b frames over which the effect fades in (default: full from frame 0)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--dark-max", dest="dark_max", type=float, default=55, help="luma above which pixels are never touched")
    a = ap.parse_args()
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    fr = read_all(inp)
    n, h, w = fr.shape[:3]
    rng = np.random.default_rng(a.seed)
    nk = n // a.period + 2
    fb, fx, fy = field(rng, nk, w, h), field(rng, nk, w, h, 6, 4), field(rng, nk, w, h, 6, 4)
    cx, cy = (float(v) for v in a.center.split(",")); sx, sy = (float(v) for v in a.spread.split(","))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    centre = 0.35 + 0.65 * np.exp(-0.5 * (((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2))
    gain = np.array([float(v) for v in a.gain.split(",")], np.float32) if a.gain else None
    r0, r1 = (int(v) for v in a.ramp.split(":")) if a.ramp else (0, 0)
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for i in range(n):
        f = fr[i].astype(np.float32)
        if gain is not None:
            f = f * gain
        luma = f @ np.array([0.299, 0.587, 0.114], np.float32)
        dark = np.clip((a.dark_max - luma) / 35, 0, 1)   # 1 in the dark room, 0 on lit skin, cloth, marks, door light
        # figure guard: warm (skin, cloth) or bright pixels of the ORIGINAL frame, grown by a margin, are never touched,
        # so faces, hair edges and bodies never shimmer and no shape can form out of them
        f0 = fr[i].astype(np.int16)
        fig = ((f0[..., 0] > f0[..., 2] + 4) | (f0.max(-1) > 90)).astype(np.uint8) * 255
        fig = np.asarray(Image.fromarray(fig).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
        dark = dark * (1 - fig)
        ramp = 1.0 if not a.ramp else float(np.clip((i - r0) / max(1, r1 - r0), 0, 1))
        wgt = dark * centre * ramp
        # heat-haze warp of the dark only
        dx, dy = at(fx, i, a.period) * a.warp * wgt, at(fy, i, a.period) * a.warp * wgt
        sxi = np.clip(xx + dx, 0, w - 1).astype(np.int32); syi = np.clip(yy + dy, 0, h - 1).astype(np.int32)
        g = f[syi, sxi]
        # drifting deeper / lighter patches of dark
        b = 1 + a.amount * at(fb, i, a.period) * wgt
        g = g * b[..., None]
        o = g * wgt[..., None] + f * (1 - wgt[..., None])
        enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"wrote {out} ({n} frames)")


if __name__ == "__main__":
    main()
