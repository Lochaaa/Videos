#!/usr/bin/env python3
"""Assemble a limited-animation take from a few still drawings (no generation, costs nothing).

For shots the video service refuses: Codex paints 4-6 "moments later" drawings of the approved keyframe
(see tools/seq_clean.py to lock everything that should not move); this script holds each drawing for a few frames
(on fours / sixes, like hand-drawn limited animation), optionally with a short soft dissolve where a change would pop,
repeats a loop of drawings to fill the slot, and writes a 24 fps 1920x1080 H.264 mp4.

Usage:
  tools/seq_take.py <img1 img2 ... | folder> --dur 5.4 --out renders/S03-130/S03-130-seq-v1.mp4
                    [--hold 4] [--order 1,2,3@6,4] [--loop 5,6,5,4] [--dissolve 2 [--dissolve-into 4,5]] [--post]

  Drawings are numbered 1..N in the order given (a folder: its *.png files sorted by name).
  --hold H        frames each drawing is held (default 4 = six drawings a second).
  --order         drawings to play first, once (default: all, in order). A token N@H holds drawing N for H frames.
  --loop          drawings repeated after --order until the duration is filled (default: ping-pong over all,
                  e.g. 1..5 -> 4,3,2,1,2,3,4,5,4,...). Loop only parts that may cycle (flames, sway, a talking
                  mouth); never loop a person's one-way action back and forth.
  --dissolve D    the last D frames of a hold become a soft cross-fade into the next drawing (default 0 = cut).
  --dissolve-into only cross-fade into these drawing numbers (default: every change of drawing).
  --dur / --frames  take length (seconds at 24 fps, or frames).
  --post          also run tools/post_look.py with the Style C look (--twos --boil 1 --texture 0.22 --offset 1)
                  into <out>-post.mp4.
  Use even holds and dissolves (2, 4, 6): the look runs on twos (post_look keeps every second frame).

Also writes <out>.timing.txt: which drawing is on screen at every frame. Never overwrites an existing file.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1920, 1080, 24
LOOK = ["--twos", "--boil", "1", "--texture", "0.22", "--offset", "1"]


def load(path: Path) -> np.ndarray:
    """Cover-fit a drawing to 1920x1080 (scale, centre-crop the tiny aspect difference)."""
    im = Image.open(path).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return np.asarray(im.crop((x, y, x + W, y + H)), dtype=np.float32)


def parse(spec: str | None, n: int, hold: int) -> list[tuple[int, int]]:
    out = []
    for tok in (spec or "").replace(" ", ",").split(","):
        if not tok:
            continue
        idx, _, h = tok.partition("@")
        i = int(idx)
        if not 1 <= i <= n:
            sys.exit(f"drawing {i} out of range 1..{n}")
        out.append((i, int(h) if h else hold))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dur", type=float)
    ap.add_argument("--frames", type=int)
    ap.add_argument("--hold", type=int, default=4)
    ap.add_argument("--order")
    ap.add_argument("--loop")
    ap.add_argument("--dissolve", type=int, default=0)
    ap.add_argument("--dissolve-into", default="")
    ap.add_argument("--post", action="store_true")
    a = ap.parse_args()

    paths = []
    for p in map(Path, a.images):
        paths += sorted(p.glob("*.png")) if p.is_dir() else [p]
    if not paths:
        sys.exit("no drawings")
    n = len(paths)
    total = a.frames or round((a.dur or 0) * FPS)
    if total <= 0:
        sys.exit("give --dur or --frames")
    out = Path(a.out)
    timing = out.with_suffix(".timing.txt")
    post = out.with_name(out.stem + "-post.mp4")
    for f in [out, timing] + ([post] if a.post else []):
        if f.exists():
            sys.exit(f"refusing to overwrite {f}")

    first = parse(a.order, n, a.hold) or [(i, a.hold) for i in range(1, n + 1)]
    loop = parse(a.loop, n, a.hold)
    if not loop:
        pp = list(range(n - 1, 0, -1)) + list(range(2, n + 1)) if n > 1 else [1]
        loop = [(i, a.hold) for i in pp]
    slots = list(first)
    while sum(h for _, h in slots) < total:
        slots += loop
    into = {int(x) for x in a.dissolve_into.split(",") if x}

    # frame list: (drawing, next drawing, blend weight of the next)
    frames = []
    for k, (i, h) in enumerate(slots):
        nxt = slots[k + 1][0] if k + 1 < len(slots) else i
        d = min(a.dissolve, h - 1) if (a.dissolve and nxt != i and (not into or nxt in into)) else 0
        for j in range(h):
            w = (j - (h - d) + 1) / (d + 1) if j >= h - d else 0.0
            frames.append((i, nxt, w))
    frames = frames[:total]

    imgs = {i: load(paths[i - 1]) for i in sorted({f[0] for f in frames} | {f[1] for f in frames if f[2] > 0})}
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, nxt, w in frames:
        fr = imgs[i] if w == 0 else imgs[i] * (1 - w) + imgs[nxt] * w
        proc.stdin.write(fr.round().clip(0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    if proc.wait():
        sys.exit("ffmpeg failed")

    lines = [f"# {out.name}: {len(frames)} frames at {FPS} fps = {len(frames) / FPS:.3f} s, hold {a.hold}, "
             f"dissolve {a.dissolve}{' into ' + a.dissolve_into if into else ''}",
             *(f"# {k}: {p}" for k, p in enumerate(paths, 1)),
             "# frame  drawing  (-> next drawing, blend)"]
    for f, (i, nxt, w) in enumerate(frames):
        lines.append(f"{f:4d}  {i}" + (f"  -> {nxt} {w:.2f}" if w else ""))
    timing.write_text("\n".join(lines) + "\n")
    print(out, flush=True)
    if a.post:
        subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(out), str(post)] + LOOK, check=True)


if __name__ == "__main__":
    main()
