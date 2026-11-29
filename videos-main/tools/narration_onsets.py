#!/usr/bin/env python3
"""Check (and correct, as a NEW version) the sentence timing of a film's narration against the recording itself.

A narration timing file (shots.yaml header `narration_timing`: id, start, end per sentence) is only as good as its
alignment. Two errors have made lines lag their picture (2026-11-23, Thirumangai §9 and §2/§4/§7):
  1. START BEFORE THE SPEECH ONSET: some pauses of the TTS recording end in ~0.6 s of digital silence; silencedetect
     splits such a pause in two at the join, and the alignment took the first half's end as the sentence start, so the
     voice begins up to 0.64 s after the line's first frame.
  2. SENTENCE ON THE WRONG SPEECH CHUNK: the alignment assumed every script sentence is spoken; the mangala slokam
     (N09-010) is not (the recording leaves 7.24 s of digital silence for it, like the pasurams), so N09-005..N09-010
     were each assigned to the speech of the sentence before or after (found by matching repeated words against their
     known earlier occurrences; see films/thirumangai-alvar/dailies/sync-S09-diagnosis.md).

Speech onset (used by both commands, and by tools/section_cut.py's sync report): the first 5 ms frame at or after
`start - 0.05` whose peak is above -35 dBFS and where at least half of the next 80 ms is too (a few-ms blip at the
join of a pause is not speech).

Commands
  check <film> [--timing FILE] [--tol 0.06]
        every sentence whose start is not its measured speech onset (|delta| > tol), with the shots that start a line
        on it (first narration id of a shot)
  write <film> <out.json> [--timing FILE] [--overrides FILE] [--tol 0.02]
        a new timing version (refuses to overwrite): the overrides file (a JSON list of {id, start, end, note[,
        placeholder]}) is applied first, then every start is moved to its measured speech onset (ends are kept: they are
        pause starts); each changed sentence gets `fix` (what changed, from what) and gap_before is recomputed.
        A placeholder sentence (not spoken in the recording) keeps its start/end as given and is never snapped.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
SR, HOP = 16000, 80          # 5 ms frames
TH_DB, WIN, FRAC, BACK = -35.0, 16, 0.5, 0.05


def decode(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def voiced(x: np.ndarray, sr: int = SR) -> np.ndarray:
    """Per 5 ms frame: peak above -35 dBFS."""
    hop = sr * HOP // SR
    n = len(x) // hop
    return np.abs(x[:n * hop].reshape(n, hop)).max(1) > 10 ** (TH_DB / 20)


def onset(on: np.ndarray, t: float, back: float = BACK, look: float = 3.0):
    """Speech onset at/after t - back (seconds), or None within `look` s."""
    fr = HOP / SR
    i, j = max(0, int(round((t - back) / fr))), min(len(on), int(round((t + look) / fr)))
    for k in range(i, j):
        if on[k] and on[k:k + WIN].mean() >= FRAC:
            return round(k * fr, 3)
    return None


def silences(on: np.ndarray, t0: float, t1: float, min_len: float):
    """Runs of unvoiced frames of at least min_len seconds inside [t0, t1]."""
    fr = HOP / SR
    i, j = max(0, int(t0 / fr)), min(len(on), int(t1 / fr))
    out, k = [], i
    while k < j:
        if not on[k]:
            m = k
            while m < j and not on[m]:
                m += 1
            if (m - k) * fr >= min_len:
                out.append((round(k * fr, 3), round(m * fr, 3)))
            k = m
        else:
            k += 1
    return out


def load(film: str, timing: str | None):
    fdir = ROOT / "films" / film
    data = yaml.safe_load((fdir / "shots.yaml").read_text())
    tp = fdir / (timing or data["narration_timing"])
    return fdir, data, tp, json.loads(tp.read_text())


def line_starts(data):
    """sentence id -> shots whose narration starts with it."""
    m = {}
    for s in data["shots"]:
        ids = s.get("narration_ids") or []
        if ids and s.get("status") != "omitted":
            m.setdefault(ids[0], []).append(s["id"])
    return m


def cmd_check(a):
    fdir, data, tp, tim = load(a.film, a.timing)
    on = voiced(decode(fdir / data["narration"]))
    starts = line_starts(data)
    bad = 0
    print(f"{tp.relative_to(fdir)}: {len(tim)} sentences; speech onset vs start (tolerance {a.tol:.2f}s)")
    for x in tim:
        if x.get("placeholder"):
            continue
        o = onset(on, x["start"])
        d = None if o is None else o - x["start"]
        if d is None or abs(d) > a.tol:
            bad += 1
            print(f"  {x['id']}: start {x['start']:8.2f}  onset {o if o is not None else '-':>8}  "
                  f"{'' if d is None else f'{d:+.2f}s'}  line start of: {', '.join(starts.get(x['id'], [])) or '-'}")
    print(f"{bad} sentence(s) off")


def cmd_write(a):
    fdir, data, tp, tim = load(a.film, a.timing)
    out = Path(a.out) if Path(a.out).is_absolute() else fdir / a.out
    if out.exists():
        sys.exit(f"refusing to overwrite {out}")
    on = voiced(decode(fdir / data["narration"]))
    ov = {o["id"]: o for o in json.loads(Path(a.overrides).read_text())} if a.overrides else {}
    res = []
    for x in tim:
        y = dict(x)
        fixes = []
        if x["id"] in ov:
            o = ov[x["id"]]
            y["start"], y["end"] = o["start"], o["end"]
            if o.get("placeholder"):
                y["placeholder"] = o["placeholder"]
            fixes.append(f"re-aligned {x['start']:.2f}-{x['end']:.2f} -> {o['start']:.2f}-{o['end']:.2f}: {o['note']}")
        if not y.get("placeholder"):
            m = onset(on, y["start"])
            if m is not None and abs(m - y["start"]) > a.tol:
                fixes.append(f"start {y['start']:.2f} -> {m:.2f} (measured speech onset, {m - y['start']:+.2f}s)")
                y["start"] = round(m, 2)
        if fixes:
            y["fix"] = "; ".join(fixes)
        res.append(y)
    for i, y in enumerate(res):
        y["gap_before"] = round(y["start"] - (res[i - 1]["end"] if i else 0.0), 2)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n")
    print(f"{out}: {sum('fix' in y for y in res)} of {len(res)} sentences changed")
    for y in res:
        if "fix" in y:
            print(f"  {y['id']}: {y['fix']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("check")
    c.add_argument("film")
    c.add_argument("--timing")
    c.add_argument("--tol", type=float, default=0.06)
    w = sp.add_parser("write")
    w.add_argument("film")
    w.add_argument("out")
    w.add_argument("--timing")
    w.add_argument("--overrides")
    w.add_argument("--tol", type=float, default=0.02)
    a = ap.parse_args()
    {"check": cmd_check, "write": cmd_write}[a.cmd](a)


if __name__ == "__main__":
    main()
