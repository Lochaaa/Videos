#!/usr/bin/env python3
"""Lay score cues (music) under an already-built section cut, as a NEW cut version.

Usage:
  python3 tools/music_layer.py <film> <cut-version> [--plan FILE] [--dry-run]
  e.g. python3 tools/music_layer.py thirumangai-alvar S05-v004

The source is a cut in films/<film>/cut/ (a plain tools/section_cut.py cut or a tools/sfx_layer.py SFX version):
<cut>.mp4, <cut>-review.mp4, <cut>-edl.json. The output is the next free version of the same section, with:
  * picture: both video streams COPIED untouched;
  * the source audio (narration + SFX) summed at unity gain, never altered;
  * every music cue of the plan whose anchor shot is in this cut, placed at anchor shot start + offset (so the cue
    stays locked to its picture when the section is re-cut and shot times move), at gain_db, ducked under the
    narration by a sidechain compressor keyed from the narration-only cut (the SFX version's `sfx.source_cut`, else
    the cut's own audio), then a -1 dBFS safety limiter;
  * <new>-edl.json = the source EDL plus a `music` block (cues, resolved start times, source cut).
Nothing is ever overwritten.

Plan (YAML, default films/<film>/audio/music/music-plan.yaml):
  cues:
    - name: garuda-vision
      file: audio/music/S05-garuda/S05-garuda-melody-v1.wav   # relative to the film, already edited/faded
      anchor_shot: S05-250        # the cue starts at this shot's first frame + offset (s)
      offset: -27.54
      gain_db: 0
      duck: {threshold: 0.02, ratio: 6, attack: 30, release: 500}
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def next_version(cut_dir: Path, prefix: str) -> str:
    pat = re.compile(rf"^{re.escape(prefix)}-v(\d{{3}})(?:-edl\.json|-review\.mp4|\.mp4)$")
    nums = [int(m.group(1)) for p in cut_dir.iterdir() if (m := pat.match(p.name))]
    return f"{prefix}-v{max(nums, default=0) + 1:03d}"


def mix(src: Path, key: Path, cues: list, out: Path, abitrate: str):
    args = ["ffmpeg", "-v", "error", "-n", "-i", str(src), "-i", str(key)]
    fc, labels = [], []
    for k, c in enumerate(cues):
        args += ["-i", str(c["path"])]
        d = c["duck"]
        ms = int(round(c["start"] * 1000))
        fc.append(f"[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={c['gain_db']}dB,"
                  f"adelay={ms}|{ms},apad[m{k}]")
        fc.append(f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo[k{k}]")
        fc.append(f"[m{k}][k{k}]sidechaincompress=threshold={d['threshold']}:ratio={d['ratio']}:"
                  f"attack={d['attack']}:release={d['release']}[d{k}]")
        labels.append(f"[d{k}]")
    fc.append(f"[0:a]{''.join(labels)}amix=inputs={len(cues) + 1}:normalize=0:duration=first,alimiter=limit=0.89[a]")
    args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
             "-b:a", abitrate, "-movflags", "+faststart", str(out)]
    subprocess.run(args, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("cut", help="source cut version, e.g. S05-v004")
    ap.add_argument("--plan")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    cdir = film / "cut"
    plan = yaml.safe_load(open(a.plan or film / "audio/music/music-plan.yaml"))
    edl = json.load(open(cdir / f"{a.cut}-edl.json"))
    starts = {s["id"]: s["start"] for s in edl["shots"]}
    cues = []
    for c in plan.get("cues", []):
        if c["anchor_shot"] not in starts:
            continue
        cues.append({**c, "path": film / c["file"], "start": round(starts[c["anchor_shot"]] + c.get("offset", 0.0), 3),
                     "gain_db": c.get("gain_db", 0.0),
                     "duck": {"threshold": 0.02, "ratio": 6, "attack": 30, "release": 500, **(c.get("duck") or {})}})
    if not cues:
        sys.exit(f"no music cue of the plan is anchored in {a.cut}")
    key_cut = (edl.get("sfx") or {}).get("source_cut") or a.cut
    prefix = a.cut.rsplit("-v", 1)[0]
    new = next_version(cdir, prefix)
    for c in cues:
        print(f"{c['name']}: {c['file']} at {c['start']:.2f}s (anchor {c['anchor_shot']} {starts[c['anchor_shot']]:.2f} "
              f"+ {c.get('offset', 0.0)}), {c['gain_db']} dB, ducked under {key_cut}")
    print(f"-> {new}")
    if a.dry_run:
        return
    out, out_rev, out_edl = cdir / f"{new}.mp4", cdir / f"{new}-review.mp4", cdir / f"{new}-edl.json"
    for p in (out, out_rev, out_edl):
        if p.exists():
            sys.exit(f"refusing to overwrite {p}")
    mix(cdir / f"{a.cut}.mp4", cdir / f"{key_cut}.mp4", cues, out, "256k")
    mix(cdir / f"{a.cut}-review.mp4", cdir / f"{key_cut}.mp4", cues, out_rev, "160k")
    edl["music"] = {"source_cut": a.cut, "key_cut": key_cut,
                    "cues": [{k: (str(v) if k == "path" else v) for k, v in c.items()} for c in cues]}
    json.dump(edl, open(out_edl, "w"), indent=1, ensure_ascii=False)
    print(out)


if __name__ == "__main__":
    main()
