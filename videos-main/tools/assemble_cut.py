#!/usr/bin/env python3
"""Assemble a versioned cut of a film from shots.yaml: picture, verse audio, temporary captions.

Picture (shots.yaml order): each shot uses `motion.select` when set (a free fix of the approved take: patched,
re-graded) or else `motion.approved`; if motion is not approved yet, its approved keyframe held as a still (animatic). Each shot is conformed to round(duration_s * fps) frames, with the timing rules
of tools/review_reel.py:
  - `motion.trim: [in, out]` (seconds) -> that source range (frames round(in*fps) .. round(out*fps));
  - else a take more than 2x longer than the shot (the 1.3 s eye close-ups from 4 s takes) -> sped up to fit,
    first source frame to last source frame (frames picked evenly, no blending);
  - else `motion.fit: slow` and a take shorter than the shot -> slowed by N/T to fill it, frame-blended (verse shots
    re-timed to a longer recording, cut v007); over 15% is reported;
  - else trimmed from the start.
  A source shorter than the shot holds its last frame (tpad clone); every such shot is reported.
Hard cuts only. All shots go through ONE ffmpeg filtergraph into ONE H.264 encode (no intermediate generations),
after a dry pass that checks each shot's conformed frame count.

Audio: each verse's cleaned stem (audio/stems/<v>-clean.wav, made by tools/clean_verse.py) is placed so that the
recording time `audio_in` of the verse's first shot lands on that shot's first frame, and plays continuously.
The report gives the drift of every verse cut (picture cut vs. the shot's `audio_in`) and whether it falls in a
sung pause. Each stem's room-tone tail fades out over up to TAIL_FADE_S (never into the last sung phrase), so a verse
does not end by cutting hard to digital silence (blind critic, cut v001). Without --bed: silence everywhere else
(v001-v003). With --bed: a sound bed rendered by tools/mix_sound.py from audio/sound-design-v*.yaml (ambience,
effects, music, a tanpura drone, already ducked under the verses) is mixed under the verses, and --master-db sets the
gain of the final mix (v004 on).

Captions (temporary): narration and spoken dialogue are not voiced yet, so they are burnt in as clearly marked
placeholders over their shots ("Narration continues from <id>" in a later shot's action extends the span).
Verses get the English subtitles in audio/verse-subtitles.yaml, whose text must join back into the script.md
"SUBTITLE (English):" line word for word; a verse without them gets a "[V1 sung - subtitles pending]" caption.
A title card named in an action ("Title card fades in over the image: '...'") gets a placeholder card.
--fade-out N fades the last N seconds of picture (captions included) to black and the mix to silence.

Picture finish: a light deband (gradfun) and fine temporal grain before the captions, against posterised darks
(blind critic, cut v001).

Outputs (refuses to overwrite): cut/<ver>.mp4 (H.264 CRF 15 + AAC 256k 48 kHz stereo), cut/<ver>-review.mp4
(960x540, two-pass, under 30 MB), cut/<ver>-edl.json, cut/<ver>.srt, cut/<ver>-captions.ass.

Usage: tools/assemble_cut.py <film-slug> <version, e.g. v001> [--check-only] [--bed bed.wav --master-db 1.0]
       [--verse-subs audio/verse-subtitles-v2.yaml]   (stems + cues; default audio/verse-subtitles.yaml = take1)
"""
import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"     # has libass; the ffmpeg on PATH may not
FP = "ffprobe"
W, H, SR = 1280, 720, 48000
PLAY_W, PLAY_H = 1280, 720                          # caption layout space (libass scales it to the picture size)
REVIEW_MAX_BYTES = 28_000_000                        # under 30 MB with margin
TAIL_FADE_S = 1.2                                    # verse room-tone tail fade-out (seconds, at most)
FINISH = "gradfun=strength=1.2:radius=16,noise=c0s=3:c0f=t+u"   # deband + fine grain, before captions
SPEAKER = {"poigai-alvar": "Poigai Alvar", "bhoothathalvar": "Bhoothathalvar", "peyalvar": "Peyalvar"}


# --------------------------------------------------------------------------- helpers
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"command failed: {' '.join(map(str, cmd))[:400]}\n{r.stderr[-3000:]}")
    return r


def probe(p: Path) -> dict:
    j = json.loads(run([FP, "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(p)]).stdout)["streams"][0]
    num, den = map(int, j["r_frame_rate"].split("/"))
    return {"w": j["width"], "h": j["height"], "fps": num / den, "frames": int(j["nb_read_frames"])}


def count_frames(args: list, graph: str) -> int:
    out = run([FF, "-v", "error", *args, "-filter_complex", graph, "-map", "[v]", "-f", "framecrc", "-"]).stdout
    return sum(1 for ln in out.splitlines() if ln and not ln.startswith("#"))


def tc(frame: int, fps: int) -> str:
    s, f = divmod(frame, fps)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{f:02d}"


def ass_t(t: float) -> str:
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def srt_t(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def split_long(text: str, limit: int = 150) -> list:
    """Split a caption that would not fit on two lines in two, at its own punctuation nearest the middle
    (sentence > colon > semicolon > comma). Shorter lines stay one cue, readable for the whole span."""
    if len(text) <= limit:
        return [text]
    for sep in (". ", ": ", "; ", ", "):
        cands = [m.end() for m in re.finditer(re.escape(sep), text) if 0.3 <= m.end() / len(text) <= 0.75]
        if cands:
            k = min(cands, key=lambda c: abs(c - len(text) / 2))
            return [text[:k].strip(), text[k:].strip()]
    return [text]


def script_subtitle(script: str, scene: int) -> str | None:
    m = re.search(rf"^### Scene {scene}:.*?(?=^### |\Z)", script, re.S | re.M)
    if not m:
        return None
    s = re.search(r"^SUBTITLE \(English\):\s*(.+)$", m.group(0), re.M)
    return s.group(1).strip() if s else None


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("version")
    ap.add_argument("--check-only", action="store_true", help="conform, check and report; encode nothing")
    ap.add_argument("--captions-to", type=Path, help="with --check-only: write the .ass/.srt here to preview them")
    ap.add_argument("--bed", type=Path, help="sound bed WAV (48 kHz, made by tools/mix_sound.py for this timing) mixed under the verses")
    ap.add_argument("--master-db", type=float, default=0.0, help="gain on the final mix (verses + bed), dB")
    ap.add_argument("--verse-subs", type=Path, default=Path("audio/verse-subtitles.yaml"),
                    help="verse stems + English cues, relative to the film (default: take1 file; v007 on: audio/verse-subtitles-v2.yaml)")
    ap.add_argument("--subs-srt", type=Path, help="burn THIS subtitle file instead of the generated captions (e.g. a Telugu "
                    "version from tools/voice_track.py render); written as the cut's .srt too")
    ap.add_argument("--no-captions", action="store_true", help="clean picture: burn no captions, subtitles or title text "
                    "(director 2026-11-21: a version without subtitles or Telugu script on the video)")
    ap.add_argument("--subs-font", default="Helvetica Neue", help="font for --subs-srt (e.g. 'Kohinoor Telugu')")
    ap.add_argument("--fade-out", type=float, default=0.0,
                    help="fade picture (with captions) to black and the mix to silence over the last N seconds (v009 on: 1.5)")
    ap.add_argument("--size", default="1280x720", help="picture size WxH (1920x1080 for the 1080p master; captions scale with it)")
    ap.add_argument("--map", type=Path, help="JSON {shot_id: take path relative to the film} replacing each shot's selected "
                    "take (e.g. the 1080p versions); trims, fits and timing stay those of shots.yaml")
    a = ap.parse_args()
    global W, H
    W, H = (int(v) for v in a.size.split("x"))
    take_map = json.loads(a.map.read_text()) if a.map else {}
    film = ROOT / "films" / a.film
    data = yaml.safe_load((film / "shots.yaml").read_text())
    # status "omitted": the director removed the shot from the film (files kept); it is left out of every cut
    data["shots"] = [s for s in data["shots"] if s.get("status") != "omitted"]
    fps = int(data.get("fps", 24))
    spf = SR // fps                                     # audio samples per frame (2000 at 24 fps)
    cut = film / "cut"
    ver = a.version
    outs = {k: cut / n for k, n in [("mp4", f"{ver}.mp4"), ("review", f"{ver}-review.mp4"), ("edl", f"{ver}-edl.json"),
                                    ("srt", f"{ver}.srt"), ("ass", f"{ver}-captions.ass")]}
    if not a.check_only:
        for p in outs.values():
            if p.exists():
                sys.exit(f"refusing to overwrite {p}")
        cut.mkdir(parents=True, exist_ok=True)

    # ---------------------------------------------------------------- picture: conform every shot
    shots, rec, problems = [], 0, []
    for s in data["shots"]:
        sid, D = s["id"], float(s["duration_s"])
        N = int(math.floor(D * fps + 0.5))
        m = s.get("motion") or {}
        e = {"id": sid, "duration_s": D, "frames": N, "status": s.get("status")}
        if m.get("approved") or m.get("select"):
            rel = take_map.get(sid) or m.get("select") or m["approved"]
            if not m.get("approved"):   # a new shot's first take, in the cut for review before the director approves it
                problems.append(f"{sid}: take not approved yet (motion.select {Path(rel).name}); in this cut for review")
            src = film / rel
            pr = probe(src)
            T = pr["frames"]
            e.update(source=rel, kind="take", source_frames=T)
            pre = "" if pr["fps"] == fps else f"fps={fps},"
            if pre:
                problems.append(f"{sid}: source is {pr['fps']} fps, resampled to {fps}")
            trim = m.get("trim")
            if m.get("fit") == "slow" and T < N and not trim:
                # slow the take to fill the shot (verse shots re-timed to a longer recording): stretch time by N/T and
                # resample to fps with frame BLENDING (ffmpeg framerate), so motion stays continuous; exactly N frames
                k = N / T
                ch = (f"{pre}setpts={k:.6f}*PTS,framerate=fps={fps}:interp_start=0:interp_end=255:scene=100,"
                      f"tpad=stop_mode=clone:stop=4,trim=end_frame={N}")
                use = N
                e.update(method=f"slowed x{k:.3f} to fit (frame-blended)", src_in=0, src_out=T, speed=round(1 / k, 4))
                if k > 1.15:
                    problems.append(f"{sid}: take slowed x{k:.3f} to fit (over 15%)")
            elif trim:
                sf, ef = round(trim[0] * fps), min(round(trim[1] * fps), T)
                use = min(N, ef - sf)
                ch = f"{pre}trim=start_frame={sf}:end_frame={sf + use}"
                e.update(method=f"trim range {trim[0]}-{trim[1]} s", src_in=sf, src_out=sf + use, speed=1.0)
            elif T > 2 * N:
                idx = [round(k * (T - 1) / (N - 1)) for k in range(N)]
                ch = f"{pre}select='" + "+".join(f"eq(n,{i})" for i in idx) + "'"
                use = N
                e.update(method="speed-up to fit (first to last frame)", src_in=0, src_out=T,
                         speed=round((T - 1) / (N - 1), 4), src_frames_used=idx)
            else:
                use = min(N, T)
                ch = f"{pre}trim=end_frame={use}"
                e.update(method="head trim" if T > N else "full take", src_in=0, src_out=use, speed=1.0)
            pad = N - use
            inargs = ["-threads", "2", "-i", str(src)]
        else:
            key = (s.get("keyframe") or {}).get("approved")
            if not key:
                sys.exit(f"{sid}: neither an approved take nor an approved keyframe")
            src = film / key
            e.update(source=key, kind="still (animatic)", source_frames=None, method="keyframe held",
                     src_in=0, src_out=0, speed=0.0)
            ch, pad = f"trim=end_frame={N}", 0
            inargs = ["-loop", "1", "-framerate", str(fps), "-t", f"{N / fps + 1:.3f}", "-i", str(src)]
        if pad:
            ch += f",tpad=stop_mode=clone:stop={pad}"
            problems.append(f"{sid}: source gives {N - pad} frames for a {N}-frame shot; last frame held {pad} frame(s)")
        ch += (f",scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2"
               f",setsar=1,format=yuv420p,setpts=N/{fps}/TB")
        e.update(pad_frames=pad, rec_in=rec, rec_out=rec + N, rec_in_tc=tc(rec, fps), rec_out_tc=tc(rec + N, fps))
        shots.append((e, inargs, ch, s))
        rec += N
    total = rec

    print(f"# dry pass: checking {len(shots)} conformed shots", file=sys.stderr)
    for e, inargs, ch, _ in shots:
        got = count_frames(inargs, f"[0:v]{ch}[v]")
        e["checked_frames"] = got
        if got != e["frames"]:
            sys.exit(f"{e['id']}: conformed to {got} frames, expected {e['frames']}")
    want = sum(e["frames"] for e, *_ in shots)
    assert want == total

    # ---------------------------------------------------------------- verse audio placement
    vsubs = {}
    vs_path = a.verse_subs if a.verse_subs.is_absolute() else film / a.verse_subs
    if vs_path.exists():
        vsubs = yaml.safe_load(vs_path.read_text()) or {}
    script = (film / "script.md").read_text() if (film / "script.md").exists() else ""
    verses = {}
    for e, _, _, s in shots:
        for d in s.get("dialogue") or []:
            if d.get("verse"):
                verses.setdefault(d["verse"], []).append((e, d))
    vrep = []
    for v, items in verses.items():
        stem = film / (vsubs.get(v, {}).get("stem") or f"audio/stems/{v.lower()}-clean.wav")
        side = stem.with_suffix(".json")
        if not stem.exists():
            sys.exit(f"{v}: missing stem {stem} (make it with tools/clean_verse.py)")
        meta = json.loads(side.read_text()) if side.exists() else {}
        nsamp = int(run([FP, "-v", "error", "-count_packets", "-show_entries", "stream=duration_ts", "-of", "csv=p=0",
                         str(stem)]).stdout.strip().split(",")[0])
        first_e, first_d = items[0]
        offset = first_e["rec_in"] / fps - float(first_d["audio_in"])
        phrases = meta.get("sung_phrases_s", [])
        cuts = []
        for k, (e, d) in enumerate(items):
            if k and items[k - 1][0]["rec_out"] != e["rec_in"]:
                problems.append(f"{v}: verse shots not contiguous at {e['id']}")
            t = e["rec_in"] / fps - offset               # recording time on this shot's first frame
            in_phrase = any(p0 < t < p1 for p0, p1 in phrases)
            cuts.append({"shot": e["id"], "rec_in": e["rec_in"], "audio_in_planned": d["audio_in"],
                         "audio_at_first_frame": round(t, 4), "drift_frames": round((t - d["audio_in"]) * fps, 2),
                         "cut_in_sung_pause": None if k == 0 else not in_phrase})
            if abs(t - d["audio_in"]) * fps > 1.0:
                problems.append(f"{v}/{e['id']}: drift {(t - d['audio_in']) * fps:+.2f} frames")
        last_e, last_d = items[-1]
        t_end = last_e["rec_out"] / fps - offset
        last_sung = max((p1 for p0, p1 in phrases), default=0.0)
        fade = max(0.0, min(TAIL_FADE_S, nsamp / SR - last_sung - 0.15))
        vrep.append({"verse": v, "stem": str(stem.relative_to(film)), "stem_samples": nsamp,
                     "tail_fade_s": round(fade, 3), "tail_fade_start_s": round(nsamp / SR - fade, 4),
                     "last_sung_phrase_end_s": last_sung,
                     "stem_s": round(nsamp / SR, 4), "offset_s": round(offset, 4),
                     "delay_samples": int(round(offset * SR)), "first_shot": first_e["id"], "last_shot": last_e["id"],
                     "span_frames": last_e["rec_out"] - first_e["rec_in"],
                     "end_drift_frames": round((t_end - float(last_d["audio_out"])) * fps, 2),
                     "stem_overhang_frames": round((nsamp / SR - t_end) * fps, 2),
                     "loudness_stem": meta.get("loudness_stem"), "cuts": cuts})
        if int(round(offset * SR)) < 0:
            sys.exit(f"{v}: negative placement")

    # ---------------------------------------------------------------- captions
    cues = []      # (start_s, end_s, style, text_ass, text_srt)
    by_id = {e["id"]: e for e, *_ in shots}
    cont = {}
    for e, _, _, s in shots:
        mm = re.search(r"[Nn]arration continues from (S\d\d-\d{3})", s.get("action") or "")
        if mm:
            cont.setdefault(mm.group(1), []).append(e["id"])
    caption_notes = []
    for e, _, _, s in shots:
        for d in s.get("dialogue") or []:
            if d.get("verse"):
                continue
            t0, t1 = e["rec_in"] / fps, e["rec_out"] / fps
            if d["speaker"] == "narrator":
                tag = "[narration]"
                if e["id"] in cont:
                    t1 = by_id[cont[e["id"]][-1]]["rec_out"] / fps
                    caption_notes.append(f"{e['id']} narration spans {e['id']}..{cont[e['id']][-1]}")
            else:
                name = SPEAKER.get(d["speaker"], d["speaker"])
                tag = f"[{name}{'' if d.get('on_screen', True) else ', off-screen'}]"
            parts = split_long(d["line"], 150 - len(tag) - 1)
            if len(parts) > 1:
                caption_notes.append(f"{e['id']} long line shown as {len(parts)} consecutive captions")
            tot = sum(len(p) for p in parts)
            t = t0
            for p in parts:
                dt = (t1 - t0) * len(p) / tot
                end = t1 if p is parts[-1] else round((t + dt) * fps) / fps
                cues.append((t, end, "Temp", r"{\c&H00A8A8A8&}" + tag + r"{\r} " + p, f"{tag} {p}"))
                t = end
        mm = re.search(r"[Tt]itle card[^:']*:\s*'([^']+)'", s.get("action") or "")
        if mm:
            t0 = e["rec_in"] / fps + min(1.0, (e["rec_out"] - e["rec_in"]) / fps / 4)
            cues.append((t0, e["rec_out"] / fps, "TempTitle",
                         r"{\fad(400,0)}{\c&H00A8A8A8&\fs20}[title card - placeholder]{\r}\N" + mm.group(1),
                         f"[title card - placeholder] {mm.group(1)}"))
    sub_status = {}
    for vr in vrep:
        v = vr["verse"]
        vd = vsubs.get(v) or {}
        vcues = vd.get("cues") or []
        if vcues:
            joined = " ".join(c["text"].strip() for c in vcues)
            ref = script_subtitle(script, int(vd.get("scene", 0)))
            if ref is None or joined != ref:
                sys.exit(f"{v}: subtitle cues do not join into the script.md SUBTITLE line of scene {vd.get('scene')}:\n"
                         f"  cues:   {joined}\n  script: {ref}")
            span_end = (by_id[vr["last_shot"]]["rec_out"]) / fps
            for c in vcues:
                t0 = vr["offset_s"] + float(c["in"])
                t1 = min(vr["offset_s"] + float(c["out"]), span_end)
                cues.append((t0, t1, "Verse", c["text"], c["text"]))
            sub_status[v] = f"{len(vcues)} English subtitle cues (script.md text, verbatim)"
        else:
            t0 = by_id[vr["first_shot"]]["rec_in"] / fps
            t1 = by_id[vr["last_shot"]]["rec_out"] / fps
            txt = f"[{v} sung - subtitles pending]"
            cues.append((t0, t1, "Temp", txt, txt))
            sub_status[v] = "no approved English subtitles: placeholder caption"
    cues.sort(key=lambda c: c[0])
    if a.subs_srt:   # a supplied subtitle file (another language, voiced lines removed) replaces the generated captions
        def _sec(x):
            return int(x[:2]) * 3600 + int(x[3:5]) * 60 + float(x[6:].replace(",", "."))
        cues = []
        for blk in a.subs_srt.read_text().strip().split("\n\n"):
            L = blk.strip().split("\n")
            if len(L) >= 3 and " --> " in L[1]:
                s0, s1 = L[1].split(" --> ")
                body = "\n".join(L[2:])
                cues.append((_sec(s0), _sec(s1), "Verse", body.replace("\n", "\\N"), body))
        cues.sort(key=lambda c: c[0])
        caption_notes.append(f"subtitles from {a.subs_srt.name} ({len(cues)} cues, font {a.subs_font})")
    if a.no_captions:
        cues = []
        caption_notes.append("--no-captions: clean picture, no captions, subtitles or title text burned in")
    for i in range(1, len(cues)):
        if cues[i][0] < cues[i - 1][1] - 1e-6 and cues[i][2] != "TempTitle" and cues[i - 1][2] != "TempTitle":
            problems.append(f"captions overlap at {cues[i][0]:.2f} s")

    ass = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {PLAY_W}", f"PlayResY: {PLAY_H}", "WrapStyle: 0",
           "ScaledBorderAndShadow: yes", "YCbCr Matrix: None", "",
           "[V4+ Styles]",
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
           "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
           "MarginR, MarginV, Encoding",
           # placeholder: small pale-yellow monospace on a translucent box, bottom centre
           "Style: Temp,Menlo,23,&H0078E4F0,&H000000FF,&H66000000,&H66000000,0,0,0,0,100,100,0,0,3,5,0,2,150,150,20,1",
           "Style: TempTitle,Menlo,30,&H0078E4F0,&H000000FF,&H66000000,&H66000000,0,0,0,0,100,100,0,0,3,8,0,5,150,150,20,1",
           # verse subtitles: plain white with a thin outline, the look of a real subtitle
           f"Style: Verse,{a.subs_font if a.subs_srt else 'Helvetica Neue'},30,&H00F2F2F2,&H000000FF,&H00101010,&H90000000,0,0,0,0,100,100,0,0,1,2.4,1,2,"
           "190,190,44,1",
           "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    srt = []
    for i, (t0, t1, st, ta, ts) in enumerate(cues, 1):
        ass.append(f"Dialogue: 0,{ass_t(t0)},{ass_t(t1)},{st},,0,0,0,,{ta}")
        srt += [str(i), f"{srt_t(t0)} --> {srt_t(t1)}", ts, ""]

    edl = {"film": a.film, "version": ver, "created": datetime.now().isoformat(timespec="seconds"),
           "fps": fps, "width": W, "height": H, "frame_ranges": "[in, out) - in inclusive, out exclusive",
           "total_frames": total, "total_s": round(total / fps, 4),
           "sum_of_round_duration_frames": want, "sum_duration_s_yaml": round(sum(e["duration_s"] for e, *_ in shots), 3),
           "shots": [{k: e[k] for k in ("id", "source", "kind", "source_frames", "method", "src_in", "src_out", "speed",
                                        "pad_frames", "duration_s", "frames", "checked_frames", "rec_in", "rec_out",
                                        "rec_in_tc", "rec_out_tc") if k in e}
                     | ({"src_frames_used": e["src_frames_used"]} if "src_frames_used" in e else {})
                     for e, *_ in shots],
           "audio": {"sample_rate": SR, "verses": vrep,
                     "elsewhere": (f"sound bed {a.bed.name} (ambience, effects, music, drone)" if a.bed else
                                   "silence (no narration, dialogue, music or effects yet)"),
                     "bed": str(a.bed) if a.bed else None, "master_db": a.master_db},
           "captions": {"srt": outs["srt"].name, "ass": outs["ass"].name, "cues": len(cues), "verse_subtitles": sub_status,
                        "notes": caption_notes},
           "problems": problems}

    summary = {"shots": len(shots), "total_frames": total, "sum_round_duration_frames": want,
               "running_time_s": round(total / fps, 3), "padded_or_flagged": problems, "verse_subtitles": sub_status,
               "verses": [{k: vr[k] for k in ("verse", "first_shot", "last_shot", "offset_s", "span_frames",
                                              "end_drift_frames", "stem_overhang_frames")}
                          | {"cuts": [(c["shot"], c["drift_frames"], c["cut_in_sung_pause"]) for c in vr["cuts"]]}
                          for vr in vrep]}
    if a.check_only:
        if a.captions_to:
            a.captions_to.mkdir(parents=True, exist_ok=True)
            (a.captions_to / outs["ass"].name).write_text("\n".join(ass) + "\n")
            (a.captions_to / outs["srt"].name).write_text("\n".join(srt))
        print(json.dumps(summary, indent=1))
        return

    outs["ass"].write_text("\n".join(ass) + "\n")
    outs["srt"].write_text("\n".join(srt))

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # ------------------------------------------------------------ audio mix (lossless, sample-exact length)
        mix = td / "mix.wav"
        nsamp = total * spf
        ins, fl = [], [f"anullsrc=r={SR}:cl=stereo,atrim=end_sample={nsamp}[base]"]
        for i, vr in enumerate(vrep):
            ins += ["-i", str(film / vr["stem"])]
            fd = f",afade=t=out:st={vr['tail_fade_start_s']}:d={vr['tail_fade_s']}:curve=qsin" if vr["tail_fade_s"] > 0 else ""
            fl.append(f"[{i}:a]aformat=sample_rates={SR}:channel_layouts=stereo{fd},adelay=delays={vr['delay_samples']}S:all=1[a{i}]")
        extra = 0
        if a.bed:
            ins += ["-i", str(a.bed)]
            fl.append(f"[{len(vrep)}:a]aformat=sample_rates={SR}:channel_layouts=stereo,apad,atrim=end_sample={nsamp}[bed]")
            extra = 1
        mg = f",volume={a.master_db}dB" if a.master_db else ""
        if a.fade_out > 0:                                       # the film ends on black and silence together
            mg += f",afade=t=out:st={nsamp / SR - a.fade_out:.6f}:d={a.fade_out}:curve=qsin"
        fl.append("[base]" + "".join(f"[a{i}]" for i in range(len(vrep))) + ("[bed]" if extra else "") +
                  f"amix=inputs={len(vrep) + 1 + extra}:duration=first:normalize=0{mg},atrim=end_sample={nsamp}[mix]")
        run([FF, "-v", "error", *ins, "-filter_complex", ";".join(fl), "-map", "[mix]", "-c:a", "pcm_s24le", str(mix)])
        got = int(run([FP, "-v", "error", "-show_entries", "stream=duration_ts", "-of", "csv=p=0", str(mix)]).stdout.strip())
        if got != nsamp:
            sys.exit(f"mix is {got} samples, expected {nsamp}")
        edl["audio"]["mix_samples"] = got

        # ------------------------------------------------------------ picture + captions + audio: one encode
        args, graph = [], []
        for k, (e, inargs, ch, _) in enumerate(shots):
            args += inargs
            graph.append(f"[{k}:v]{ch}[v{k}]")
        assf = str(outs["ass"]).replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")
        graph.append("".join(f"[v{k}]" for k in range(len(shots))) + f"concat=n={len(shots)}:v=1:a=0[cat]")
        vfade = f",fade=t=out:st={total / fps - a.fade_out:.6f}:d={a.fade_out}" if a.fade_out > 0 else ""
        graph.append(f"[cat]{FINISH},ass=filename='{assf}'{vfade}[vout]")
        args += ["-i", str(mix)]
        part = cut / f".{ver}.partial.mp4"
        print(f"# encoding {outs['mp4'].name}: {total} frames", file=sys.stderr)
        run([FF, "-v", "error", "-y", *args, "-filter_complex", ";".join(graph), "-map", "[vout]", "-map",
             f"{len(shots)}:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-profile:v", "high",
             "-pix_fmt", "yuv420p", "-r", str(fps), "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), "-ac", "2",
             "-movflags", "+faststart", str(part)])
        part.rename(outs["mp4"])

        # ------------------------------------------------------------ review copy (two-pass, size-capped)
        dur = total / fps
        vk = int(min(1500, (REVIEW_MAX_BYTES * 8 / dur - 96_000) / 1000 * 0.97))
        rpart, log = cut / f".{ver}-review.partial.mp4", td / "x264pass"
        common = ["-vf", "scale=960:540:flags=lanczos", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k",
                  "-pix_fmt", "yuv420p", "-passlogfile", str(log)]
        run([FF, "-v", "error", "-y", "-i", str(outs["mp4"]), *common, "-pass", "1", "-an", "-f", "mp4", "/dev/null"])
        run([FF, "-v", "error", "-y", "-i", str(outs["mp4"]), *common, "-pass", "2", "-c:a", "aac", "-b:a", "96k",
             "-ar", str(SR), "-ac", "2", "-movflags", "+faststart", str(rpart)])
        rpart.rename(outs["review"])

    # ---------------------------------------------------------------- verify
    def loud(p):
        err = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true:framelog=quiet",
                              "-f", "null", "-"], capture_output=True, text=True).stderr
        sm = err[err.rfind("Summary:"):]
        g = lambda pat: float(re.search(pat, sm).group(1))
        return {"I_lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "true_peak_dbtp": g(r"True peak:\s+Peak:\s+(-?[\d.]+) dBFS")}

    ver_out = {}
    for key in ("mp4", "review"):
        pr = probe(outs[key])
        ver_out[key] = {"file": outs[key].name, "frames": pr["frames"], "size": f"{pr['w']}x{pr['h']}",
                        "fps": pr["fps"], "bytes": outs[key].stat().st_size, "loudness": loud(outs[key])}
        if pr["frames"] != total:
            problems.append(f"{outs[key].name}: {pr['frames']} frames, expected {total}")
    edl["outputs"] = ver_out
    outs["edl"].write_text(json.dumps(edl, indent=1) + "\n")
    summary["outputs"] = ver_out
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
