#!/usr/bin/env python3
"""Finish the 1080p upscales of a film's cut takes (director 2026-11-20: "upscale the entire video to 1080p").

Reads films/<film>/dailies/up1080/inventory.json (per shot: the cut's take, its pre-look source, the post fix that was
applied AFTER the film look, the grade) and, for every shot whose Topaz 1080p upscale of the source exists (up_raw):
  1. the film look at 1080p: tools/post_look.py --twos --boil 1 --texture 0.22 --offset 1 --grade <grade>
     --tex-base 1280x720 (paper grain identical to the 720p film)               -> <stem>-up1080-topaz-post-v4.mp4
  2. the fix that came after the look in the 720p take:
       -coolskin : tools/indoor_dark.py (colour only, resolution independent) on the 1080p post
       -night    : the 720p night adjustment carried over as a low-frequency difference, per frame:
                   up + resize(blur(night720 - post720, 3 px))
       -dehalo   : tools/dehalo.py with the 720p parameters scaled x1.5
Writes films/<film>/dailies/up1080/take-map.json {shot: final 1080p take} for tools/assemble_cut.py --map.
Never overwrites: existing outputs are reused.
Usage: tools/up1080_post.py <film> [--jobs 3] [--only S05-010,...]
"""
import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from regrade_take import probe, frames, FF  # noqa: E402

DEHALO = {"S07-070": ["--center", "960,330", "--radius", "285,285", "--k", "0.75"]}   # 720p: 640,220 r190 k0.75 (x1.5)
LOOK = ["--twos", "--boil", "1", "--texture", "0.22", "--offset", "1", "--tex-base", "1280x720"]


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}")


def night_transfer(up: Path, night720: Path, post720: Path, out: Path) -> None:
    w, h = probe(up)
    w7, h7 = probe(night720)
    enc = subprocess.Popen([FF, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", "24", "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for f, n, p in zip(frames(up, w, h), frames(night720, w7, h7), frames(post720, w7, h7)):
        d = n - p
        d = np.stack([np.asarray(Image.fromarray(np.clip(d[..., c] + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
                                 .resize((w, h), Image.BICUBIC), np.float32) - 128 for c in range(3)], -1)
        enc.stdin.write(np.clip(f + d, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()


def finish(film: Path, sid: str, e: dict) -> tuple[str, str]:
    up_raw, up_post = film / e["up_raw"], film / e["up_post"]
    if up_post.exists():
        return sid, "exists"
    base = film / e["up_raw"].replace("-up1080-topaz-raw.mp4", "-up1080-topaz-post-v4.mp4")
    if not base.exists():
        run(["python3", ROOT / "tools/post_look.py", up_raw, base, *LOOK, "--grade", e["grade"]])
    fix = e["post_fix"]
    if not fix:
        return sid, "look"
    if fix == "-coolskin":
        run(["python3", ROOT / "tools/indoor_dark.py", base, up_post])
    elif fix == "-night":
        night_transfer(base, film / e["cut_take"], film / e["base_post"], up_post)
    elif fix == "-dehalo":
        run(["python3", ROOT / "tools/dehalo.py", base, up_post, *DEHALO[sid]])
    else:
        raise RuntimeError(f"{sid}: unknown post fix {fix}")
    return sid, f"look + {fix[1:]}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--only", default="")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    d = film / "dailies/up1080"
    inv = json.loads((d / "inventory.json").read_text())
    only = set(filter(None, a.only.split(",")))
    todo = {k: v for k, v in inv.items() if (film / v["up_raw"]).exists() and (not only or k in only)}
    with ThreadPoolExecutor(a.jobs) as ex:
        for fut in [ex.submit(finish, film, k, v) for k, v in todo.items()]:
            try:
                sid, how = fut.result(); print(f"{sid}: {how}", flush=True)
            except Exception as err:   # report and carry on with the other shots
                print(f"FAILED {err}", flush=True)
    m = {k: v["up_post"] for k, v in inv.items() if (film / v["up_post"]).exists()}
    (d / "take-map.json").write_text(json.dumps(m, indent=1))
    print(f"take-map: {len(m)} of {len(inv)} shots ready")


if __name__ == "__main__":
    main()
