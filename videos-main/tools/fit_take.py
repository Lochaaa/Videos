#!/usr/bin/env python3
"""Fit a RAW take to an exact shot length ON TWOS, then apply the film look.

Speeding up (eye close-ups) or slowing (verse shots re-timed to a longer recording) used to happen in the assembler,
after the post look, which broke the 2-frame cadence (ones, 2-3 pulldowns, 3/5-frame holds: critic v008). Here the
timing is done on the raw take first, by choosing ONE raw frame per drawing (nearest frame, no blending, so no ghosting),
each held 2 frames, spread evenly over the source range; then tools/post_look.py --twos lays its boil/texture on the
same 2-frame grid. The result has exactly --frames frames and the assembler conforms it 1:1.

Usage: tools/fit_take.py raw.mp4 out-post.mp4 --frames N --grade G [--range A B]   (A..B = raw frame range, B exclusive)
Writes <out-post stem with -post-v3 -> -raw>.mp4 next to it as the timed raw.
"""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
ap = argparse.ArgumentParser()
ap.add_argument("raw"); ap.add_argument("out")
ap.add_argument("--frames", type=int, required=True); ap.add_argument("--grade", required=True)
ap.add_argument("--range", type=int, nargs=2)
a = ap.parse_args()
raw, out = Path(a.raw), Path(a.out)
assert out.name.endswith("-post-v3.mp4"), out
traw = out.with_name(out.name.replace("-post-v3.mp4", "-raw.mp4"))
for p in (out, traw):
    if p.exists(): sys.exit(f"refusing to overwrite {p}")
W, H = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                         "-of", "csv=p=0", str(raw)], capture_output=True, text=True, check=True).stdout.strip().split(",")]
buf = subprocess.run([FF, "-v", "error", "-i", str(raw), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(buf, np.uint8).reshape(-1, H, W, 3)
A, B = (a.range if a.range else (0, len(F))); B = min(B, len(F)); L = B - A; N = a.frames
idx = [min(B - 1, A + round((2 * (j // 2)) * (L - 1) / max(1, N - 1))) for j in range(N)]
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                        "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(traw)], stdin=subprocess.PIPE)
for i in idx: enc.stdin.write(F[i].tobytes())
enc.stdin.close(); enc.wait()
subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(traw), str(out), "--twos", "--boil", "2", "--texture", "0.22",
                "--grade", a.grade, "--offset", "1"], check=True, stdout=subprocess.DEVNULL)
n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames",
                        "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True).stdout.strip())
print(f"{out}: {n} frames (wanted {N}); raw {A}..{B - 1} ({L} frames) -> {len(set(idx))} drawings, x{N / L:.3f}")
