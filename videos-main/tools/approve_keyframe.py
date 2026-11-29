#!/usr/bin/env python3
"""Record a director's keyframe approval in films/<film>/shots.yaml (text-level edit, keeps the file's layout).

Usage: tools/approve_keyframe.py <film> <shot-id> <keyframe path relative to the film> <event-id> [--card <queue-id>] [--text "..."]

Sets status: keyframe_ok, keyframe.approved: <path>, and appends a dated note quoting the event.
Only run this for an approval the director gave (a review-app approve_keyframe event or an explicit chat approval).
"""
import argparse, datetime, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("shot"); ap.add_argument("path"); ap.add_argument("event")
    ap.add_argument("--card", default=""); ap.add_argument("--text", default="")
    a = ap.parse_args()
    film = ROOT / "films" / a.film
    if not (film / a.path).exists():
        sys.exit(f"missing keyframe file: {a.path}")
    f = film / "shots.yaml"
    lines = f.read_text().split("\n")
    start = next((i for i, l in enumerate(lines) if l.strip() == f"- id: {a.shot}"), None)
    if start is None:
        sys.exit(f"shot not found: {a.shot}")
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^\S", lines[i]) or lines[i].startswith("- id:")), len(lines))
    block = lines[start:end]
    # status
    si = next((i for i, l in enumerate(block) if l.startswith("  status:")), None)
    if si is None:
        block.append("  status: keyframe_ok")
    else:
        if block[si].split(":", 1)[1].strip() in ("motion_ok", "locked"):
            sys.exit(f"{a.shot} is {block[si].split(':', 1)[1].strip()}; not touching it")
        block[si] = "  status: keyframe_ok"
    # keyframe.approved
    ki = next((i for i, l in enumerate(block) if l.startswith("  keyframe:")), None)
    if ki is None:
        block += ["  keyframe:", f"    approved: {a.path}"]
    else:
        kend = next((i for i in range(ki + 1, len(block)) if not block[i].startswith("    ")), len(block))
        ai = next((i for i in range(ki + 1, kend) if block[i].startswith("    approved:")), None)
        if ai is not None:
            block[ai] = f"    approved: {a.path}"
        else:
            block.insert(ki + 1, f"    approved: {a.path}")
    # note
    day = datetime.date.today().isoformat()
    card = f" on card {a.card}" if a.card else ""
    extra = f": {a.text}" if a.text else ""
    note = f"{day} keyframe approved by the director: review app event {a.event}{card} ({Path(a.path).name}){extra}"
    note_line = "  - '" + note.replace("'", "''") + "'"
    ni = next((i for i, l in enumerate(block) if l.startswith("  notes:")), None)
    if ni is None:
        block += ["  notes:", note_line]
    else:
        j = ni + 1
        while j < len(block) and (block[j].startswith("  - ") or block[j].startswith("    ")):
            j += 1
        block.insert(j, note_line)
    new = lines[:start] + block + lines[end:]
    text = "\n".join(new)
    d = yaml.safe_load(text)  # validate before writing
    s = next(x for x in d["shots"] if x["id"] == a.shot)
    assert s["status"] == "keyframe_ok" and s["keyframe"]["approved"] == a.path
    f.write_text(text)
    print(f"{a.shot}: keyframe_ok, approved {a.path}")


if __name__ == "__main__":
    main()
