#!/usr/bin/env python3
"""Dim a glowing, thin cold-light outline that APPEARS during a take (e.g. the faint Perumal silhouette in S05-010),
without touching the saints, their white clay marks, the blue rim light that was already there, or the paper edge.

Director note 2026-11-20 (event 20261120-064957-7e24): "The silhouette should be even fainter on the outlines".

Per frame (on the raw take, before regrade and the film look):
  glow    = cyan excess (B - R - hue_min) on bright pixels, i.e. cold blue-white light lines
  new     = glow that is NOT within a few pixels of glow already present in the reference frame (frame 0, before the
            outline forms), so existing rim light on hair and skin is left alone
  region  = only inside --region (the silhouette's area); the painted paper edge is excluded
  bg      = the frame with thin lines removed (grey opening then closing, --win px)
  out     = f + (1 - keep) * mask * (bg - f); the mask is softened by a small blur
Usage: tools/dim_outline.py in.mp4 out.mp4 --region 380,0,880,720 [--keep 0.3] [--win 11] [--hue-min 35] [--grow 5] [--y-min 55] [--haze 0.7]
       [--target LEVEL | --measure]   (--measure prints each frame's outline level; --target caps it per frame)
       [--sheet frames.jpg --sheet-frames 24,48,72,96]
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regrade_take import paper_mask, probe, frames, FF  # noqa: E402


Y_MIN = 55.0
GROW = 5
HAZE = 0.0
REF = None
PAPER = None   # paper edge of the reference frame (static); a bright outline near the edge must not count as paper


def glow_map(f: np.ndarray, hue_min: float) -> np.ndarray:
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    return np.clip((B - R - hue_min) / 40.0, 0, 1) * np.clip((G - R - 5) / 30.0, 0, 1) * np.clip((Y - Y_MIN) / 40.0, 0, 1)


def filt(a: np.ndarray, flt) -> np.ndarray:
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(flt), np.float32)


def _run(a: np.ndarray, win: int, axis: int, fn) -> np.ndarray:
    r = win // 2
    pad = [(0, 0)] * a.ndim
    pad[axis] = (r, r)
    v = np.lib.stride_tricks.sliding_window_view(np.pad(a, pad, mode="edge"), win, axis=axis)
    return fn(v, axis=-1)


def opening(f: np.ndarray, win: int) -> np.ndarray:
    """Grey opening (min then max filter, square window), separable and on uint8 for speed."""
    a = np.clip(f, 0, 255).astype(np.uint8)
    a = _run(_run(a, win, 0, np.min), win, 1, np.min)
    a = _run(_run(a, win, 0, np.max), win, 1, np.max)
    # then a grey CLOSING (max then min): a cold line over saffron cloth is DARKER than the cloth in the red channel,
    # which the opening alone keeps (it left yellow-green streaks); open-close removes thin lines both ways
    a = _run(_run(a, win, 0, np.max), win, 1, np.max)
    a = _run(_run(a, win, 0, np.min), win, 1, np.min)
    return a.astype(np.float32)


def outline(f: np.ndarray, ref_glow_dil: np.ndarray, region: tuple, win: int, hue_min: float):
    """The outline mask m (0-1), the line-free background bg, and the outline's brightness level (98th percentile of
    its luma above the background, on the mask) for this frame."""
    x0, y0, x1, y1 = region
    g = glow_map(f, hue_min)
    new = np.clip(g - ref_glow_dil, 0, 1)
    m = np.zeros_like(new)
    m[y0:y1, x0:x1] = new[y0:y1, x0:x1]
    m = filt(m * 255, ImageFilter.MaxFilter(GROW)) / 255
    m = filt(m * 255, ImageFilter.GaussianBlur(GROW / 2.5)) / 255
    m = m * (1 - PAPER.reshape(m.shape))
    bg = opening(f, win)
    ex = (np.abs(f - bg) @ np.array([0.299, 0.587, 0.114], np.float32))[m > 0.5]
    level = float(np.percentile(ex, 98)) if ex.size > 200 else 0.0
    return m, bg, level


def process(f: np.ndarray, ref_glow_dil: np.ndarray, region: tuple, keep: float, win: int, hue_min: float) -> np.ndarray:
    x0, y0, x1, y1 = region
    g = glow_map(f, hue_min)
    new = np.clip(g - ref_glow_dil, 0, 1)
    m = np.zeros_like(new)
    m[y0:y1, x0:x1] = new[y0:y1, x0:x1]
    m = filt(m * 255, ImageFilter.MaxFilter(GROW)) / 255       # take in the soft glow around each line
    m = filt(m * 255, ImageFilter.GaussianBlur(GROW / 2.5)) / 255
    m = m * (1 - PAPER.reshape(m.shape))
    bg = opening(f, win)
    return apply(f, m, bg, keep, HAZE, region)


def apply(f: np.ndarray, m: np.ndarray, bg: np.ndarray, keep: float, haze: float, region: tuple) -> np.ndarray:
    x0, y0, x1, y1 = region
    out = f + (1 - keep) * m[..., None] * (bg - f)          # toward the line-free background, every channel
    if haze > 0 and REF is not None:
        # the translucent cyan wash inside the outline: light ADDED in the cyan direction since the reference frame
        d = out - REF   # measured AFTER the line pass, so line pixels are not dimmed twice (that left yellow streaks)
        add = np.clip(np.minimum(d[..., 1], d[..., 2]) - np.clip(d[..., 0], 0, None) - 4, 0, None)
        add = filt(add, ImageFilter.GaussianBlur(3))
        r = np.zeros_like(add)
        r[y0:y1, x0:x1] = add[y0:y1, x0:x1]
        r = r * (1 - PAPER.reshape(r.shape))
        out[..., 1] -= haze * r
        out[..., 2] -= haze * r
        out[..., 0] -= haze * 0.35 * r
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--region", required=True, help="x0,y0,x1,y1 in pixels: where the outline is")
    ap.add_argument("--keep", type=float, default=0.3, help="fraction of the outline's light that stays (0 = gone)")
    ap.add_argument("--win", type=int, default=11, help="opening window (odd, px): wider than the outline lines")
    ap.add_argument("--hue-min", type=float, default=35.0)
    ap.add_argument("--grow", type=int, default=5, help="mask growth (odd, px) to take in the glow halo")
    ap.add_argument("--y-min", type=float, default=55.0, help="dimmest light counted as outline glow")
    ap.add_argument("--haze", type=float, default=0.0, help="0-1: also remove this share of the cyan wash added since the reference frame")
    ap.add_argument("--target", type=float, default=None, help="cap the outline's brightness level (luma above "
                    "background, 98th pct) at this value per frame: frames brighter than it are dimmed down to it, "
                    "fainter frames stay as they are (overrides --keep); --haze scales with the dimming")
    ap.add_argument("--measure", action="store_true", help="print each frame's outline level and exit")
    ap.add_argument("--ref-frame", type=int, default=0, help="a frame before the outline forms")
    ap.add_argument("--sheet", default=None, help="write a before/after sheet instead of a video")
    ap.add_argument("--sheet-frames", default="24,48,72,96")
    a = ap.parse_args()
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    global Y_MIN, GROW, HAZE, REF, PAPER
    Y_MIN, GROW, HAZE = a.y_min, a.grow, a.haze
    region = tuple(int(v) for v in a.region.split(","))
    w, h = probe(inp)
    allf = list(frames(inp, w, h))
    ref = glow_map(allf[a.ref_frame], a.hue_min)
    REF = allf[a.ref_frame]
    PAPER = paper_mask(REF, 48)
    ref_dil = filt(ref * 255, ImageFilter.MaxFilter(9)) / 255
    if a.measure or a.target is not None:
        levels = [outline(f, ref_dil, region, a.win, a.hue_min)[2] for f in allf]
        if a.measure:
            print(" ".join(f"{n}:{v:.0f}" for n, v in enumerate(levels)))
            return
        lv = np.array(levels, np.float32)
        k = np.exp(-0.5 * (np.arange(-6, 7) / 3.0) ** 2); k /= k.sum()
        lv = np.convolve(np.pad(lv, 6, mode="edge"), k, mode="valid")          # no frame-to-frame flicker
        keeps = np.clip(a.target / np.maximum(lv, 1e-3), 0, 1)
        print("keep per frame: " + " ".join(f"{n}:{v:.2f}" for n, v in enumerate(keeps) if n % 8 == 0))
        sel = range(len(allf)) if not a.sheet else [min(int(v), len(allf) - 1) for v in a.sheet_frames.split(",")]
        outs = {}
        for n in sel:
            m, bg, _ = outline(allf[n], ref_dil, region, a.win, a.hue_min)
            outs[n] = apply(allf[n], m, bg, float(keeps[n]), a.haze * (1 - float(keeps[n])), region)
            if not a.sheet:
                pass
        if a.sheet:
            rows = [np.concatenate([allf[n], outs[n]], 1) for n in sel]
            Image.fromarray(np.clip(np.concatenate(rows, 0), 0, 255).astype(np.uint8)).resize((w, h * len(rows) // 2)).save(out, quality=92)
            print(f"wrote {out}")
            return
        enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                                "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        for n in range(len(allf)):
            enc.stdin.write(np.clip(outs[n], 0, 255).astype(np.uint8).tobytes())
        enc.stdin.close(); enc.wait()
        print(f"wrote {out}")
        return
    if a.sheet:
        rows = []
        for n in (int(v) for v in a.sheet_frames.split(",")):
            n = min(n, len(allf) - 1)
            o = process(allf[n], ref_dil, region, a.keep, a.win, a.hue_min)
            rows.append(np.concatenate([allf[n], o], 1))
        Image.fromarray(np.clip(np.concatenate(rows, 0), 0, 255).astype(np.uint8)).resize((w, h * len(rows) // 2)).save(out, quality=92)
        print(f"wrote {out}")
        return
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in allf:
        enc.stdin.write(np.clip(process(f, ref_dil, region, a.keep, a.win, a.hue_min), 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
