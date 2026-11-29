#!/usr/bin/env python3
"""Re-apply the film look (tools/post_look.py) to every selected take of a film with new post-look settings.

Why: the look is baked into each take's post file (e.g. *-post-v3.mp4). To change it film-wide (director 2026-11-18:
"less wavy" -> line boil 2 px -> 1 px) every shot is re-posted from its pre-look source:
  * source  = the selected file's stem without "-post-vN": <stem>-raw.mp4 | <stem>-seedance-raw.mp4 | <stem>-seedance25-raw.mp4
  * grade   = measured, not guessed: each post_look grade is applied to one raw frame and the one whose colour means
              best match the current post frame wins (logged)
  * fixes applied AFTER the old look are carried over:
      "-night"  : per-frame difference transfer, new + (blur(old-night) - blur(old-post)), sigma 3 px
      "-dehalo" : tools/dehalo.py re-run with the parameters given in DEHALO below
Outputs sit next to the old files with the new suffix (default -post-v4[-night|-dehalo].mp4); nothing is overwritten.
Prints a JSON map {shot: {old, new, source, grade}} for updating shots.yaml.

Usage: tools/repost_film.py <film> --suffix post-v4 [--jobs 6] -- <post_look args without the grade, e.g. --twos --boil 1 ...>
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import yaml
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FF = FF if Path(FF).exists() else "ffmpeg"
GRADES = ["storm-colour", "presence", "darshan", "storm", "none"]
DEHALO = {"S07-070": ["--center", "640,220", "--radius", "190,190", "--k", "0.75"]}   # director note 2026-11-18 (3:01 halo)


def grade_filter(name: str) -> str:
    sys.path.insert(0, str(ROOT / "tools"))
    import post_look   # noqa: E402
    return post_look.GRADES[name]


def nframes(p: Path) -> int:
    return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries",
                               "stream=nb_read_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def frame(p: Path, n: int, vf: str = "") -> np.ndarray:
    chain = f"select=eq(n\\,{n})" + (f",{vf}" if vf else "")
    r = subprocess.run([FF, "-v", "error", "-i", str(p), "-vf", chain, "-fps_mode", "passthrough", "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-s", "1280x720", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(720, 1280, 3).astype(np.float32)


def detect_grade(src: Path, post: Path) -> str:
    n = max(0, min(nframes(src), nframes(post)) // 2 - 1)
    target = frame(post, n)
    best = None
    for g in GRADES:
        f = frame(src, n, grade_filter(g) or "null")
        d = float(np.abs(f.reshape(-1, 3).mean(0) - target.reshape(-1, 3).mean(0)).sum()
                  + np.abs(f.reshape(-1, 3).std(0) - target.reshape(-1, 3).std(0)).sum())
        if best is None or d < best[0]:
            best = (d, g)
    return best[1]


def frames_iter(p: Path):
    pr = subprocess.Popen([FF, "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    sz = 1280 * 720 * 3
    while True:
        b = pr.stdout.read(sz)
        if len(b) < sz:
            break
        yield np.frombuffer(b, np.uint8).reshape(720, 1280, 3).astype(np.float32)
    pr.wait()


def blur(a: np.ndarray, s: float) -> np.ndarray:
    return np.stack([np.asarray(Image.fromarray(np.clip(a[..., c], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)),
                                np.float32) for c in range(3)], -1)


def transfer_night(old_post: Path, old_night: Path, new_post: Path, out: Path) -> None:
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for a, b, c in zip(frames_iter(old_post), frames_iter(old_night), frames_iter(new_post)):
        # additive, smoothed: the night fix both darkens warm areas and ADDS cool blue where the old frame had ~0,
        # which no multiplier can carry (a gain map ran to 15x and still came out 6 units short in blue)
        delta = blur(b, 3) - blur(a, 3)
        enc.stdin.write(np.clip(c + delta, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()


def main() -> None:
    argv = sys.argv[1:]
    look = argv[argv.index("--") + 1:] if "--" in argv else []
    argv = argv[:argv.index("--")] if "--" in argv else argv
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("--suffix", default="post-v4"); ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--only", default="", help="comma-separated shot ids (default: all non-omitted)")
    a = ap.parse_args(argv)
    F = ROOT / "films" / a.film
    shots = [s for s in yaml.safe_load((F / "shots.yaml").read_text())["shots"] if s.get("status") != "omitted"]
    if a.only:
        keep = set(a.only.split(",")); shots = [s for s in shots if s["id"] in keep]

    def one(s):
        sid = s["id"]; m = s.get("motion") or {}
        sel = m.get("select") or m.get("approved")
        old = F / sel
        mm = re.match(r"(.*?)-post-v\d+(-night|-dehalo)?\.mp4$", old.name)
        if not mm:
            return sid, {"error": f"unrecognised select {old.name}"}
        stem, extra = mm.group(1), mm.group(2) or ""
        src = next((old.parent / c for c in (f"{stem}-raw.mp4", f"{stem}-seedance-raw.mp4", f"{stem}-seedance25-raw.mp4")
                    if (old.parent / c).exists()), None)
        if src is None:
            return sid, {"error": f"no pre-look source for {old.name}"}
        old_post = old.parent / f"{stem}-{old.name[len(stem) + 1:].split('-night')[0].split('-dehalo')[0]}"
        if not old_post.name.endswith(".mp4"):
            old_post = old_post.with_name(old_post.name + ".mp4")
        grade = detect_grade(src, old_post if old_post.exists() else old)
        new_post = old.parent / f"{stem}-{a.suffix}.mp4"
        if not new_post.exists():
            subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(src), str(new_post), *look, "--grade", grade],
                           check=True, stdout=subprocess.DEVNULL)
        final = new_post
        if extra == "-night":
            final = old.parent / f"{stem}-{a.suffix}-night.mp4"
            if not final.exists():
                transfer_night(old_post, old, new_post, final)
        elif extra == "-dehalo":
            final = old.parent / f"{stem}-{a.suffix}-dehalo.mp4"
            if not final.exists():
                subprocess.run([sys.executable, str(ROOT / "tools/dehalo.py"), str(new_post), str(final), *DEHALO[sid]],
                               check=True, stdout=subprocess.DEVNULL)
        n_old, n_new = nframes(old), nframes(final)
        return sid, {"old": str(old.relative_to(F)), "new": str(final.relative_to(F)), "source": src.name, "grade": grade,
                     "frames_old": n_old, "frames_new": n_new}

    with ThreadPoolExecutor(a.jobs) as ex:
        res = dict(ex.map(one, shots))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
