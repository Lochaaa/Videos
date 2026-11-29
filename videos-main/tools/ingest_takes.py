#!/usr/bin/env python3
"""File video takes the director rendered elsewhere (e.g. the Higgsfield web app) into the film.

Each .mp4 in <folder> is matched to a shot by comparing its FIRST frame with the approved keyframes of the candidate
shots (small grayscale + colour thumbnails, mean absolute difference). The best match must be clearly better than the
runner-up, otherwise the file is reported and left alone.

For every matched take:
  renders/<shot>/<shot>-take-NN.mp4            (next free NN; never overwrites)
  renders/<shot>/<shot>-take-NN.prompt.md       (the motion prompt it was made with + source note)
  renders/<shot>/<shot>-take-NN-post.mp4        (tools/post_look.py with the film's recipe)
  shots.yaml: motion.takes += post file, motion.select = post file (status untouched)
The source file is moved into <folder>/_filed/ so a second run does not file it twice.

Usage: tools/ingest_takes.py <film> <folder> --shots S01-020,S01-040,... --prompt-tag v2 --model wan3_0 [--dry-run]
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
POST = ["--twos", "--boil", "1", "--texture", "0.22", "--offset", "1"]   # Style C recipe (CLAUDE.md)


def thumb(img: Image.Image) -> np.ndarray:
    return np.asarray(img.convert("RGB").resize((64, 36), Image.BILINEAR)).astype(np.float32)


def first_frame(mp4: Path) -> Image.Image:
    tmp = mp4.with_suffix(".first.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp).copy()
    tmp.unlink()
    return im


def add_take(shots_file: Path, sid: str, rel: str, model: str):
    L = shots_file.read_text().split("\n")
    s = L.index(f"- id: {sid}")
    e = next((i for i in range(s + 1, len(L)) if L[i].startswith("- id:")), len(L))
    blk = L[s:e]
    mi = next((i for i, l in enumerate(blk) if l.startswith("  motion:")), None)
    if mi is None:
        ins = ["  motion:", f"    model: {model}", "    takes:", f"    - {rel}", f"    select: {rel}"]
        ni = next((i for i, l in enumerate(blk) if l.startswith("  notes:")), len(blk))
        L[s + ni:s + ni] = ins
    else:
        mend = next((i for i in range(mi + 1, len(blk)) if not blk[i].startswith("    ")), len(blk))
        sub = blk[mi:mend]
        ti = next(i for i, l in enumerate(sub) if l.startswith("    takes:"))
        tj = ti + 1
        while tj < len(sub) and sub[tj].startswith("    - "):
            tj += 1
        sub.insert(tj, f"    - {rel}")
        sub = [l for l in sub if not l.startswith("    select:")] + [f"    select: {rel}"]
        L[s + mi:s + mend] = sub
    text = "\n".join(L)
    d = yaml.safe_load(text)
    assert rel in next(x for x in d["shots"] if x["id"] == sid)["motion"]["takes"]
    shots_file.write_text(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("folder")
    ap.add_argument("--shots", required=True); ap.add_argument("--prompt-tag", default="v2")
    ap.add_argument("--model", default="wan3_0"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--map", default="", help="file1=SHOT,file2=SHOT: known shot per source file (e.g. matched by the job's "
                    "prompt text in the generation history); overrides the first-frame match, which is still reported")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    folder = Path(a.folder).resolve()
    shots = {s["id"]: s for s in yaml.safe_load((film / "shots.yaml").read_text())["shots"]}
    cands = {}
    for sid in a.shots.split(","):
        kf = (shots[sid].get("keyframe") or {}).get("approved")
        if kf:
            cands[sid] = thumb(Image.open(film / kf))
    files = sorted(p for p in folder.glob("*.mp4") if not p.name.startswith("."))
    if not files:
        sys.exit(f"no .mp4 files in {folder}")
    (folder / "_filed").mkdir(exist_ok=True)
    for mp4 in files:
        t = thumb(first_frame(mp4))
        scores = sorted((float(np.abs(t - k).mean()), sid) for sid, k in cands.items())
        (best, sid) = scores[0]
        second = scores[1][0] if len(scores) > 1 else 99.0
        known = dict(kv.split("=", 1) for kv in a.map.split(",") if "=" in kv).get(mp4.name)
        if known:
            if known != sid:
                print(f"NOTE {mp4.name}: mapped to {known} by prompt (image match said {sid} {best:.1f})")
            sid = known
            best = next(s for s, i in scores if i == known) if known in cands else best
        elif best > 22 or second - best < 4:
            print(f"UNSURE {mp4.name}: best {sid} {best:.1f}, next {second:.1f}; left in place")
            continue
        rd = film / "renders" / sid
        n = 1
        while (rd / f"{sid}-take-{n:02d}.mp4").exists():
            n += 1
        dst = rd / f"{sid}-take-{n:02d}.mp4"
        post = rd / f"{sid}-take-{n:02d}-post.mp4"
        print(f"{mp4.name} -> {sid} take-{n:02d} (diff {best:.1f}, next {second:.1f})")
        if a.dry_run:
            continue
        shutil.copy2(mp4, dst)
        pf = film / "prompts" / f"{sid}-motion-{a.prompt_tag}.md"
        note = (pf.read_text() if pf.exists() else "(prompt file missing)\n")
        dst.with_suffix(".prompt.md").write_text(
            note + f"\n---\nRendered by the director in the Higgsfield web app ({a.model}, 1080p, bonus seconds); "
                   f"source file {mp4.name}; start frame {shots[sid]['keyframe']['approved']}; prompt {pf.name}.\n")
        subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(dst), str(post)] + POST, check=True,
                       stdout=subprocess.DEVNULL)
        add_take(film / "shots.yaml", sid, str(post.relative_to(film)), a.model)
        shutil.move(str(mp4), folder / "_filed" / mp4.name)


if __name__ == "__main__":
    main()
