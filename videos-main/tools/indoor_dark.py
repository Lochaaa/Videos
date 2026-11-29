#!/usr/bin/env python3
"""Indoor darkness before the presence (director 2026-11-19, review app: "avoid the light on alvars since the perumal has
not manifested in light form yet"): inside the dark hut the saints may only catch the cold blue door light and the
lightning, never a warm light on their faces.

Per frame (applied to a finished post-look take):
  * warmth map = how much a pixel is lit by warm light (R above B), BLURRED so the white clay marks lying on warm-lit
    skin get the skin's warmth and darken with it (marks never glow in the dark)
  * warm-lit mid/high tones are pulled down (x(1 - strength) at full warmth, shadows untouched) and partly turned toward
    a cold, desaturated tone, as if lit only by the blue ambient
  * cold pixels (door light, blue rim on skin, lightning) and the painted paper edge are left as they are
Usage: tools/indoor_dark.py in.mp4 out.mp4 [--strength 0.55] [--cool 0.45] [--blur 6]
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regrade_take import paper_mask, probe, frames, FF  # noqa: E402


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def grade(f: np.ndarray, strength: float, cool: float, blur: float) -> np.ndarray:
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    w = np.clip((R - B) / 60.0, 0, 1)
    wb = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur)), np.float32) / 255
    w = np.maximum(w, wb)                                   # marks on warm skin inherit the warmth
    cold = np.clip((B - np.maximum(R, G) - 10) / 40.0, 0, 1)
    amt = w * (1 - cold) * smooth(Y, 18, 90)
    # bright neutral pixels sitting in warm-lit skin (the white clay marks) darken like the skin around them
    marks = wb * (1 - cold) * smooth(Y, 110, 210) * (1 - np.clip((R - B) / 60.0, 0, 1))
    g = 1 - strength * amt - 0.45 * marks
    out = f * g[..., None]
    gray = (out @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] * np.array([0.80, 0.90, 1.25], np.float32)
    k = (cool * amt)[..., None]
    out = out * (1 - k) + gray * k
    m = paper_mask(f, 48)
    return out * (1 - m) + f * m


def cool_colour(f: np.ndarray, strength: float = 0.6) -> np.ndarray:
    """--mode colour (director 2026-11-19, after rejecting the darkening for losing detail): NO change of brightness.
    Only the chroma of warm-lit skin moves toward a cool moonlit tint; luminance (all detail and shading) is kept
    exactly; strongly saturated cloth (saffron, pink, crimson) is protected; paper edge untouched."""
    Y = f @ np.array([0.299, 0.587, 0.114], np.float32)
    mx, mn = f.max(-1), f.min(-1)
    sat = (mx - mn) / (mx + 1)
    w = np.clip((f[..., 0] - f[..., 2]) / 60.0, 0, 1) * np.clip((Y - 15) / 40, 0, 1) * np.clip((0.75 - sat) / 0.25, 0, 1)
    tint = np.array([0.80, 0.95, 1.30], np.float32)
    tint /= tint @ np.array([0.299, 0.587, 0.114], np.float32)
    k = (strength * w)[..., None]
    out = Y[..., None] + (f - Y[..., None]) * (1 - k) + (Y[..., None] * tint - Y[..., None]) * k
    m = paper_mask(f, 48)
    return out * (1 - m) + f * m


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--strength", type=float, default=0.6); ap.add_argument("--cool", type=float, default=0.28)
    ap.add_argument("--blur", type=float, default=6.0)
    ap.add_argument("--mode", choices=["dark", "colour"], default="colour",
                    help="colour (default since 2026-11-19): cool the warm cast only, brightness kept; dark: the rejected darkening")
    a = ap.parse_args()
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    w, h = probe(inp)
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f in frames(inp, w, h):
        o = cool_colour(f) if a.mode == "colour" else grade(f, a.strength, a.cool, a.blur)
        enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
