#!/usr/bin/env python3
"""Erase one extra white clay mark that a video model added for part of a take, following it frame by frame (free fix).

Why: in a big body movement the model sometimes doubles a mark (director 2026-11-18, S03-020 take-04: while Poigai sits
up, his left upper arm carries the old patch sliding down the arm AND a new one at the shoulder for ~1.2 s).

How: the mark's centre is given at a few frames (--track "f:x,y;f:x,y;..."), linearly interpolated in between. In each
frame the white mark blob nearest that centre (within --radius px) is found, dilated 3 px, and refilled from the
surrounding skin by normalised blur (blur(frame*keep)/blur(keep), so the arm's own shading carries across), with a
feathered edge. --fade "a:b" ramps the erase in over frames a..b so the mark fades rather than pops. Run on the RAW take,
then tools/post_look.py.

Usage: tools/erase_mark.py in.mp4 out.mp4 --track "42:1017,585;56:959,460;70:1006,468" [--fade 41:45] [--radius 30]
Refuses to overwrite out.mp4. Prints, per frame, the blob found (or none).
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
    w, h = (int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                            "stream=width,height", "-of", "csv=p=0", str(p)],
                                           capture_output=True, text=True, check=True).stdout.strip().split(",")[:2])
    r = subprocess.run([FF, "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3).copy()


def mark_mask(f: np.ndarray) -> np.ndarray:
    f = f.astype(np.int16)
    mx, mn = f.max(-1), f.min(-1)
    return (mx > 105) & ((mx - mn) < 0.4 * mx)


def blob_at(m: np.ndarray, cx: int, cy: int, r: int) -> np.ndarray | None:
    """The connected white blob containing / nearest (cx, cy) inside a (2r)^2 window (4-connected flood fill)."""
    h, w = m.shape
    y0, y1, x0, x1 = max(0, cy - r), min(h, cy + r), max(0, cx - r), min(w, cx + r)
    ys, xs = np.nonzero(m[y0:y1, x0:x1])
    if len(ys) == 0:
        return None
    k = int(np.argmin((ys + y0 - cy) ** 2 + (xs + x0 - cx) ** 2))
    seed = (ys[k] + y0, xs[k] + x0)
    out = np.zeros_like(m)
    out[seed] = True
    st = [seed]
    lim = (max(0, cy - 2 * r), min(h, cy + 2 * r), max(0, cx - 2 * r), min(w, cx + 2 * r))
    while st:
        y, x = st.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if lim[0] <= yy < lim[1] and lim[2] <= xx < lim[3] and m[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True
                st.append((yy, xx))
    return out


def blur(a: np.ndarray, s: float) -> np.ndarray:
    """Separable Gaussian blur in numpy (edge-padded); used on a small window only."""
    r = int(3 * s)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2).astype(np.float32)
    k /= k.sum()
    a = a.astype(np.float32)
    pad = [(r, r), (r, r)] + [(0, 0)] * (a.ndim - 2)
    p = np.pad(a, pad, mode="edge")
    p = sum(k[i] * p[i:i + a.shape[0]] for i in range(2 * r + 1))
    return sum(k[i] * p[:, i:i + a.shape[1]] for i in range(2 * r + 1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--track", required=True); ap.add_argument("--fade", default="")
    ap.add_argument("--radius", type=int, default=30)
    a = ap.parse_args()
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    keys = sorted((int(f), tuple(int(v) for v in xy.split(","))) for f, xy in (k.split(":") for k in a.track.split(";")))
    fr = read_all(inp)
    f0, f1 = keys[0][0], keys[-1][0]
    fa, fb = (int(v) for v in a.fade.split(":")) if a.fade else (f0, f0)
    res = []
    for i, f in enumerate(fr):
        if not (min(f0, fa) <= i <= f1):
            res.append(f)
            continue
        kk = [k for k in keys if k[0] <= i] or keys[:1]
        lo = kk[-1]
        hi = next((k for k in keys if k[0] >= i), keys[-1])
        t = 0 if hi[0] == lo[0] else (i - lo[0]) / (hi[0] - lo[0])
        cx = int(round(lo[1][0] + t * (hi[1][0] - lo[1][0])))
        cy = int(round(lo[1][1] + t * (hi[1][1] - lo[1][1])))
        b = blob_at(mark_mask(f), cx, cy, a.radius)
        if b is None or b.sum() < 40:
            print(f"frame {i}: no blob near ({cx},{cy})")
            res.append(f)
            continue
        m = np.asarray(Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)), np.float32) / 255
        W = 3 * a.radius   # work in a window around the mark
        y0, y1 = max(0, cy - W), min(f.shape[0], cy + W)
        x0, x1 = max(0, cx - W), min(f.shape[1], cx + W)
        mw = m[y0:y1, x0:x1]
        fw = f[y0:y1, x0:x1].astype(np.float32)
        # fill only from skin, so the dark background beside the arm's outline is never pulled into the arm
        skin = ((fw[..., 0] > fw[..., 2] + 8) & (fw[..., 0] > 40) & (fw.max(-1) < 235)).astype(np.float32)
        keep = (1 - mw) * skin
        fill = blur(fw * keep[..., None], 6) / np.maximum(blur(keep, 6), 1e-3)[..., None]
        wgt = 1.0 if i >= fb else max(0.0, (i - fa + 1) / (fb - fa + 1))
        soft = np.clip(blur(mw, 1.2) * 1.4, 0, 1)[..., None] * wgt
        o = f.copy()
        o[y0:y1, x0:x1] = np.clip(fw * (1 - soft) + fill * soft, 0, 255).astype(np.uint8)
        res.append(o)
        ys, xs = np.nonzero(b)
        print(f"frame {i}: blob {len(ys)} px at ({int(xs.mean())},{int(ys.mean())}) erased x{wgt:.2f}")
    h, w = fr.shape[1:3]
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in res:
        enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
