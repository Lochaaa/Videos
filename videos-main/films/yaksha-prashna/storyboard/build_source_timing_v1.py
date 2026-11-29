#!/usr/bin/env python3
"""Write scripts/narration-source-te.json for Yaksha Prashna: the per-line timing file that tools/script_lines.py and
the review app's "Edit wording" tab read. This film has no Telugu: "te" is empty and te_dur_s is null; the timing
(cut_time, room_s, shots) comes from the storyboard v1 timeline. room_s = the shot's length minus the lead-in, the
tail and the other lines in the same shot (the longer of the Tamil and English estimates). Never overwrites.
"""
import json
import sys
from pathlib import Path

import yaml

FILM = Path(__file__).resolve().parent.parent
out = FILM / "scripts/narration-source-te.json"
if out.exists():
    sys.exit(f"refusing to overwrite {out}")
shots = yaml.safe_load((FILM / "shots.yaml").read_text())["shots"]
ta = {r["id"]: r for r in json.loads((FILM / "scripts/narration-ta.json").read_text())}
en = {r["id"]: r for r in json.loads((FILM / "scripts/narration-en.json").read_text())}
est = {i: max(ta[i]["est_s"], en[i]["est_s"]) for i in ta}  # the longer read of each line
rows, t = [], 0.0
for s in shots:
    ids = s["narration_ids"]
    for k, i in enumerate(ids):
        others = sum(est[j] for j in ids if j != i) + 0.3 * (len(ids) - 1)
        before = sum(est[j] for j in ids[:k]) + 0.3 * k
        start = t + 0.3 + before
        rows.append({"id": i, "section": i[1:3], "te": "", "te_dur_s": None,
                     "room_s": round(s["duration_s"] - 0.3 - 0.4 - others + 0.4, 2),
                     "cut_time": f"{int(start // 60)}:{start % 60:04.1f}", "shots": [s["id"]], "placeholder": False})
    t += s["duration_s"]
out.write_text(json.dumps(rows, ensure_ascii=False, indent=1))
print(f"wrote {out.relative_to(FILM.parent.parent)} ({len(rows)} lines)")
