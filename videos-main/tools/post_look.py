#!/usr/bin/env python3
"""Apply the film's stylised animation look to a generated clip.

Steps (each optional):
  --twos            hold every frame twice: 12 drawings/s inside a 24 fps file ("on twos")
  --texture S       overlay a painted paper/brush texture (strength 0-1) that changes only every
                    2 frames, so any texture movement reads as deliberate hand-painted "boil"
  --grade NAME      colour grade preset: none | storm (cool) | presence (warm gold) | darshan (radiant)
  --offset PX       print-misregistration: shift red and blue channels by PX pixels (use sparingly)
  --boil PX         hand-drawn line boil: a smooth, low-frequency wobble of up to PX pixels that changes
                    every 2 frames (like redrawn animation drawings)
  --texture-still   hold one paper texture for the whole shot instead of changing it every 2 frames

Usage:
  tools/post_look.py in.mp4 out.mp4 --twos --texture 0.25 --grade presence --offset 0
Requires ffmpeg/ffprobe and numpy + Pillow (texture frames are generated once and cached).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "style" / "post" / "texture"
GRADES = {
    "none": "",
    "storm": "eq=contrast=1.06:saturation=0.95,colorbalance=bs=0.06:bm=0.04:rh=-0.03",
    # director 2026-11-17: dark scenes "in colour, not black and white": keep the indigo night, bring back cloth/skin colour
    "storm-colour": "vibrance=intensity=0.6,eq=saturation=1.3:contrast=1.05,colorbalance=rm=0.04:gm=0.01:bm=-0.03",
    "storm-colour-strong": "vibrance=intensity=0.9,eq=saturation=1.5:contrast=1.06:gamma=1.03,colorbalance=rm=0.05:gm=0.015:bm=-0.04:rh=0.02:bh=-0.02",
    "presence": "eq=contrast=1.05:saturation=1.12,colorbalance=rh=0.05:gh=0.02:bh=-0.05:rm=0.04:bm=-0.03",
    "darshan": "eq=contrast=1.04:saturation=1.18:brightness=0.02,colorbalance=rh=0.07:gh=0.04:bh=-0.07:rm=0.06:gm=0.03:bm=-0.05",
}


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         check=True, capture_output=True, text=True).stdout.strip()
    return float(out)


def make_boil(w: int, h: int, amp: int, n: int = 6) -> Path:
    """Displacement maps for ffmpeg displace: 128 = no shift; low-frequency noise of +-amp px."""
    d = CACHE.parent / "boil" / f"{w}x{h}_a{amp}"
    if (d / f"y_{n - 1:02d}.png").exists():
        return d
    d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(23)
    for i in range(n):
        for axis in "xy":
            noise = rng.normal(0, 1, (max(2, h // 60), max(2, w // 60))).astype(np.float32)
            noise /= (np.abs(noise).max() + 1e-6)
            img = Image.fromarray(((noise * amp) + 128).round().clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
            img.save(d / f"{axis}_{i:02d}.png")
    return d


def probe(path: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "json", str(path)], check=True, capture_output=True, text=True).stdout
    s = json.loads(out)["streams"][0]
    return int(s["width"]), int(s["height"])


def make_textures(w: int, h: int, n: int = 8, base: tuple[int, int] | None = None) -> Path:
    """Neutral-grey paper grain + soft brush streaks; mid-grey (128) = no change under soft-light.
    base=(bw, bh): build the texture at that size and scale it to (w, h), so a 1080p render keeps the exact grain
    size of the 720p film (upscale test 2026-11-20)."""
    if base and tuple(base) != (w, h):
        d = CACHE / f"{w}x{h}_from{base[0]}x{base[1]}"
        if (d / f"tex_{n - 1:02d}.png").exists():
            return d
        src = make_textures(base[0], base[1], n)
        d.mkdir(parents=True, exist_ok=True)
        for i in range(n):
            Image.open(src / f"tex_{i:02d}.png").resize((w, h), Image.BICUBIC).save(d / f"tex_{i:02d}.png")
        return d
    d = CACHE / f"{w}x{h}"
    if (d / f"tex_{n - 1:02d}.png").exists():
        return d
    d.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(11)
    for i in range(n):
        grain = rng.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
        g = Image.fromarray(((grain * 18) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
        streak = rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32)
        s = Image.fromarray(((streak * 30) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        s = s.filter(ImageFilter.GaussianBlur(3)).rotate(rng.uniform(-8, 8), resample=Image.BICUBIC, fillcolor=128)
        mix = (np.asarray(g, np.float32) * 0.6 + np.asarray(s, np.float32) * 0.4)
        Image.fromarray(mix.clip(0, 255).astype(np.uint8)).convert("RGB").save(d / f"tex_{i:02d}.png")
    return d


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--twos", action="store_true")
    ap.add_argument("--texture", type=float, default=0.0)
    ap.add_argument("--grade", default="none", choices=GRADES)
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--boil", type=int, default=0)
    ap.add_argument("--texture-still", action="store_true", help="hold one paper texture for the whole shot (no grain shimmer)")
    ap.add_argument("--tex-base", default=None, help="WxH: build the paper texture at this size and scale it up (1080p "
                    "renders use 1280x720 so the grain matches the 720p film)")
    a = ap.parse_args()
    src, dst = Path(a.src), Path(a.dst)
    if dst.exists():
        sys.exit(f"refusing to overwrite {dst}")
    w, h = probe(src)
    w2, h2 = w - w % 2, h - h % 2
    dur = f"{duration(src):.3f}"
    inputs = ["-i", str(src)]
    parts = [f"[0:v]scale={w2}:{h2},fps=24" + (",fps=12,fps=24" if a.twos else "") + "[v0]"]
    cur = "v0"; k = 1
    if a.boil > 0:
        bd = make_boil(w2, h2, a.boil)
        inputs += ["-stream_loop", "-1", "-framerate", "12", "-t", dur, "-i", str(bd / "x_%02d.png"),
                   "-stream_loop", "-1", "-framerate", "12", "-t", dur, "-i", str(bd / "y_%02d.png")]
        # displace needs one pixel format on all three inputs: with gray maps it silently turned the picture GRAYSCALE
        # (bug found 2026-11-17 after the director saw the wave-1 reel in black and white). gbrp keeps the colour.
        parts.append(f"[{k}:v]fps=24,format=gbrp[bx];[{k + 1}:v]fps=24,format=gbrp[by];[{cur}]format=gbrp[vm];[vm][bx][by]displace=edge=smear[vb]")
        cur = "vb"; k += 2
    post = [g for g in [GRADES[a.grade], f"rgbashift=rh={a.offset}:bh={-a.offset}" if a.offset else ""] if g]
    if post:
        parts.append(f"[{cur}]" + ",".join(post) + "[vg]"); cur = "vg"
    if a.texture > 0:
        tex = make_textures(w2, h2, base=tuple(int(v) for v in a.tex_base.split("x")) if a.tex_base else None)
        if a.texture_still:   # one paper texture for the whole shot: grain without shimmer (2026-11-18 "less wavy" variant)
            inputs += ["-loop", "1", "-framerate", "24", "-t", dur, "-i", str(tex / "tex_00.png")]
        else:
            inputs += ["-stream_loop", "-1", "-framerate", "12", "-t", dur, "-i", str(tex / "tex_%02d.png")]
        parts.append(f"[{k}:v]fps=24,format=rgb24[t];[{cur}]format=rgb24[b];[b][t]blend=all_mode=softlight:all_opacity={a.texture}:shortest=1[vt]")
        cur = "vt"; k += 1
    parts.append(f"[{cur}]format=yuv420p[v]")
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(parts), "-map", "[v]", "-map", "0:a?",
           "-t", dur, "-c:v", "libx264", "-crf", "16", "-preset", "medium", str(dst)]
    subprocess.run(cmd, check=True)
    print(dst)


if __name__ == "__main__":
    main()
