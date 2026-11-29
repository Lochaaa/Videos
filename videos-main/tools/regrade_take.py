#!/usr/bin/env python3
"""Re-grade a video take so every frame matches the colour of a reference stretch of the SAME take (free picture fix).

Why: a take whose start keyframe was lit warmer/brighter than the scene allows fades to the right look only at its end
(director 2026-11-18, cut v012 1:03-1:05, S03-050: "too bright, there is no light yet"). Each frame gets a per-channel
mean/std transfer to the reference frames' statistics:
    out = (x - mean_f) * (std_ref / std_f) + mean_ref
The per-frame mean/std are smoothed over time (Gaussian, --sigma frames) so the grade never flickers. Statistics are
taken from the picture only: the painted paper edge (bright, low-saturation pixels near the frame edge) is masked out
of the measurement and left untouched in the output. Run it on the pre-look raw take, then tools/post_look.py.

Usage: tools/regrade_take.py <in.mp4> <out.mp4> --ref 88:97 [--sigma 6] [--strength 1.0] [--edge 48]

Second mode, a CONSTANT per-channel gain for the whole take (keeps lightning and door-light changes inside the shot;
director 2026-11-18 "darken it" for S04-050/S04-060/S05-010, lifted above the hut's dark-storm level):
  --gain R,G,B                     apply these gains
  --match-post LUMA,RB --grade G   solve the gains so that, after post_look grade G, the picture's median frame has
                                   mean luma LUMA and mean R-B = RB (grid search through a Hald CLUT of the grade)
Refuses to overwrite <out.mp4>.
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FF = FF if Path(FF).exists() else "ffmpeg"


def probe(p: Path) -> tuple[int, int]:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def frames(p: Path, w: int, h: int):
    pr = subprocess.Popen([FF, "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    sz = w * h * 3
    while True:
        b = pr.stdout.read(sz)
        if len(b) < sz:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32)
    pr.wait()


def paper_mask(f: np.ndarray, edge: int) -> np.ndarray:
    """1.0 on the painted paper edge (bright, low-saturation, within `edge` px of the frame edge), feathered."""
    h, w, _ = f.shape
    near = np.zeros((h, w), bool)
    near[:edge] = near[-edge:] = True
    near[:, :edge] = near[:, -edge:] = True
    mx, mn = f.max(-1), f.min(-1)
    paper = near & (mx > 120) & ((mx - mn) < 0.35 * mx + 1)
    m = Image.fromarray((paper * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    return np.asarray(m, np.float32)[..., None] / 255.0


def gauss_smooth(a: np.ndarray, sigma: float) -> np.ndarray:
    if sigma <= 0:
        return a
    r = int(3 * sigma)
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    pad = np.concatenate([np.repeat(a[:1], r, 0), a, np.repeat(a[-1:], r, 0)])
    return np.stack([np.convolve(pad[:, c], k, mode="valid") for c in range(a.shape[1])], 1)


def grade_lut(grade: str) -> np.ndarray:
    """64^3 RGB lookup of a post_look grade (identity Hald CLUT level 8 pushed through the grade's ffmpeg filter)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import post_look   # noqa: E402
    vf = post_look.GRADES[grade] or "null"
    r = subprocess.run([FF, "-v", "error", "-f", "lavfi", "-i", "haldclutsrc=8", "-frames:v", "1", "-vf", f"{vf},format=rgb24",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(64, 64, 64, 3).astype(np.float32)   # [b][g][r]


def solve_gain(inp: Path, w: int, h: int, edge: int, luma_t: float, rb_t: float, grade: str) -> np.ndarray:
    lut = grade_lut(grade)
    samples = []
    for i, f in enumerate(frames(inp, w, h)):
        if i % 4:
            continue
        keep = paper_mask(f, edge)[..., 0] < 0.5
        samples.append(f[::4, ::4][keep[::4, ::4]])
    best = None
    for k in np.arange(0.30, 1.0001, 0.02):
        for c in np.arange(-0.10, 0.4001, 0.02):
            g = np.array([k * (1 - c), k, k * (1 + c)], np.float32)
            lum, rb = [], []
            for px in samples:
                q = np.clip(np.rint(np.clip(px * g, 0, 255) * 63 / 255), 0, 63).astype(int)
                o = lut[q[:, 2], q[:, 1], q[:, 0]]
                lum.append(float((o @ np.array([0.299, 0.587, 0.114], np.float32)).mean())); rb.append(float((o[:, 0] - o[:, 2]).mean()))
            j = int(np.argsort(lum)[len(lum) // 2])   # the median-bright frame: flashes don't steer the grade
            cost = (lum[j] - luma_t) ** 2 + 0.5 * (rb[j] - rb_t) ** 2
            if best is None or cost < best[0]:
                best = (cost, g, lum[j], rb[j])
    print(f"gain {best[1].round(3)} -> predicted median frame luma {best[2]:.1f}, R-B {best[3]:+.1f} (after grade {grade})")
    return best[1]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--ref", help="reference frame range a:b (python slice, end exclusive)")
    ap.add_argument("--gain", help="constant per-channel gain R,G,B")
    ap.add_argument("--match-post", help="LUMA,RB target after the post_look grade (solves --gain)")
    ap.add_argument("--grade", default="storm-colour")
    ap.add_argument("--sigma", type=float, default=6.0, help="temporal smoothing of the per-frame stats, frames")
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--edge", type=int, default=48, help="paper-edge search band, px")
    a = ap.parse_args()
    inp, out = Path(a.inp), Path(a.out)
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    w, h = probe(inp)

    if a.gain or a.match_post:
        if a.match_post:
            lt, rbt = (float(x) for x in a.match_post.split(","))
            gain = solve_gain(inp, w, h, a.edge, lt, rbt, a.grade)
        else:
            gain = np.array([float(x) for x in a.gain.split(",")], np.float32)
        enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                                "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
        for f in frames(inp, w, h):
            m = paper_mask(f, a.edge)
            o = (f * gain) * (1 - m) + f * m
            enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
        enc.stdin.close()
        enc.wait()
        print(f"gain {','.join(f'{x:.3f}' for x in gain)}; wrote {out}")
        return
    if not a.ref:
        sys.exit("give --ref, --gain or --match-post")

    means, stds = [], []
    for f in frames(inp, w, h):
        keep = paper_mask(f, a.edge)[..., 0] < 0.5
        px = f[keep]
        means.append(px.mean(0)); stds.append(px.std(0) + 1e-3)
    means, stds = np.array(means), np.array(stds)
    r0, r1 = (int(x) if x else None for x in a.ref.split(":"))
    mu_ref, sd_ref = means[r0:r1].mean(0), stds[r0:r1].mean(0)
    mu_s, sd_s = gauss_smooth(means, a.sigma), gauss_smooth(stds, a.sigma)
    print(f"{len(means)} frames; ref {a.ref}: mean {mu_ref.round(1)} std {sd_ref.round(1)}")
    print(f"frame 0 before: mean {means[0].round(1)} std {stds[0].round(1)}")

    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for i, f in enumerate(frames(inp, w, h)):
        g = (f - mu_s[i]) * (sd_ref / sd_s[i]) + mu_ref
        g = f + a.strength * (g - f)
        m = paper_mask(f, a.edge)
        o = g * (1 - m) + f * m
        enc.stdin.write(np.clip(o, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
