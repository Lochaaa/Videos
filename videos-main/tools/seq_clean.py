#!/usr/bin/env python3
"""Lock what must not move: paste only the moving parts of a Codex "moments later" drawing onto the keyframe.

Codex re-paints the whole picture on every edit, so faces, marks and paper texture shift a little in every drawing;
played in sequence that reads as jitter, not as life. This script
  1. aligns the drawing to the approved keyframe (SIFT feature match + RANSAC homography; sub-pixel warp),
  2. copies ONLY the named regions (flames, petals, leaves, one person's mouth...) through soft-edged masks,
  3. keeps every other pixel identical to --onto (default: the keyframe). Pass the previous cleaned drawing as
     --onto so a person's change (a head turn, a smile) persists into the following drawings.
"protect" regions (faces, marks) are never taken from the drawing unless named in --use explicitly.

Usage:
  tools/seq_clean.py <key.png> <drawing.png> <out.png> --regions regions.json --use fire,lamps,petals
                     [--onto prev-clean.png] [--no-align] [--feather 14]
  regions.json (coordinates in key.png pixels; a region is one shape or a list of shapes):
    {"fire":  {"rect": [x0, y0, x1, y1]},
     "lamps": [{"ellipse": [cx, cy, rx, ry]}, {"rect": [...], "feather": 6}],
     "sway":  {"poly": [[x, y], [x, y], ...]},
     "boy":   {"ellipse": [...], "person": true},     # "person": a deliberate change inside a protected area
     "protect": [{"ellipse": [...]}, ...]}           # faces/marks: never taken by the non-person regions
Writes <out.png> and <out>.prompt.md (the recipe; there is no new prompt) and prints alignment + drift numbers
(mean absolute grey difference between the aligned drawing and the keyframe inside each region: high numbers in
"protect" mean Codex redrew those faces, which is exactly why they are not taken).
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def rgb(path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def align(key: np.ndarray, drw: np.ndarray) -> tuple[np.ndarray, str]:
    h, w = key.shape[:2]
    if drw.shape[:2] != (h, w):
        drw = cv2.resize(drw, (w, h), interpolation=cv2.INTER_LANCZOS4)
    g1, g2 = (cv2.cvtColor(x, cv2.COLOR_RGB2GRAY) for x in (key, drw))
    sift = cv2.SIFT_create(nfeatures=6000)
    k1, d1 = sift.detectAndCompute(g1, None)
    k2, d2 = sift.detectAndCompute(g2, None)
    good = []
    for m in cv2.BFMatcher().knnMatch(d2, d1, k=2):
        if len(m) == 2 and m[0].distance < 0.75 * m[1].distance:
            good.append(m[0])
    if len(good) < 30:
        return drw, f"align: only {len(good)} matches, NOT aligned (resized only)"
    src = np.float32([k2[m.queryIdx].pt for m in good])
    dst = np.float32([k1[m.trainIdx].pt for m in good])
    hm, inl = cv2.findHomography(src, dst, cv2.RANSAC, 2.0, maxIters=5000, confidence=0.999)
    inl = inl.ravel().astype(bool)
    err = np.linalg.norm(cv2.perspectiveTransform(src[inl][None], hm)[0] - dst[inl], axis=1)
    out = cv2.warpPerspective(drw, hm, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # how far the drawing had drifted: displacement of the frame corners
    c = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    shift = np.abs(cv2.perspectiveTransform(c[None], hm)[0] - c).max()
    return out, (f"align: {inl.sum()}/{len(good)} inliers, median residual {np.median(err):.2f}px, "
                 f"max corner correction {shift:.1f}px")


def shape_mask(size, shapes, feather) -> np.ndarray:
    if isinstance(shapes, dict):
        shapes = [shapes]
    acc = np.zeros(size[::-1], np.float32)
    for s in shapes:
        im = Image.new("L", size, 0)
        dr = ImageDraw.Draw(im)
        if "rect" in s:
            dr.rectangle(s["rect"], fill=255)
        elif "ellipse" in s:
            cx, cy, rx, ry = s["ellipse"]
            dr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
        elif "poly" in s:
            dr.polygon([tuple(p) for p in s["poly"]], fill=255)
        f = s.get("feather", feather)
        if f:
            im = im.filter(ImageFilter.GaussianBlur(f / 2))
        acc = np.maximum(acc, np.asarray(im, np.float32) / 255)
    return acc


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("key"); ap.add_argument("drawing"); ap.add_argument("out")
    ap.add_argument("--regions", required=True)
    ap.add_argument("--use", required=True, help="comma-separated region names to take from the drawing")
    ap.add_argument("--onto", help="image to paste onto (default: the keyframe); must already be in key geometry")
    ap.add_argument("--no-align", action="store_true", help="drawing is already in key geometry (e.g. a cleaned one)")
    ap.add_argument("--feather", type=int, default=14)
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    key = rgb(a.key)
    h, w = key.shape[:2]
    regions = {k: v for k, v in json.loads(Path(a.regions).read_text()).items() if not k.startswith("_")}
    use = [u for u in a.use.split(",") if u]
    for u in use:
        if u not in regions:
            sys.exit(f"no region '{u}' in {a.regions} (have: {', '.join(regions)})")
    drw = rgb(a.drawing)
    if a.no_align:
        if drw.shape[:2] != (h, w):
            sys.exit("--no-align needs a drawing of the keyframe's size")
        note = "align: skipped (--no-align)"
    else:
        drw, note = align(key, drw)
    base = rgb(a.onto) if a.onto else key
    def is_person(r):        # a region marked "person": true is a deliberate change to a protected face/body
        return any(s.get("person") for s in ([r] if isinstance(r, dict) else r))
    m = np.zeros((h, w), np.float32)
    for u in use:
        if not is_person(regions[u]):
            m = np.maximum(m, shape_mask((w, h), regions[u], a.feather))
    if regions.get("protect") and "protect" not in use:
        m *= 1 - shape_mask((w, h), regions["protect"], a.feather)
    for u in use:            # person regions go on top of the protection
        if is_person(regions[u]):
            m = np.maximum(m, shape_mask((w, h), regions[u], a.feather))
    res = base.astype(np.float32) * (1 - m[..., None]) + drw.astype(np.float32) * m[..., None]
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(res.round().clip(0, 255).astype(np.uint8)).save(out)

    gk = cv2.cvtColor(key, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gd = cv2.cvtColor(drw, cv2.COLOR_RGB2GRAY).astype(np.float32)
    drift = []
    for name, shp in regions.items():
        rm = shape_mask((w, h), shp, 0) > 0.5
        if rm.any():
            drift.append(f"{name} {np.abs(gk - gd)[rm].mean():.1f}")
    print(note)
    print("drift vs key (mean |grey diff|): " + ", ".join(drift))
    print(out)
    Path(str(out.with_suffix("")) + ".prompt.md").write_text(
        f"# {out.name}: cleaned drawing (no new prompt; nothing generated)\n\n"
        f"Made by `tools/seq_clean.py`: the Codex drawing `{a.drawing}` (its prompt is next to it as .prompt.md) was "
        f"aligned to the keyframe `{a.key}` and only the regions **{', '.join(use)}** were pasted (soft masks, "
        f"feather {a.feather}px; protected regions kept) onto `{a.onto or a.key}`. Everything else is pixel-identical "
        f"to that image.\n\nRegions file: `{a.regions}`\n\n{note}\n\nDrift of the raw drawing vs the keyframe "
        f"(mean |grey diff| per region): {', '.join(drift)}\n")


if __name__ == "__main__":
    main()
