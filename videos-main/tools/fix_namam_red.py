#!/usr/bin/env python3
"""Stop a namam's red centre line at the top of the white base (free per-frame paint fix on a RAW take).

Thenkalai namam: the red line runs down the centre of the white U and ends ABOVE the base; the base bar and the white
stem onto the nose stay plain white (director 2026-11-18, cut v013 1:42, S05-024: "the red line extended into the
white base, ideally the red line should stay above").

Per frame:
  * red pixels in a column band around the line: R-B > 40 and R-G > 35 (tuned on the blue-lit storm frames)
  * the line's centre x per row = median of its red pixels
  * base top = first row (below the line's top) where the skin gaps on both sides of the line turn white for 4 rows
  * every red pixel from the base top down (dilated 2 px for the fringe) is refilled with the white paste beside it,
    copied from a horizontal offset so the paste's grain survives; a 1 px feather blends the edge
Writes <out> (refuses to overwrite) and prints the base row found per frame.

Usage: tools/fix_namam_red.py <in.mp4> <out.mp4> [--xband 560:760] [--yband 0:720] [--light cool|warm] [--gap 14] [--shape bar|v]
                              [--sheet before_after.png]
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
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                          str(p)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = (int(x) for x in out.split(",")[:2])
    r = subprocess.run([FF, "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3).copy()


LIGHT = "cool"   # "cool": blue-lit storm frames; "warm": the golden presence/darshan frames (cream paste, gold crown)


def is_red(f: np.ndarray) -> np.ndarray:
    if LIGHT == "warm":   # srichurnam ~(230,80,20); the gold crown ~(184,119,59) must not count
        return (f[..., 0] > 150) & ((f[..., 0] - f[..., 1]) > 100) & (f[..., 2] < 100)
    return ((f[..., 0] - f[..., 2]) > 40) & ((f[..., 0] - f[..., 1]) > 35)


def is_white(f: np.ndarray) -> np.ndarray:
    if LIGHT == "warm":   # cream paste ~(240,222,205)
        return (f.min(-1) > 160) & ((f.max(-1) - f.min(-1)) < 70)
    return (f[..., 2] > 105) & ((f[..., 2] - f[..., 0]) > 15) & (f[..., 1] > 65)


def fix_frame(fr: np.ndarray, x0: int, x1: int, y0: int, y1: int, gap: int = 14) -> tuple[np.ndarray, int | None]:
    f = fr.astype(np.int16)
    red = np.zeros(f.shape[:2], bool)
    red[y0:y1, x0:x1] = is_red(f[y0:y1, x0:x1])
    white = is_white(f)
    rows = np.nonzero(red.sum(1) >= 3)[0]
    if len(rows) == 0:
        return fr, None
    cx = {int(y): int(np.median(np.nonzero(red[y])[0])) for y in rows}
    half = int(np.median([np.ptp(np.nonzero(red[y])[0]) for y in rows]) // 2) + 3
    base, run = None, 0
    for y in range(int(rows.min()) + 8, int(rows.max()) + 1):
        c = cx.get(y) or cx[min(cx, key=lambda r: abs(r - y))]
        left = white[y, c - half - gap:c - half]
        right = white[y, c + half:c + half + gap]
        if left.mean() > 0.6 and right.mean() > 0.6:
            run += 1
            if run == 4:
                base = y - 3
                break
        else:
            run = 0
    if base is None:
        return fr, None
    m = np.zeros_like(red)
    m[base:] = red[base:]
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    m[:base] = False
    out = f.copy()
    ys, xs = np.nonzero(m)
    for y, x in zip(ys, xs):
        for d in (2 * half + 4, 2 * half + 8, 2 * half, 2 * half + 12, 2 * half - 4):
            for s in (-1, 1):
                xx = x + s * d
                if 0 <= xx < f.shape[1] and white[y, xx] and not m[y, xx]:
                    out[y, x] = f[y, xx]
                    break
            else:
                continue
            break
        else:   # no white source: the row's white mean
            wr = white[y, max(0, x - 60):x + 60]
            if wr.any():
                out[y, x] = f[y, max(0, x - 60):x + 60][wr].mean(0)
    feather = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
    o = out * np.maximum(feather, m[..., None]) + f * (1 - np.maximum(feather, m[..., None]))
    return np.clip(o, 0, 255).astype(np.uint8), base


def fix_frame_v(fr: np.ndarray, x0: int, x1: int, y0: int, y1: int, gap: int = 0,
                force_base: int | None = None) -> tuple[np.ndarray, int | None]:
    """Small namams whose base closes in a V into the nose stem (Perumal, golden light, 2026-11-18).
    The line = the longest vertical run of red in the band (crown jewels are short blobs); the red ends where white
    paste touches the line on BOTH sides for 2 rows (the end of the inner opening); below that the line is refilled
    with the median of the white paste within 7 px (the face is too small for grain to matter)."""
    f = fr.astype(np.int16)
    red = np.zeros(f.shape[:2], bool)
    red[y0:y1, x0:x1] = is_red(f[y0:y1, x0:x1])
    white = is_white(f)
    col = red[y0:y1].sum(0)
    if col.max() < 6:
        return fr, None
    lc = int(np.argmax(col))
    near = red[y0:y1, max(0, lc - 20):lc + 21].sum(1)   # the line's width per row (it grows in a push-in)
    hw = max(6, int(np.median(near[near > 0])) // 2 + 4) if (near > 0).any() else 6
    band = np.zeros_like(red)
    band[:, max(0, lc - hw):lc + hw + 1] = True
    line = red & band
    rows = np.nonzero(line.sum(1) >= 1)[0]
    if len(rows) < 6:
        return fr, None
    top, bot = int(rows.min()), int(rows.max())
    base, run = force_base, 0
    for y in (range(top + 4, bot + 1) if force_base is None else []):
        xs = np.nonzero(line[y])[0]
        if len(xs) == 0:
            run = 0
            continue
        l, r = int(xs.min()), int(xs.max())
        lw = white[y, max(0, l - 4 - gap):l].any()   # 1-2 antialiased px sit between the red and the paste
        rw = white[y, r + 1:r + 5 + gap].any()
        run = run + 1 if (lw and rw) else 0
        if run == 2:
            base = y - 1
            break
    if base is None:
        return fr, None
    m = np.zeros_like(red)
    m[base:bot + 3] = line[base:bot + 3]
    # the wedge tip and the line's edges are antialiased orange that the strict red test misses: below the base,
    # inside the line's band, any orange-red that is not paste goes too
    loose = ((f[..., 0] - f[..., 1]) > 45) & ((f[..., 0] - f[..., 2]) > 60)
    m[base:bot + 8] |= (loose & band)[base:bot + 8]
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    m[:base] = False
    m &= ~white
    out = f.copy()
    for y, x in zip(*np.nonzero(m)):
        win = (slice(max(0, y - 7), y + 8), slice(max(0, x - 7), x + 8))
        wv = white[win] & ~m[win]
        if wv.any():
            out[y, x] = np.median(f[win][wv], axis=0)
    feather = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32)[..., None] / 255
    k = np.maximum(feather, m[..., None])
    return np.clip(out * k + f * (1 - k), 0, 255).astype(np.uint8), base


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--xband", default="560:760"); ap.add_argument("--yband", default="0:720")
    ap.add_argument("--sheet", help="write a before/after crop sheet here")
    ap.add_argument("--light", choices=["cool", "warm"], default="cool")
    ap.add_argument("--gap", type=int, default=14, help="px beside the line tested for the white base (smaller for small faces)")
    ap.add_argument("--shape", choices=["bar", "v"], default="bar", help="bar: flat white base (the Alvars); v: base closing in a V (Perumal)")
    a = ap.parse_args()
    global LIGHT
    LIGHT = a.light
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    x0, x1 = (int(v) for v in a.xband.split(":")); y0, y1 = (int(v) for v in a.yband.split(":"))
    fr = read_all(inp)
    h, w = fr.shape[1:3]
    fixed, bases = [], []
    for f in fr:
        o, b = (fix_frame_v(f, x0, x1, y0, y1, 0) if a.shape == "v" else fix_frame(f, x0, x1, y0, y1, a.gap))
        fixed.append(o); bases.append(b)
    if a.shape == "v":   # a frame whose base strays from its neighbours' (a one-frame misread) is redone at their median
        for i, b in enumerate(bases):
            nb = [x for x in bases[max(0, i - 3):i] + bases[i + 1:i + 4] if x is not None]
            if nb and (b is None or abs(b - int(np.median(nb))) > 6):
                fixed[i], bases[i] = fix_frame_v(fr[i], x0, x1, y0, y1, 0, force_base=int(np.median(nb)))
                print(f"frame {i}: base {b} -> {bases[i]} (neighbours)")
    print("base row per frame:", bases)
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for o in fixed:
        enc.stdin.write(o.tobytes())
    enc.stdin.close(); enc.wait()
    if a.sheet:
        idx = sorted({0, len(fr) // 3, 2 * len(fr) // 3, len(fr) - 1})
        cx0, cx1, cy0, cy1 = max(0, x0 - 40), min(w, x1 + 40), max(0, y0 - 20), min(h, max(y1, y0 + 380))
        z = max(1, 300 // (cx1 - cx0))   # small faces are enlarged
        cw, ch = (cx1 - cx0) * z, (cy1 - cy0) * z
        sheet = Image.new("RGB", (cw * len(idx), ch * 2))
        for j, i in enumerate(idx):
            for k, src in enumerate((fr[i], fixed[i])):
                sheet.paste(Image.fromarray(src[cy0:cy1, cx0:cx1]).resize((cw, ch), Image.NEAREST), (cw * j, ch * k))
        sheet.save(a.sheet)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
