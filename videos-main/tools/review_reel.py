#!/usr/bin/env python3
"""Review reel: the newest take of every shot in a range, in shots.yaml (edit) order, cut to the shot's duration
and labelled with its id, so the director can watch the sequence flow. Silent (picture only).

Take choice per shot: highest take NN; then the highest post version (-post-vN, patched beats plain); else the raw take.
Timing: a take much longer than its shot (> 2x, e.g. the 1.3 s eye close-ups from a 4 s take) is sped up to
fit; otherwise it is trimmed from the start, or from the shot's `motion.trim: [in, out]` in shots.yaml.

Usage: tools/review_reel.py <film> <out.mp4> <first-shot> <last-shot>
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/System/Library/Fonts/Helvetica.ttc"


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())


def pick(rd: Path, sid: str) -> Path | None:
    best = None
    for f in rd.glob(f"{sid}-take-*.mp4"):
        m = re.search(r"-take-(\d+)-(patched-post|post|seedance-raw|kling-raw|raw)(?:-v(\d+))?\.mp4$", f.name)
        if not m:
            continue
        # newest take; then the newest post version; a patched post beats a plain one of the same version
        kind = {"patched-post": 2, "post": 1}.get(m.group(2), 0)
        rank = (int(m.group(1)), kind > 0, int(m.group(3) or 1) if kind else 0, kind)
        if best is None or rank > best[0]:
            best = (rank, f)
    return best[1] if best else None


def main() -> None:
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    film = ROOT / "films" / sys.argv[1]
    out, first, last = Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    shots = yaml.safe_load((film / "shots.yaml").read_text())["shots"]
    ids = [s["id"] for s in shots]
    shots = shots[ids.index(first): ids.index(last) + 1]
    with tempfile.TemporaryDirectory() as td:
        parts = []
        for k, s in enumerate(shots):
            sel = (s.get("motion") or {}).get("select")   # a take chosen in shots.yaml wins over the automatic pick
            take = film / sel if sel else pick(film / "renders" / s["id"], s["id"])
            if not take:
                print(f"# {s['id']}: no take", file=sys.stderr)
                continue
            D, T = float(s["duration_s"]), dur(take)
            trim = (s.get("motion") or {}).get("trim")
            text = f"{s['id']}  take {take.name.split('-take-')[1].removesuffix('.mp4')}"
            font = ImageFont.truetype(FONT, 20)
            tw = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(text, font=font)) + 16
            lab = Image.new("RGBA", (tw, 30), (0, 0, 0, 115))
            ImageDraw.Draw(lab).text((8, 4), text, font=font, fill=(255, 255, 255, 220))
            lab_png = Path(td) / f"{k:03d}.png"
            lab.save(lab_png)
            if trim:
                vf = f"trim={trim[0]}:{trim[1]},setpts=PTS-STARTPTS"
            elif T > 2 * D:
                vf = f"setpts=PTS*{D / T:.4f},trim=0:{D}"
            else:
                vf = f"trim=0:{min(D, T)},setpts=PTS-STARTPTS"
            seg = Path(td) / f"{k:03d}.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(take), "-i", str(lab_png), "-filter_complex",
                            f"[0:v]{vf},fps=24,scale=1280:720[v];[v][1:v]overlay=16:H-46", "-an",
                            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(seg)], check=True)
            parts.append(seg)
        lst = Path(td) / "list.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    print(f"{out}: {len(parts)} shots, {dur(out):.1f} s")


if __name__ == "__main__":
    main()
