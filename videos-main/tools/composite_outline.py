#!/usr/bin/env python3
"""Composite a faint light outline (e.g. Perumal's silhouette) onto a take that was generated WITHOUT it, so the
outline stays exactly as faint as approved and can never brighten, grow hands or a face (the video model did all of
these when asked to animate it; S05-015, director notes 2026-11-20).

Inputs:
  take       the generated take (saints only), started from CLEAN = ORIG with the outline painted out
  --orig     the frame WITH the outline (here: the last frame of the approved previous shot)
  --clean    the same frame with the outline painted out (Codex edit, tone-matched)
Layer:
  L = the outline's thin cold light lines: the grey top-hat (ORIG - opening) where it is cold (blue above red), present
      in ORIG but not in CLEAN, inside --region; other small Codex differences are not part of L
Per frame n:
  out = take[n] + L shifted by (dx(n), dy(n))  +  w(n) * (ORIG - take[0] - L)
  w(n) fades 1 -> 0 over --blend frames, so frame 0 is EXACTLY ORIG (a seamless join with the previous shot) and the
  small Codex differences dissolve away while the motion starts.
  dx/dy follow --path "frame:dx,dy;frame:dx,dy;..." (smoothstep between keys), e.g. drifting toward each saint as he
  sways, as if its shoulders brushed his.
Usage: tools/composite_outline.py take.mp4 out.mp4 --orig a.png --clean b.png --region 300,0,900,720
       [--path "0:0,0;20:-14,0;40:0,0;56:14,0;76:0,0"] [--gain 1.0] [--blend 12] [--sheet s.jpg]
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regrade_take import probe, frames, FF  # noqa: E402


def smooth(t: float) -> float:
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def path_at(keys: list[tuple[int, float, float]], n: int) -> tuple[float, float]:
    if n <= keys[0][0]:
        return keys[0][1], keys[0][2]
    for (f0, x0, y0), (f1, x1, y1) in zip(keys, keys[1:]):
        if f0 <= n <= f1:
            s = smooth((n - f0) / max(f1 - f0, 1))
            return x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
    return keys[-1][1], keys[-1][2]


def shift(a: np.ndarray, dx: float, dy: float) -> np.ndarray:
    """Sub-pixel translate (bilinear), zeros outside."""
    h, w = a.shape[:2]
    ix, iy = int(np.floor(dx)), int(np.floor(dy))
    fx, fy = dx - ix, dy - iy
    def sh(b, sx, sy):
        o = np.zeros_like(b)
        ys, yd = (slice(0, h - sy), slice(sy, h)) if sy >= 0 else (slice(-sy, h), slice(0, h + sy))
        xs, xd = (slice(0, w - sx), slice(sx, w)) if sx >= 0 else (slice(-sx, w), slice(0, w + sx))
        o[yd, xd] = b[ys, xs]
        return o
    return ((1 - fx) * (1 - fy) * sh(a, ix, iy) + fx * (1 - fy) * sh(a, ix + 1, iy)
            + (1 - fx) * fy * sh(a, ix, iy + 1) + fx * fy * sh(a, ix + 1, iy + 1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("take"); ap.add_argument("out")
    ap.add_argument("--orig", required=True); ap.add_argument("--clean", required=True)
    ap.add_argument("--region", required=True, help="x0,y0,x1,y1 where the outline is")
    ap.add_argument("--path", default="0:0,0", help="frame:dx,dy;... drift of the outline (px)")
    ap.add_argument("--gain", type=float, default=1.0, help="outline strength (1 = as in --orig)")
    ap.add_argument("--blend", type=int, default=12, help="frames over which frame 0 dissolves from --orig into the take")
    ap.add_argument("--sheet", default=None, help="write a sheet of frames 0,24,48,72,96 instead of a video")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    w, h = probe(Path(a.take))
    orig = np.asarray(Image.open(a.orig).convert("RGB").resize((w, h), Image.LANCZOS), np.float32)
    clean = np.asarray(Image.open(a.clean).convert("RGB").resize((w, h), Image.LANCZOS), np.float32)
    x0, y0, x1, y1 = (int(v) for v in a.region.split(","))
    from dim_outline import opening   # noqa: E402
    lum = np.array([0.299, 0.587, 0.114], np.float32)
    th = np.clip(orig - opening(orig, 15), 0, None)        # thin bright lines of the original
    thc = np.clip(clean - opening(clean, 15), 0, None)     # ... and of the clean frame
    cold = np.clip((th[..., 2] - th[..., 0] - 2) / 8.0, 0, 1)
    new = np.clip(((th @ lum) - (thc @ lum) - 3) / 6.0, 0, 1)   # in the original but not in the clean frame
    reg = np.zeros((h, w), np.float32); reg[y0:y1, x0:x1] = 1
    L = th * (cold * new * reg)[..., None]
    keys = []
    for k in a.path.split(";"):
        f, xy = k.split(":"); dx, dy = xy.split(",")
        keys.append((int(f), float(dx), float(dy)))
    takef = list(frames(Path(a.take), w, h))
    resid = orig - takef[0] - L
    outs = []
    sel = [0, 24, 48, 72, min(96, len(takef) - 1)] if a.sheet else range(len(takef))
    for n in sel:
        dx, dy = path_at(keys, n)
        wgt = 1 - smooth(n / max(a.blend, 1))
        outs.append(takef[n] + a.gain * shift(L, dx, dy) + wgt * resid)
    if a.sheet:
        Image.fromarray(np.clip(np.concatenate(outs, 0), 0, 255).astype(np.uint8)).resize((w // 2, h * len(outs) // 2)).save(out, quality=92)
        print(f"wrote {out}")
        return
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for o in outs:
        enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
