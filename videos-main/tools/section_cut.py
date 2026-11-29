#!/usr/bin/env python3
"""Assemble a section cut (picture + the director's narration) from shots.yaml for the Thirumangai Alvar film.

Picture: shots whose id starts with the prefix (status omitted skipped), in shots.yaml order; each is planned at
duration_s + breath_s. The source is motion.approved or motion.select (a video take), else
renders/<id>/<id>-still-move-*.mp4 (newest; tools/still_move.py), else the approved keyframe held (animatic placeholder,
reported). Sources are trimmed from their start; a source shorter than its slot is filled as below. Hard cuts. 24 fps,
1920x1080.

Narration (default): the film's narration file (shots.yaml header `narration`) and its sentence timing (header
`narration_timing`: id, start, end of every sentence, measured on the recording). A shot's line runs from the start of
its first `narration_ids` sentence to the end of its last. A shot whose first id is already in the line before it
continues that line; it starts a new piece of the line only if it carries its own phrase (its `narration` text differs)
and its `audio_in` falls inside the line, and then only at a pause of the recording within 0.6 s of that audio_in
(else the line plays on unbroken: never a cut inside a word). Otherwise `audio_in` is not used; every audio_in that
disagrees with the timing file is reported (shots.yaml is never edited). A sentence that no shot carries stays in the
narration after the line before it (reported). Each line starts on its first shot's first frame (a 0.05 s pre-roll of
the pause before it is laid under the cut, except at the cut's first frame).

Picture waits for narration (default): a line needs its speech plus the narrator's own pause after it (capped at
--pause-cap, default 1.0 s; no pause before the next piece of a split line). When the line's shots are shorter than
that, the LAST shot of the line is lengthened (more of its own take while there is any, then filled as below), so
the next line again starts on its own shot's first frame and no lag builds up. Narration is never sped up, stretched or
cut (director 2026-11-21). Every lengthened slot is reported with the amount, as is every shot whose picture runs on
for 3 s or more after its line. --no-fit keeps the planned slots and staggers a line later when the line before it has
not finished (reported).

Filling a slot longer than its source (default since 2026-11-23; director: "the last frame freezes while the narration
is ongoing"). A frozen frame stands out because the line boil and paper grain of the Style C look stop. Instead:
  1. Longer still move: a still move (<id>-still-move-vN.mp4) is replaced by another version of the same shot's still
     move that covers the slot (newest such version; rendered with tools/still_move.py, same move and amount, longer).
  2. Retime: the take is slowed to fill the slot, up to --max-stretch (default 1.25 = 80 % speed, the speed of the
     director-approved S01-180 "slow80"). It is rebuilt ON TWOS from its pre-look RAW (<stem>.mp4 or <stem>-raw.mp4
     next to <stem>-post[-...].mp4): one raw frame per drawing (nearest frame, no blending, no interpolation), spread
     evenly over the part of the raw the post file shows (a trimmed post such as -post-cut13 keeps its trim), each held
     2 frames; then tools/post_look.py re-applies the Style C look (--twos --boil 1 --texture 0.22 --offset 1, the
     grade that reproduces the post file's frame 0, checked) on the same 2-frame grid, so cadence, boil and grain are
     exactly those of the take. On a 30 fps raw, x1.25 is exactly every 2nd raw frame per drawing.
  3. Living hold: what the retime cannot cover holds the take's last drawing, still run through the look, so the line
     boil and the paper grain keep changing every 2 frames (a hand-drawn held drawing, not a stopped video);
     --hold-push A adds a slow eased push-in of A (e.g. 0.02) over the hold (default 0: locked camera). An approved
     keyframe placeholder is held the same way.
Without a raw that reproduces the post file (or for a still move with no longer version), the post file itself is
retimed drawing by drawing (twos with an occasional four) and the hold gets boil + grain laid over the finished frame;
both are reported. Each shot's fill is reported (stretch, hold left alive, and the take length that would need neither).
--frozen-holds: the behaviour before this, kept for comparison (the source's last frame held as is, keyframes static).

Sync checks (2026-11-23, after the §9 lag; they change nothing, they report): every line's start in the recording is
compared with the measured speech onset there (tools/narration_onsets.py: first 5 ms frame above -35 dBFS, sustained);
a line whose voice starts more than 0.06 s after its timing-file start is reported (fix the timing file with
tools/narration_onsets.py, as a new version). A sentence marked `placeholder` in the timing file (not spoken in the
recording, e.g. the §9 mangala slokam) is a silent line, reported. After rendering, the speech onset of every line is
measured again in the output audio: the EDL's narration entries get onset_out (cut time) and sync_err (onset_out - pic),
plus every silence > 1.2 s inside a line's speech; the table is printed.

Sung verses (2026-11-23): a shot may carry `verse_audio: {file: <film-relative WAV>, at: <s after the shot's first
frame>}` (the director's own sung pasuram or slokam, cleaned with tools/verse_clean.py). The file is mixed into the cut
at that shot's start + at, at unity gain, converted exactly like the narration (48 kHz stereo), never trimmed, retimed or
ducked; the narration is not ducked under it either. The verse slot's picture is fitted in shots.yaml (duration_s), not
here. The plan reports, per verse: start, voice onset/end in the cut, the lead-in after the previous narration line's
speech and the tail before the next one, and every overlap of its voice with a spoken narration line (a placeholder line
is silent and does not count). A verse that runs past the picture holds the picture end (reported). After rendering, the
verse's onset/end, the narration heard inside it (measured on the narration-only bed), the mix's peak and clipped samples
are measured; the EDL gets a `verses` block (only when the cut has verses). A cut without verse_audio is built exactly
as before.

--legacy: the narration behaviour before 2026-11-23, kept for comparison: each distinct `audio_in` begins a segment that
runs to the next distinct audio_in (the last runs to its shot's audio_in + duration_s), placed at the first shot carrying
that audio_in but never before the previous segment ends; planned slots. It is also used, with a note, when the header
has no `narration_timing`, or a shot with an `audio_in` has no `narration_ids` or one missing from the timing file.

Outputs (refuses to overwrite): cut/<prefix>-<ver>.mp4, cut/<prefix>-<ver>-review.mp4 (960x540), cut/<prefix>-<ver>-edl.json
(shots: planned_len, len, ext, start, fill (how, stretch, hold, base raw|post, raw, grade); narration: a0 (line start in
the recording), end (speech end), a1 (audio taken up to), pic (its shot's first frame), at (where a0 plays in the cut);
sync: per shot, slot start vs line start, or cont./silent; verses (if any): shot, file, at, start, len, voice_on/off,
lead_in, tail, overlap, measured; notes). --dry-run prints the plan and the sync table and
writes nothing.

--sfx [PLAN] (opt-in, default off; 2026-11-23): after the cut is built, tools/sfx_layer.py lays the film's natural sound
plan (default films/<film>/audio/sfx/sfx-plan.yaml) under it as the NEXT version (e.g. S04-v004 -> S04-v005 with SFX);
the cut built here stays the plain narration cut.

Usage: tools/section_cut.py <film> <prefix, e.g. S01> <version, e.g. v001> [--no-fit] [--pause-cap S] [--legacy]
       [--max-stretch F] [--hold-push A] [--frozen-holds] [--dry-run] [--sfx [PLAN]]
"""
import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from narration_onsets import decode as decode_audio, onset as speech_onset, silences as quiet_runs, voiced  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ONSET_TOL = 0.06    # s: a line whose voice starts later than this after its a0 is reported
GAP_REPORT = 1.2    # s: silences longer than this inside a line's speech are reported
FPS, W, H = 24, 1920, 1080
PRE = 0.05          # s of the pause before a line laid under the cut (never inside a word: lines start at onsets/pauses)
SPLIT_WIN = 0.6     # s: a phrase split snaps to a pause of the recording within this distance of its audio_in
LONG_TAIL = 3.0     # s of picture after a line's speech that gets reported
LOOK = ["--twos", "--boil", "1", "--texture", "0.22", "--offset", "1"]   # Style C recipe (CLAUDE.md)
HOLD_LOOK = ["--boil", "1", "--texture", "0.22"]   # laid over an already-looked frame (no raw): no second offset
GRADES = ["none", "storm-colour", "presence", "darshan", "storm"]
LOOK_TOL = 3.0      # mean |diff| (0-255, 480x270) of the post's frame 0 vs the recipe re-run on its raw (match 1.2-1.7,
                    # wrong grade >= 6, measured 2026-11-23)
STILL_MOVE = re.compile(r"-still-move-v(\d+)\.mp4$")


def dur(p: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True, check=True).stdout.strip())


def frames(x: float) -> float:
    return round(x * FPS) / FPS


def ceil_frames(x: float) -> float:
    return math.ceil(x * FPS - 1e-6) / FPS


def text_of(s) -> str:
    return " ".join((s.get("narration") or "").replace("(cont.)", " ").split())


def vinfo(p: Path):
    """width, height, fps, frame count of a video."""
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate,nb_frames", "-of", "json", str(p)],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    n = int(s.get("nb_frames") or 0) or int(subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames",
         "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip())
    return int(s["width"]), int(s["height"]), float(num) / float(den), n


def grab(p: Path, n: int) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"select=eq(n\\,{n}),scale=480:270", "-fps_mode",
                        "passthrough", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(270, 480, 3).astype(np.float32)


def post_look(src: Path, dst: Path, args):
    subprocess.run([sys.executable, str(ROOT / "tools/post_look.py"), str(src), str(dst)] + args, check=True,
                   stdout=subprocess.DEVNULL)


def raw_of(p: Path):
    """The pre-look source of a post file: <stem>-post[-anything].mp4 -> <stem>.mp4 or <stem>-raw.mp4."""
    stem = re.sub(r"-post(-.*)?$", "", p.stem)
    if stem == p.stem:
        return None
    return next((c for c in (p.with_name(f"{stem}.mp4"), p.with_name(f"{stem}-raw.mp4")) if c.exists()), None)


def match_grade(raw: Path, post: Path, td: Path):
    """(grade, diff): the post_look grade under which the Style C recipe turns the raw's frame 0 into the post's frame 0;
    grade None when none is within LOOK_TOL."""
    png, clip = td / f"{post.stem}-f0.png", td / f"{post.stem}-probe.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-frames:v", "1", str(png)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(png), "-frames:v", "4",
                    "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(clip)], check=True)
    ref, best = grab(post, 0), (None, 1e9)
    for g in GRADES:
        o = td / f"{post.stem}-probe-{g}.mp4"
        post_look(clip, o, LOOK + ([] if g == "none" else ["--grade", g]))
        d = float(np.abs(grab(o, 0) - ref).mean())
        if d < best[1]:
            best = (g, d)
        if best[1] < LOOK_TOL:
            break
    return best if best[1] < LOOK_TOL else (None, best[1])


def write_frames(src: Path, idx, out: Path, push=None):
    """Encode frames idx (non-decreasing indices into src, which is decoded once, streaming) at 24 fps, losslessly
    enough for a second look pass. push = (first frame, amount): an eased centre push-in from that frame to the end,
    changing per drawing (2 frames)."""
    w, h, _, _ = vinfo(src)
    fs = w * h * 3
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-fps_mode", "passthrough", "-f", "rawvideo",
                            "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r",
                            str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(out)],
                           stdin=subprocess.PIPE)
    cur, buf = -1, None
    for k, i in enumerate(idx):
        while cur < i:
            b = dec.stdout.read(fs)
            if len(b) < fs:          # the source ended early: keep its last frame
                break
            buf, cur = b, cur + 1
        fr = buf
        if push and k >= push[0] and push[1] > 0:
            n = max(1, (len(idx) - push[0]) // 2)
            t = min(1.0, ((k - push[0]) // 2) / max(1, n - 1))
            z = 1 + push[1] * t * t * (3 - 2 * t)
            vw, vh = w / z, h / z
            im = Image.frombytes("RGB", (w, h), buf)
            fr = im.resize((w, h), Image.LANCZOS, box=((w - vw) / 2, (h - vh) / 2, (w + vw) / 2, (h + vh) / 2)).tobytes()
        enc.stdin.write(fr)
    enc.stdin.close()
    enc.wait()
    dec.stdout.close()
    dec.kill()
    dec.wait()
    if enc.returncode:
        sys.exit(f"encoding {out} failed")


def plan_fill(film: Path, e, a, td: Path, notes):
    """How a slot longer than its source is filled (docstring, 'Filling a slot'); None = nothing to fill."""
    if a.frozen_holds:
        return None
    N = round(e["len"] * FPS)
    if e["kind"] == "keyframe-hold":
        return {"how": "living hold", "base": "keyframe", "stretch": None, "hold": round(N / FPS, 4), "frames": N,
                "motion_frames": 0}
    if e["src_len"] is None or e["src_len"] * FPS + 0.5 >= N:
        return None
    p = film / e["src"]
    if STILL_MOVE.search(p.name):
        cur_v = int(STILL_MOVE.search(p.name).group(1))
        # only a NEWER version of the selected still move (an older version may show an older keyframe: 2026-11-24,
        # S03-080 had fallen back from still-move-v2 (approved archa image) to v1 (the old empty sanctum))
        longer = [q for q in p.parent.glob(f"{e['id']}-still-move-v*.mp4")
                  if q != p and STILL_MOVE.search(q.name) and int(STILL_MOVE.search(q.name).group(1)) > cur_v
                  and dur(q) * FPS + 0.5 >= N]
        if longer:
            q = max(longer, key=lambda q: int(STILL_MOVE.search(q.name).group(1)))
            fill = {"how": "longer still move", "replaces": e["src"], "stretch": None, "hold": 0.0}
            e["src"], e["src_len"] = str(q.relative_to(film)), dur(q)
            return fill
        notes.append(f"{e['id']}: still move {p.name} is shorter than its slot and no longer version exists "
                     f"(tools/still_move.py, same move, --dur {N / FPS:.3f}); retimed from the file itself")
    raw = None if STILL_MOVE.search(p.name) else raw_of(p)
    grade = None
    if raw is not None:
        grade, diff = match_grade(raw, p, td)
        if grade is None:
            notes.append(f"{e['id']}: {raw.name} does not reproduce {p.name} under the Style C recipe (frame-0 diff "
                         f"{diff:.1f} > {LOOK_TOL}); retimed from the post file instead")
            raw = None
    elif not STILL_MOVE.search(p.name):
        notes.append(f"{e['id']}: no raw found next to {p.name}; retimed from the post file")
    src_frames = e["src_len"] * FPS
    if N <= src_frames * a.max_stretch + 0.5:
        mo = N
    else:
        mo = min(N, 2 * math.floor(src_frames * a.max_stretch / 2 + 1e-6))    # whole drawings, never above the cap
    return {"how": "retime" + (" + living hold" if mo < N else ""), "base": "raw" if raw is not None else "post",
            "raw": str(raw.relative_to(film)) if raw is not None else None, "grade": grade,
            "stretch": round(mo / src_frames, 3), "hold": round((N - mo) / FPS, 4), "frames": N, "motion_frames": mo,
            "push": a.hold_push if mo < N else 0.0}


def render_fill(film: Path, e, td: Path) -> Path:
    """The filled clip for a shot (at its source's own size; conformed to 1920x1080 by the caller)."""
    f, i = e["fill"], e["id"]
    N, mo = f["frames"], f["motion_frames"]
    extra = 2                                       # a little more than the slot; the conform trims it
    if f["base"] == "keyframe":
        still = td / f"{i}-key.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(film / e["src"]),
                        "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1",
                        "-frames:v", str(N + extra), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(still)],
                       check=True)
        out = td / f"{i}-living.mp4"
        post_look(still, out, LOOK)
        return out
    push = (mo, f.get("push") or 0.0)
    D = math.ceil(mo / 2)
    if f["base"] == "raw":
        raw = film / f["raw"]
        _, _, rfps, rn = vinfo(raw)
        B = max(1, min(rn, round(e["src_len"] * rfps)))       # the part of the raw that the post file shows
        draw = [round(d * (B - 1) / (D - 1)) if D > 1 else 0 for d in range(D)]
        idx = [draw[k // 2] for k in range(mo)] + [B - 1] * (N - mo + extra)
        timed = td / f"{i}-timed-raw.mp4"
        write_frames(raw, idx, timed, push)
        out = td / f"{i}-filled.mp4"
        post_look(timed, out, LOOK + ([] if f["grade"] in (None, "none") else ["--grade", f["grade"]]))
        return out
    post = film / e["src"]
    n = vinfo(post)[3]
    Ds = math.ceil(n / 2)                                     # the post's drawings: frames 0, 2, 4, ...
    draw = [min(n - 1, 2 * round(d * (Ds - 1) / (D - 1))) if D > 1 else 0 for d in range(D)]
    motion = td / f"{i}-timed-post.mp4"
    write_frames(post, [draw[k // 2] for k in range(mo)] or [0], motion)
    if mo >= N:
        return motion
    held = td / f"{i}-held.mp4"
    write_frames(post, [n - 1] * (N - mo + extra), held, (0, push[1]))
    alive = td / f"{i}-held-alive.mp4"
    post_look(held, alive, HOLD_LOOK)
    out = td / f"{i}-filled.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(motion), "-i", str(alive), "-filter_complex",
                    "[0:v][1:v]concat=n=2:v=1[v]", "-map", "[v]", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p",
                    str(out)], check=True)
    return out


def fill_text(e) -> str:
    f = e.get("fill")
    if not f:
        held = e["len"] - e["src_len"] if e["src_len"] is not None else 0.0
        return f"last frame held {held:.2f}s (frozen)" if held > 1e-3 else ""
    if f["how"] == "longer still move":
        return f"covered by the longer still move {Path(e['src']).name} (was {Path(f['replaces']).name})"
    if f["how"] == "living hold":
        return "keyframe held as a living drawing (boil + grain)"
    s = f"take retimed x{f['stretch']:.2f} on twos from its {'raw' if f['base'] == 'raw' else 'post file'}"
    if f["hold"] > 1e-3:
        extras = (", laid over the finished frame" if f["base"] == "post" else "") + \
                 (f", push-in {f['push']:.0%}" if f.get("push") else "")
        s += f", then its last drawing held {f['hold']:.2f}s alive (boil + grain{extras})"
    return s


def pause_near(nar: Path, t: float):
    """Midpoint of the pause (>= 0.12 s under -35 dB) nearest to t within SPLIT_WIN, else None."""
    t0 = max(0.0, t - SPLIT_WIN - 0.2)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{t0:.3f}", "-t", f"{2 * SPLIT_WIN + 0.4:.3f}",
                        "-i", str(nar), "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    mids = [t0 + (a + b) / 2 for a, b in zip(st, en)]
    mids = [m for m in mids if abs(m - t) <= SPLIT_WIN]
    return min(mids, key=lambda m: abs(m - t)) if mids else None


def voice_end(on: np.ndarray, t0: float, t1: float):
    """Last voiced 5 ms frame end in [t0, t1] with at least half of the 80 ms before it voiced (the onset rule backwards)."""
    fr = 0.005
    i, j = max(0, int(round(t0 / fr))), min(len(on), int(round(t1 / fr)))
    for k in range(j - 1, i - 1, -1):
        if on[k] and on[max(0, k - 15):k + 1].mean() >= 0.5:
            return round((k + 1) * fr, 3)
    return None


def plan_verses(film: Path, shots, edl, segs, total, notes):
    """Where each shot's verse_audio plays in the cut, its voice span, lead-in, tail and overlaps with spoken narration.
    Returns (verses, extra seconds the picture must be held at its end)."""
    out = []
    spoken = [(g["at"], g["at"] + g["end"] - g["a0"], g["shot"]) for g in segs if not g.get("placeholder")]
    for i, s in enumerate(shots):
        va = s.get("verse_audio")
        if not va:
            continue
        p = film / va["file"]
        if not p.exists():
            sys.exit(f"{s['id']}: verse_audio {va['file']} not found")
        at = float(va.get("at") or 0.0)
        if at < 0:
            sys.exit(f"{s['id']}: verse_audio at must be >= 0")
        on = voiced(decode_audio(p))
        L = dur(p)
        v_on, v_off = speech_onset(on, 0.0, back=0.0, look=L), voice_end(on, 0.0, L)
        if v_on is None or v_off is None:
            sys.exit(f"{s['id']}: no voice found in {va['file']}")
        start = round(edl[i]["start"] + at, 4)
        v = {"shot": s["id"], "file": va["file"], "at": at, "start": start, "len": round(L, 4), "end": round(start + L, 4),
             "gain_db": 0.0, "voice_on": round(start + v_on, 3), "voice_off": round(start + v_off, 3)}
        before = [x for x in spoken if x[1] <= v["voice_on"] + 1e-3]
        after = [x for x in spoken if x[0] >= v["voice_off"] - 1e-3]
        v["lead_in"] = round(v["voice_on"] - max(x[1] for x in before), 3) if before else None
        v["prev_line"] = max(before, key=lambda x: x[1])[2] if before else None
        v["tail"] = round(min(x[0] for x in after) - v["voice_off"], 3) if after else None
        v["next_line"] = min(after, key=lambda x: x[0])[2] if after else None
        v["overlap"] = [{"line": x[2], "from": round(max(x[0], v["voice_on"]), 3), "to": round(min(x[1], v["voice_off"]), 3)}
                        for x in spoken if x[0] < v["voice_off"] - 1e-3 and x[1] > v["voice_on"] + 1e-3]
        for o in v["overlap"]:
            notes.append(f"OVERLAP: {s['id']}'s verse ({va['file']}) sings over {o['line']}'s narration "
                         f"{o['from']:.2f}-{o['to']:.2f}s ({o['to'] - o['from']:.2f}s): refit the slot")
        ph = [g for g in segs if g.get("placeholder") and g["shot"] == s["id"]]
        if ph:
            notes.append(f"{s['id']}: the verse is sung in the place of its placeholder line {', '.join(ph[0]['ids'])}")
        out.append(v)
    extra = max([0.0] + [v["end"] - total for v in out])
    if extra > 1e-3:
        notes.append(f"a verse runs {extra:.2f}s past the picture; picture end held")
    return out, (ceil_frames(extra) if extra > 1e-3 else 0.0)


def legacy_segments(edl, shots):
    """The pre-2026-11-23 segmentation: one segment per distinct audio_in, running to the next one."""
    segs, seen = [], []
    for i, s in enumerate(shots):
        a = s.get("audio_in")
        if a is None or a in seen:
            continue
        seen.append(a)
        segs.append({"a0": float(a), "shot": s["id"], "shots": [i], "ids": s.get("narration_ids") or []})
    for k, g in enumerate(segs):
        if k + 1 < len(segs):
            g["a1"] = segs[k + 1]["a0"]
        else:
            last = shots[g["shots"][0]]
            g["a1"] = float(last["audio_in"]) + float(last["duration_s"])
        g["end"], g["need"], g["pre"] = g["a1"], g["a1"] - g["a0"], 0.0
    return segs


def timed_segments(shots, timing, nar, pause_cap, notes):
    """Lines from narration_ids + the timing file (see the module docstring)."""
    T = {x["id"]: x for x in timing}
    order = sorted(timing, key=lambda x: x["start"])
    segs, prev_narrated = [], None
    for i, s in enumerate(shots):
        ids = s.get("narration_ids") or []
        if not ids:
            continue
        s0, s1 = float(T[ids[0]]["start"]), float(T[ids[-1]]["end"])
        ain = s.get("audio_in")
        cur = segs[-1] if segs else None
        if cur and s0 < cur["end"] - 1e-3:                       # continues the line before it
            line_end = max(cur["end"], s1)
            split = None
            if (ain is not None and text_of(s) != text_of(prev_narrated)
                    and cur["a0"] + 0.2 < float(ain) < line_end - 0.2):
                split = pause_near(nar, float(ain))
                if split is None or split <= cur["a0"] + 0.2:
                    notes.append(f"{s['id']}: audio_in {ain} is not near a pause of its line; the line plays on unbroken")
                    split = None
                elif abs(split - float(ain)) > 0.02:
                    notes.append(f"{s['id']}: phrase split at audio_in {ain} snapped to the pause at {split:.2f}")
            if split is not None:
                cur["end"], cur["split_next"] = split, True
                segs.append({"a0": split, "end": line_end, "shot": s["id"], "shots": [i], "ids": list(ids), "piece": True})
            else:
                cur["end"] = line_end
                cur["shots"].append(i)
                cur["ids"] += [x for x in ids if x not in cur["ids"]]
                if ain is not None and not (cur["a0"] - 0.05 <= float(ain) <= line_end):
                    notes.append(f"{s['id']}: audio_in {ain} lies outside its line {ids[0]} ({s0:.2f}-{s1:.2f}); "
                                 f"ignored (continues {cur['shot']})")
        else:                                                     # a new line
            if cur:
                orphans = [x for x in order if cur["end"] - 1e-3 <= x["start"] < s0 - 1e-3]
                if orphans:
                    cur["end"] = max(cur["end"], max(float(x["end"]) for x in orphans))
                    notes.append(f"{', '.join(x['id'] for x in orphans)}: carried by no shot in this cut; kept in the "
                                 f"narration after {cur['shot']}'s line")
            if ain is not None and abs(float(ain) - s0) > 0.05:
                notes.append(f"{s['id']}: audio_in {ain} is not where its line {ids[0]} starts in the recording "
                             f"({s0:.2f}, {s0 - float(ain):+.2f}s); using the timing file")
            segs.append({"a0": s0, "end": s1, "shot": s["id"], "shots": [i], "ids": list(ids)})
        prev_narrated = s
    for g in segs:
        if all(T[x].get("placeholder") for x in g["ids"]):
            g["placeholder"] = True
            notes.append(f"{g['shot']}: its line {', '.join(g['ids'])} is a placeholder in the timing file (not spoken in "
                         f"the recording): silent for {g['end'] - g['a0']:.2f}s")
    for k, g in enumerate(segs):
        if g.get("split_next"):
            g["pause"] = 0.0
        else:
            nxt = next((x for x in order if x["start"] >= g["end"] - 1e-3), None)
            g["pause"] = min(float(nxt["start"]) - g["end"], pause_cap) if nxt else pause_cap
        g["need"] = g["end"] - g["a0"] + g["pause"]
        g["a1"] = g["a0"] + g["need"]
        g["pre"] = min(PRE, g["a0"])
    return segs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("prefix")
    ap.add_argument("version")
    ap.add_argument("--no-fit", action="store_true", help="keep planned slots; stagger late lines instead")
    ap.add_argument("--pause-cap", type=float, default=1.0, help="max narrator's pause a line keeps after it (s)")
    ap.add_argument("--legacy", action="store_true", help="the pre-2026-11-23 audio_in behaviour")
    ap.add_argument("--max-stretch", type=float, default=1.25, help="max retime of a take to fill its slot (1.25 = 80%% speed)")
    ap.add_argument("--hold-push", type=float, default=0.0, help="eased push-in over a living hold (e.g. 0.02); default none")
    ap.add_argument("--frozen-holds", action="store_true", help="old fill: hold the last frame as is (no retime, no boil)")
    ap.add_argument("--dry-run", action="store_true", help="print the plan; render nothing")
    ap.add_argument("--use", action="append", default=[], metavar="SHOT=PATH",
                    help="review preview only: use this source (film-relative) for SHOT instead of motion.approved/select; "
                         "reported in the notes and the EDL (kind ...-override). Repeatable. Default: none")
    ap.add_argument("--sfx", nargs="?", const="", default=None, metavar="PLAN",
                    help="after building, lay the natural sound plan under the cut with tools/sfx_layer.py as the next "
                         "version (optional plan path; default audio/sfx/sfx-plan.yaml). Default: off")
    a = ap.parse_args()
    if a.max_stretch < 1.0:
        sys.exit("--max-stretch must be >= 1.0")
    slug, prefix, ver = a.film, a.prefix, a.version
    film = ROOT / "films" / slug
    data = yaml.safe_load((film / "shots.yaml").read_text())
    shots = [s for s in data["shots"] if s["id"].startswith(prefix) and s.get("status") != "omitted"]
    out = film / "cut" / f"{prefix}-{ver}.mp4"
    if out.exists() and not a.dry_run:
        sys.exit(f"refusing to overwrite {out}")
    nar = film / data["narration"]
    notes = []

    # picture plan
    edl = []
    for s in shots:
        L = frames(s["duration_s"] + (s.get("breath_s") or 0))
        m = s.get("motion") or {}
        src = m.get("approved") or m.get("select")
        kind = "take"
        ov = dict(u.split("=", 1) for u in a.use).get(s["id"])
        if ov:
            if not (film / ov).exists():
                sys.exit(f"--use {s['id']}={ov}: file not found")
            notes.append(f"{s['id']}: PREVIEW override {ov} (instead of {src or 'none'}; not approved)")
            src, kind = ov, ("still-move" if STILL_MOVE.search(ov) else "take")
        if not src:
            moves = sorted((film / "renders" / s["id"]).glob(f"{s['id']}-still-move-*.mp4"), key=lambda p: p.stat().st_mtime)
            if moves:
                src, kind = str(moves[-1].relative_to(film)), "still-move"
            else:
                src, kind = (s.get("keyframe") or {}).get("approved"), "keyframe-hold"
                notes.append(f"{s['id']}: no take or still move yet; keyframe held")
        sd = dur(film / src) if kind != "keyframe-hold" else None
        edl.append({"id": s["id"], "src": src, "kind": kind, "src_len": sd, "planned_len": L, "len": L, "ext": 0.0,
                    "audio_in": s.get("audio_in"), "narration_ids": s.get("narration_ids") or []})

    # narration segments
    mode = "legacy" if a.legacy else "timed"
    timing = None
    if mode == "timed":
        tp = data.get("narration_timing")
        why = None
        if not tp or not (film / tp).exists():
            why = "no narration_timing file in the shots.yaml header"
        else:
            timing = json.loads((film / tp).read_text())
            known = {x["id"] for x in timing}
            bad = [s["id"] for s in shots if s.get("audio_in") is not None and
                   not (s.get("narration_ids") and all(x in known for x in s["narration_ids"]))]
            if bad:
                why = f"narrated shots without usable narration_ids: {', '.join(bad)}"
        if why:
            notes.append(f"legacy audio_in narration used: {why}")
            mode = "legacy"
    segs = (legacy_segments(edl, shots) if mode == "legacy"
            else timed_segments(shots, timing, nar, a.pause_cap, notes))
    fit = mode == "timed" and not a.no_fit
    on_rec = voiced(decode_audio(nar))
    for g in segs:              # sync check: does the voice start where the line starts in the recording?
        if mode != "timed" or g.get("placeholder") or g.get("piece"):
            continue
        o = speech_onset(on_rec, g["a0"])
        g["onset_rec"] = o
        if o is None or o - g["a0"] > ONSET_TOL:
            late = "no speech within 3 s" if o is None else f"+{o - g['a0']:.2f}s"
            notes.append(f"{g['shot']}: its line {g['ids'][0]} starts at {g['a0']:.2f} in the timing file but the voice "
                         f"starts at {o if o is not None else '-'} ({late}): the picture leads the voice; fix the timing "
                         f"file (tools/narration_onsets.py write, a new version)")

    # picture waits for narration: lengthen the last shot of a line that is longer than its shots
    if fit:
        for g in segs:
            first, last = g["shots"][0], g["shots"][-1]
            own = sum(e["len"] for e in edl[first:last + 1])
            if own + 1e-6 < g["need"]:
                ext = ceil_frames(g["need"] - own)
                edl[last]["len"] = round(edl[last]["len"] + ext, 6)
                edl[last]["ext"] = round(edl[last]["ext"] + ext, 6)
    t = 0.0
    for e in edl:
        e["start"] = round(t, 4)
        t += e["len"]
    total = t

    # placement: a line starts on its first shot's first frame, never before the line before it has finished
    cursor = 0.0
    for g in segs:
        g["pic"] = edl[g["shots"][0]]["start"]
        g["at"] = round(max(g["pic"], cursor), 4)
        g["pre"] = min(g["pre"], g["at"])          # no pre-roll before the cut's first frame
        if g["at"] > g["pic"] + 1e-3:
            notes.append(f"narration for {g['shot']} staggered +{g['at'] - g['pic']:.2f}s (never sped up)")
        cursor = g["at"] + g["need"]
    if segs and cursor > total + 1e-3:
        add = frames(cursor - total) if mode == "legacy" else ceil_frames(cursor - total)
        notes.append(f"narration runs {cursor - total:.2f}s past the picture; picture end held")
        edl[-1]["len"] += add
        edl[-1]["ext"] = round(edl[-1]["ext"] + add, 6)
        total = cursor if mode == "legacy" else total + add

    # sung verses (verse_audio): placed at their shot's start + at; the picture end waits for a verse that runs past it
    verses, hold = plan_verses(film, shots, edl, segs, total, notes)
    if hold:
        edl[-1]["len"] += hold
        edl[-1]["ext"] = round(edl[-1]["ext"] + hold, 6)
        total += hold

    with tempfile.TemporaryDirectory() as tdir:
        td = Path(tdir)
        # how each slot longer than its source is filled (longer still move / retime / living hold)
        for e in edl:
            src_before = e["src_len"]
            f = plan_fill(film, e, a, td, notes)
            if f:
                e["fill"] = f
                e["src_len_before_fill"] = src_before

        # reports: lengthened slots, fills, long tails, sync table
        for e in edl:
            if e["ext"] > 1e-6:
                if e["kind"] == "keyframe-hold":
                    how = "keyframe held longer" + (" as a living drawing" if e.get("fill") else "")
                else:
                    sl = e.get("src_len_before_fill", e["src_len"])
                    more = max(0.0, min(sl, e["len"]) - e["planned_len"])
                    rest = fill_text(e)
                    how = f"{more:.2f}s more of its own frames" + (f"; {rest}" if rest else "")
                notes.append(f"{e['id']}: slot {e['planned_len']:.2f} -> {e['len']:.2f}s (+{e['ext']:.2f}s so its line "
                             f"fits; {how})")
            elif e["src_len"] is not None and e.get("src_len_before_fill", e["src_len"]) + 1e-3 < e["len"]:
                sl = e.get("src_len_before_fill", e["src_len"])
                notes.append(f"{e['id']}: source {sl:.2f}s shorter than slot {e['len']:.2f}s; {fill_text(e)}")
            f = e.get("fill")
            if f and f.get("hold", 0) > 1e-3 and f["how"] != "living hold":
                sl = e["src_len"]
                notes.append(f"{e['id']}: wants a longer take: {e['len'] / a.max_stretch:.1f}s (retimed x{a.max_stretch:.2f}) "
                             f"or {e['len']:.1f}s at natural speed would remove the {f['hold']:.2f}s living hold "
                             f"(take now {sl:.2f}s)")
        if mode == "timed":
            for g in segs:
                last = edl[g["shots"][-1]]
                tail = last["start"] + last["len"] - (g["at"] + g["end"] - g["a0"])
                if tail >= LONG_TAIL and not g.get("split_next"):
                    end_at = last["start"] + last["len"]
                    sung = [v for v in verses if v["voice_on"] < end_at and v["voice_off"] > end_at - tail]
                    notes.append(f"{last['id']}: picture runs on {tail:.2f}s after its line ends"
                                 + "".join(f" (the sung verse on {v['shot']} plays {v['voice_on']:.2f}-{v['voice_off']:.2f}s)"
                                           for v in sung))
        sync, where = [], {}
        for g in segs:
            for j, i in enumerate(g["shots"]):
                where[i] = (g, j)
        for i, e in enumerate(edl):
            row = {"shot": e["id"], "slot_start": e["start"], "len": round(e["len"], 4), "ids": e["narration_ids"],
                   "line_start": None, "offset": None}
            if i not in where:
                row["silent"] = True
            elif where[i][1] == 0:
                g = where[i][0]
                row.update({"line_start": g["at"], "offset": round(g["at"] - e["start"], 3), "a0": round(g["a0"], 3),
                            "piece": bool(g.get("piece"))})
            else:
                row["continues"] = where[i][0]["shot"]
            sync.append(row)
        for g in segs:
            g["shots"] = [edl[i]["id"] for i in g["shots"]]

        lengthened = sum(e["ext"] for e in edl)
        print(f"{out.name}: {len(edl)} shots, {total:.2f}s (planned {sum(e['planned_len'] for e in edl):.2f}s, "
              f"lengthened {lengthened:.2f}s), narration mode {mode}{'' if fit or mode == 'legacy' else ' (no fit)'}, "
              f"fill {'frozen holds' if a.frozen_holds else f'retime <= x{a.max_stretch:.2f} + living holds'}")
        print(f"{'shot':9}{'slot':>8}{'len':>7}{'ext':>7}  {'line':>8}{'off':>7}  {'fill':24}ids")
        for r, e in zip(sync, edl):
            ln = (f"{r['line_start']:8.2f}{r['offset']:+7.2f}" if r["line_start"] is not None
                  else f"{'(silent)' if r.get('silent') else '(cont.)':>15}")
            f = e.get("fill")
            fl = ("" if not f else f"x{f['stretch']:.2f}" + (f" +{f['hold']:.2f}s alive" if f["hold"] > 1e-3 else "")
                  if f["how"].startswith("retime") else ("longer move" if f["how"] == "longer still move" else "living hold"))
            print(f"{r['shot']:9}{r['slot_start']:8.2f}{r['len']:7.2f}{e['ext']:+7.2f}  {ln}  {fl:24}{','.join(r['ids'])}")
        for n in notes:
            print(" -", n)
        if verses:
            print(f"sung verses (unity gain, never ducked; lead-in = after the previous spoken line, tail = before the next):")
            print(f"{'shot':9}{'start':>8}{'len':>7}{'voice':>15}{'lead':>7}{'tail':>7}  overlap  file")
            for v in verses:
                ld = f"{v['lead_in']:7.2f}" if v["lead_in"] is not None else f"{'-':>7}"
                tl = f"{v['tail']:7.2f}" if v["tail"] is not None else f"{'-':>7}"
                ov = f"{sum(o['to'] - o['from'] for o in v['overlap']):.2f}s" if v["overlap"] else "none"
                print(f"{v['shot']:9}{v['start']:8.2f}{v['len']:7.2f}{v['voice_on']:8.2f}-{v['voice_off']:6.2f}{ld}{tl}  "
                      f"{ov:7}  {v['file']}")
        if a.dry_run:
            return

        # 1) each shot conformed to its slot (one ffmpeg per shot), 2) narration bed, 3) concat + mux
        out.parent.mkdir(exist_ok=True)
        parts = []
        for i, e in enumerate(edl):
            if e.get("fill") and e["fill"]["how"] != "longer still move":
                p = render_fill(film, e, td)
                inp = ["-i", str(p)]
            else:
                p = film / e["src"]
                inp = (["-loop", "1", "-t", f"{e['len']:.3f}", "-i", str(p)] if e["kind"] == "keyframe-hold" else ["-i", str(p)])
            q = td / f"p{i:03d}.mp4"
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,"
                  f"tpad=stop_mode=clone:stop_duration={e['len'] + 1:.2f},trim=duration={e['len']:.4f},setpts=PTS-STARTPTS")
            subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-an", "-vf", vf, "-frames:v", str(round(e["len"] * FPS)),
                            "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(q)], check=True)
            parts.append(q)
        lst = td / "list.txt"
        lst.write_text("".join(f"file '{q}'\n" for q in parts))
        pic = td / "pic.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(pic)], check=True)
        segfiles = []
        for k, g in enumerate(segs):
            sf = td / f"n{k:03d}.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{g['a0'] - g['pre']:.3f}", "-to", f"{g['a1']:.3f}",
                            "-i", str(nar), "-ar", "48000", "-ac", "2", str(sf)], check=True)
            segfiles.append(sf)
        args = ["ffmpeg", "-v", "error", "-y"]
        for sf in segfiles:
            args += ["-i", str(sf)]
        fl = []
        for k, g in enumerate(segs):
            ms = int(round(max(0.0, g["at"] - g["pre"]) * 1000))
            fl.append(f"[{k}:a]adelay={ms}|{ms}[n{k}]")
        fl.append("".join(f"[n{k}]" for k in range(len(segs))) + f"amix=inputs={len(segs)}:normalize=0,apad,atrim=0:{total:.3f}[aout]")
        bed = td / "nar.wav"
        subprocess.run(args + ["-filter_complex", ";".join(fl), "-map", "[aout]", str(bed)], check=True)
        # measured sync: the voice's onset in the output vs its shot's first frame; long silences inside a line
        on_out = voiced(decode_audio(bed))
        print(f"measured in the output audio (onset: first sustained frame above -35 dBFS):")
        print(f"{'shot':9}{'frame':>9}{'onset':>9}{'err':>8}  ids")
        for g in segs:
            if g.get("placeholder"):
                print(f"{g['shot']:9}{g['pic']:9.2f}{'(placeholder: silent)':>26}")
                continue
            o = speech_onset(on_out, g["at"], back=0.03)
            g["onset_out"] = o
            g["sync_err"] = None if o is None else round(o - g["pic"], 3)
            sp_end = g["at"] + (g["end"] - g["a0"])
            g["gaps_out"] = quiet_runs(on_out, (o if o is not None else g["at"]) + 0.01, sp_end - 0.01, GAP_REPORT)
            print(f"{g['shot']:9}{g['pic']:9.2f}{o if o is not None else float('nan'):9.2f}"
                  f"{g['sync_err'] if g['sync_err'] is not None else float('nan'):+8.2f}  {','.join(g['ids'])}"
                  + (f"  silence inside: {g['gaps_out']}" if g["gaps_out"] else ""))
            late = []
            if o is None or abs(o - g["pic"]) > 0.1:
                err = "no voice found" if o is None else f"voice starts {o - g['pic']:+.2f}s from its first frame"
                late.append(f"measured: {g['shot']}: {err}")
            for x, y in g["gaps_out"]:
                late.append(f"measured: {y - x:.2f}s of silence inside {g['shot']}'s line ({x:.2f}-{y:.2f})")
            for n in late:
                print(" -", n)
            notes += late
        audio = bed
        if verses:          # the sung verses on top of the narration bed, unity gain, converted like the narration
            audio = td / "mix.wav"
            vin, fv = [], []
            for k, v in enumerate(verses):
                vw = td / f"v{k:03d}.wav"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(film / v["file"]), "-ar", "48000", "-ac", "2",
                                str(vw)], check=True)
                vin += ["-i", str(vw)]
                ms = int(round(v["start"] * 1000))
                fv.append(f"[{k + 1}:a]adelay={ms}|{ms}[v{k}]")
            fv.append("[0:a]" + "".join(f"[v{k}]" for k in range(len(verses)))
                      + f"amix=inputs={len(verses) + 1}:normalize=0:duration=first[aout]")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bed)] + vin
                           + ["-filter_complex", ";".join(fv), "-map", "[aout]", str(audio)], check=True)
            on_mix = voiced(decode_audio(audio))
            full = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-f", "f32le", "-"],
                                                capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
            pk = float(np.abs(full).max())
            clipped = int((np.abs(full) >= 0.999).sum())
            print("measured sung verses (onset/end in the mix; narration voiced inside the verse, on the narration bed):")
            print(f"{'shot':9}{'planned':>9}{'onset':>8}{'err':>7}{'end':>8}{'err':>7}{'nar.in':>8}{'peak':>8}")
            for v in verses:
                o = speech_onset(on_mix, v["voice_on"], back=0.1)
                e = voice_end(on_mix, v["voice_on"], v["end"] + 0.02)
                i0, i1 = int(v["voice_on"] / 0.005), int(v["voice_off"] / 0.005)
                inside = round(float(on_out[i0:i1].sum()) * 0.005, 3)
                w = full[int(v["start"] * 48000):int(v["end"] * 48000)]
                wpk = round(20 * math.log10(max(float(np.abs(w).max()), 1e-9)), 2) if len(w) else None
                v["measured"] = {"onset": o, "onset_err": None if o is None else round(o - v["voice_on"], 3),
                                 "voice_end": e, "end_err": None if e is None else round(e - v["voice_off"], 3),
                                 "narration_inside_s": inside, "peak_dbfs": wpk}
                print(f"{v['shot']:9}{v['voice_on']:9.2f}{o if o is not None else float('nan'):8.2f}"
                      f"{v['measured']['onset_err'] if o is not None else float('nan'):+7.2f}"
                      f"{e if e is not None else float('nan'):8.2f}{v['measured']['end_err'] if e is not None else float('nan'):+7.2f}"
                      f"{inside:8.2f}{wpk if wpk is not None else float('nan'):8.2f}")
                if o is None or abs(o - v["voice_on"]) > 0.05:
                    notes.append(f"measured: {v['shot']}'s verse starts at {o} in the mix, planned {v['voice_on']:.2f}")
                if inside > 0:
                    notes.append(f"measured: {inside:.2f}s of narration voiced inside {v['shot']}'s verse (overlap)")
            notes.append(f"measured: mix sample peak {20 * math.log10(max(pk, 1e-9)):.2f} dBFS, {clipped} samples at full "
                         f"scale")
            print(f" - mix sample peak {20 * math.log10(max(pk, 1e-9)):.2f} dBFS, {clipped} samples at full scale")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pic), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                        "-shortest", str(out)], check=True)
    rev = out.with_name(f"{prefix}-{ver}-review.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "24",
                    "-c:a", "aac", "-b:a", "160k", str(rev)], check=True)
    (out.with_name(f"{prefix}-{ver}-edl.json")).write_text(json.dumps(
        {"mode": mode, "fit": fit, "pause_cap": a.pause_cap if mode == "timed" else None,
         "fill": None if a.frozen_holds else {"max_stretch": a.max_stretch, "hold_push": a.hold_push, "look": LOOK},
         "shots": edl, "narration": segs, "sync": sync, **({"verses": verses} if verses else {}), "total": total,
         "notes": notes}, indent=1, ensure_ascii=False))
    print(f"{out} ({total:.2f}s, {len(edl)} shots)")
    if a.sfx is not None:                     # opt-in: natural sound as the next version (tools/sfx_layer.py)
        subprocess.run([sys.executable, str(ROOT / "tools/sfx_layer.py"), slug, f"{prefix}-{ver}"]
                       + (["--plan", a.sfx] if a.sfx else []), check=True)


if __name__ == "__main__":
    main()
