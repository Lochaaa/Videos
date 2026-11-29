#!/usr/bin/env python3
"""Record a director's motion approval in films/<film>/shots.yaml (text-level edit, keeps the file's layout).

Usage: tools/approve_motion.py <film> <shot-id> <take path relative to the film> <event-id> [--card <queue-id>] [--text "..."]

Sets status: motion_ok, motion.approved and motion.select to the take, and appends a dated note quoting the event.
Only run this for an approval the director gave (a review-app approve_motion event or an explicit chat approval).
"""
import argparse
import datetime
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("shot"); ap.add_argument("take"); ap.add_argument("event")
    ap.add_argument("--card", default=""); ap.add_argument("--text", default="")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    if not (film / a.take).exists():
        sys.exit(f"missing take: {a.take}")
    f = film / "shots.yaml"
    L = f.read_text().split("\n")
    s = L.index(f"- id: {a.shot}")
    e = next((i for i in range(s + 1, len(L)) if L[i].startswith("- id:")), len(L))
    blk = L[s:e]
    si = next(i for i, l in enumerate(blk) if l.startswith("  status:"))
    if blk[si].split(":", 1)[1].strip() == "locked":
        sys.exit(f"{a.shot} is locked; not touching it")
    blk[si] = "  status: motion_ok"
    mi = next((i for i, l in enumerate(blk) if l.startswith("  motion:")), None)
    if mi is None:
        sys.exit(f"{a.shot} has no motion block (no takes recorded)")
    mend = next((i for i in range(mi + 1, len(blk)) if not blk[i].startswith("    ")), len(blk))
    sub = [l for l in blk[mi:mend] if not l.startswith("    approved:") and not l.startswith("    select:")]
    sub += [f"    approved: {a.take}", f"    select: {a.take}"]
    blk[mi:mend] = sub
    day = datetime.date.today().isoformat()
    note = (f"{day} motion approved by the director: review app event {a.event}"
            + (f" on card {a.card}" if a.card else "") + f" ({Path(a.take).name})" + (f": {a.text}" if a.text else ""))
    line = "  - '" + note.replace("'", "''") + "'"
    ni = next((i for i, l in enumerate(blk) if l.startswith("  notes:")), None)
    if ni is None:
        blk += ["  notes:", line]
    else:
        j = ni + 1
        while j < len(blk) and (blk[j].startswith("  - ") or blk[j].startswith("    ")):
            j += 1
        blk.insert(j, line)
    text = "\n".join(L[:s] + blk + L[e:])
    d = yaml.safe_load(text)
    x = next(x for x in d["shots"] if x["id"] == a.shot)
    assert x["status"] == "motion_ok" and x["motion"]["approved"] == a.take
    f.write_text(text)
    print(f"{a.shot}: motion_ok, approved {a.take}")


if __name__ == "__main__":
    main()
