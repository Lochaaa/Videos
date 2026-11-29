#!/usr/bin/env python3
"""Per-shot frame cadence of a cut: are drawings held on clean twos?

Decodes the cut small and grey, takes the mean absolute difference between consecutive frames, and marks each frame
C (a new drawing) or D (a repeat). The film's look holds every drawing for exactly 2 frames, so inside a shot the
pattern should alternate C D C D. Reports, per shot (from the EDL), the share of frames that break that alternation
and the hold lengths seen.

Usage: tools/cadence_report.py <film> <version> [--json out.json]
"""
import argparse, json, subprocess
from collections import Counter
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
ap = argparse.ArgumentParser(); ap.add_argument("film"); ap.add_argument("version"); ap.add_argument("--json")
a = ap.parse_args()
F = ROOT / "films" / a.film
edl = json.loads((F / f"cut/{a.version}-edl.json").read_text()); rows = edl["shots"] if isinstance(edl, dict) else edl
W, H = 320, 180
raw = subprocess.run([FF, "-v", "error", "-i", str(F / f"cut/{a.version}.mp4"), "-vf", f"scale={W}:{H}:flags=area,format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
# ignore the bottom band (burnt-in captions change on their own clock)
d = np.r_[np.inf, np.abs(np.diff(V[:, :int(H * 0.82)], axis=0)).mean(axis=(1, 2))]
out = []; f0 = 0
for r in rows:
    n = r["frames"]; dd = d[f0:f0 + n].copy(); dd[0] = np.inf   # the cut itself is always a change
    hi = np.sort(dd[1:])[::-1]
    # threshold between "same drawing" (encode noise) and "new drawing": midpoint of the two clusters (robust)
    lo_level = np.percentile(dd[1:], 25); hi_level = np.percentile(dd[1:], 85)
    thr = max(0.35, lo_level + 0.35 * (hi_level - lo_level))
    C = dd > thr
    holds = []; run = 0
    for c in C:
        if c and run: holds.append(run); run = 1
        else: run += 1
    holds.append(run)
    inner = holds[1:-1] if len(holds) > 2 else holds
    hc = Counter(inner); bad = sum(v for k, v in hc.items() if k != 2)
    out.append({"id": r["id"], "frames": n, "drawings": int(C.sum()), "holds": dict(sorted(hc.items())),
                "non_twos_holds": bad, "share_bad": round(bad / max(1, len(inner)), 3), "thr": round(float(thr), 3)})
    f0 += n
bad = [o for o in out if o["share_bad"] > 0.08]
for o in out:
    flag = "  <-- not clean twos" if o in bad else ""
    print(f"{o['id']}: holds {o['holds']} bad {o['share_bad']:.0%}{flag}")
print(f"\n{len(bad)} of {len(out)} shots not clean twos (>8% of holds not 2 frames): " + ", ".join(o["id"] for o in bad))
if a.json: Path(a.json).write_text(json.dumps(out, indent=1))
