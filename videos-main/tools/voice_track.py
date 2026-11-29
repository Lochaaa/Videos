#!/usr/bin/env python3
"""Voice tracks (director 2026-11-19): recorded narration (first: Telugu) placed on the film's lines and mixed into a cut.

A track lives in films/<slug>/audio/voice/<track>/ (e.g. te-narration):
  lines.json    the lines to voice, one per narration/dialogue caption of the reference cut: id, cue, kind, speaker,
                text (Telugu), text_en, shot + offset (anchored to the shot, so recuts keep their place), start, slot
                (seconds free before the next line or verse)
  incoming/     every uploaded / recorded file exactly as received (never overwritten, never deleted by tools)
  files/        the same audio as 48 kHz mono WAV, with <id>.json (duration, peaks, speech start/end, anchor)
  track.json    clips (whole files or pause-split segments: file + in/out) and placement {line: {clip, in, out, nudge,
                gain_db[, tempo]}}; nudge = seconds from the line's start to where the clip's in-point plays; tempo (optional,
                1.0-1.08) speeds a placed piece up, pitch kept
The review app (tools/review_app) writes incoming/, files/ and track.json (director input); Claude renders.

Commands
  tools/voice_track.py lines <film> [--track te-narration] [--lang te] [--cut v021]   (re)build lines.json
  tools/voice_track.py ingest <film> <audio> [--track ...] [--line L03 --anchor 61.2]  add a file (anchor: the cut time
                                                                                       of the file's first sample)
  tools/voice_track.py split <film> <file-id> [--gap 0.45]          split a long file on its pauses into clips
  tools/voice_track.py autoassign <film> [--dialogue]               fill empty lines with unused clips (Whisper match
                                                                    when a model is installed, else in order)
  tools/voice_track.py status <film>                                lines, clip, fit
  tools/voice_track.py render <film> --version v021-te1 [--base-sheet audio/sound-design-v7.yaml]
        [--verse-subs audio/verse-subtitles-v3.yaml]      (defaults: the film's newest sound-design-v* / verse-subtitles-v*)
        voice stem -> bed with the duck moved to the Telugu lines -> cut with Telugu subtitles (narration captions under
        the Telugu voice dropped; dialogue, verse meanings and title in Telugu)
Long narration (director 2026-11-21: one continuous TTS file per stretch of the film): a clip or a part of a file may be
placed on any line with a large nudge; it plays where line start + nudge puts it, at its own speed (flagged "long").
A dialogue caption is dropped only when that dialogue line itself is voiced (placed with |nudge| <= 1.5 s).
Fit: a clip longer than its slot is sped up (pitch kept) when it needs <= 8 %; beyond that it is placed as is and flagged.
"""
import argparse
import difflib
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
FF = FF if Path(FF).exists() else "ffmpeg"
SR = 48000
AN_SR = 8000            # analysis rate
MAX_STRETCH = 1.08
TE_FONT = "Kohinoor Telugu"
MODEL_DIRS = [ROOT / "tools" / "models", Path.home() / ".cache" / "whisper-cpp"]


# ------------------------------------------------------------------ paths / state
def tdir(film: str, track: str) -> Path:
    d = ROOT / "films" / film / "audio" / "voice" / track
    for sub in ("incoming", "files"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    return d


@contextmanager
def locked_state(film: str, track: str):
    d = tdir(film, track)
    with open(d / ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        p = d / "track.json"
        st = json.loads(p.read_text()) if p.exists() else {"clips": [], "placement": {}}
        yield st
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(st, indent=1, ensure_ascii=False))
        tmp.replace(p)


def read_state(film: str, track: str) -> dict:
    p = tdir(film, track) / "track.json"
    return json.loads(p.read_text()) if p.exists() else {"clips": [], "placement": {}}


def latest_cut(film: str) -> str:
    vs = sorted(p.name[:-9] for p in (ROOT / "films" / film / "cut").glob("v*-edl.json") if re.fullmatch(r"v\d{3}-edl\.json", p.name))
    if not vs:
        sys.exit("no cut yet")
    return vs[-1]


def edl(film: str, ver: str) -> dict:
    return json.loads((ROOT / "films" / film / "cut" / f"{ver}-edl.json").read_text())


# ------------------------------------------------------------------ lines
def parse_srt(p: Path) -> list[dict]:
    out = []
    for b in p.read_text().strip().split("\n\n"):
        L = b.strip().split("\n")
        if len(L) < 3:
            continue
        a, z = L[1].split(" --> ")
        sec = lambda x: int(x[:2]) * 3600 + int(x[3:5]) * 60 + float(x[6:].replace(",", "."))
        out.append({"n": int(L[0]), "t0": sec(a), "t1": sec(z), "text": "\n".join(L[2:])})
    return out


def split_tag(t: str) -> tuple[str, str]:
    m = re.match(r"^\[([^\]]+)\]\s*(?:\(([^)]*)\)\s*)?(.*)$", t.replace("\n", " "), re.S)
    return (m.group(1), m.group(3).strip()) if m else ("", t.strip())


def build_lines(film: str, track: str = "te-narration", lang: str = "te", cut: str | None = None) -> dict:
    F = ROOT / "films" / film
    cut = cut or latest_cut(film)
    en = parse_srt(F / "cut" / f"{cut}.srt")
    # the translation was made against some cut's srt with the same cue order: map English text -> translation
    trans = {}
    for tp in sorted((F / "cut").glob(f"v*-{lang}.srt")):
        ref = F / "cut" / tp.name.replace(f"-{lang}.srt", ".srt")
        if ref.exists():
            for a, b in zip(parse_srt(ref), parse_srt(tp)):
                trans[split_tag(a["text"])[1]] = split_tag(b["text"])[1]
    E = edl(film, cut)
    fps = E["fps"]
    shots = E["shots"]

    def anchor(t):
        f = int(round(t * fps))
        s = next((s for s in shots if s["rec_in"] <= f < s["rec_out"]), shots[-1])
        return s["id"], round(t - s["rec_in"] / fps, 3)
    lines = []
    end = E["total_frames"] / fps
    kinds = []
    for c in en:
        tag, txt = split_tag(c["text"])
        kinds.append("verse" if not tag else "narration" if tag == "narration" else "title" if tag.startswith("title") else "dialogue")
    for i, c in enumerate(en):
        kind = kinds[i]
        if kind in ("verse", "title"):
            continue
        tag, txt = split_tag(c["text"])
        # room = time until the next thing this voice must not run into: for narration the next narration line or the
        # next sung verse (unvoiced dialogue captions may sit under it); for dialogue, the next caption of any kind
        clash = ("narration", "verse") if kind == "narration" else ("narration", "verse", "dialogue")
        nxt = next((en[j]["t0"] for j in range(i + 1, len(en)) if kinds[j] in clash), end)
        cap_next = en[i + 1]["t0"] if i + 1 < len(en) else end
        shot, off = anchor(c["t0"])
        lines.append({"id": f"L{len(lines) + 1:02d}", "cue": c["n"], "kind": kind,
                      "speaker": "" if kind == "narration" else tag.replace(", off-screen", ""),
                      "text": trans.get(txt, ""), "text_en": txt, "shot": shot, "offset": abs(off) if abs(off) < 1e-9 else off,
                      "start": round(c["t0"], 3), "caption_end": round(c["t1"], 3),
                      # may run up to 2 s past its own caption (under an unvoiced one), never into a clash
                      "slot": round(max(0.5, min(nxt - c["t0"] - 0.15, cap_next - c["t0"] + 2.0)), 3),
                      "caption_slot": round(max(0.5, cap_next - c["t0"] - 0.1), 3)})
    doc = {"film": film, "track": track, "lang": lang, "cut": cut, "built": datetime.now().isoformat(timespec="seconds"), "lines": lines}
    (tdir(film, track) / "lines.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False))
    return doc


def load_lines(film: str, track: str) -> dict:
    p = tdir(film, track) / "lines.json"
    return json.loads(p.read_text()) if p.exists() else build_lines(film, track)


def line_start(line: dict, E: dict) -> float:
    s = next((s for s in E["shots"] if s["id"] == line["shot"]), None)
    return line["start"] if s is None else s["rec_in"] / E["fps"] + line["offset"]


# ------------------------------------------------------------------ audio analysis
def decode(p: Path, sr: int = AN_SR, af: str = "") -> np.ndarray:
    cmd = [FF, "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(sr)] + (["-af", af] if af else []) + ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def speech_frames(x: np.ndarray, win: float = 0.02) -> tuple[np.ndarray, float]:
    n = max(1, int(AN_SR * win))
    k = len(x) // n
    rms = np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(rms)
    if k == 0:
        return np.zeros(0, bool), win
    thr = max(np.percentile(db, 10) + 10, db.max() - 40)
    sp = db > thr
    # close tiny gaps (< 0.12 s) so words are not split
    gap = int(0.12 / win)
    idx = np.nonzero(sp)[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= gap:
            sp[a:b] = True
    return sp, win


def analyse(wav: Path) -> dict:
    x = decode(wav)
    dur = len(x) / AN_SR
    sp, win = speech_frames(x)
    idx = np.nonzero(sp)[0]
    s0 = max(0.0, idx[0] * win - 0.08) if len(idx) else 0.0
    s1 = min(dur, (idx[-1] + 1) * win + 0.12) if len(idx) else dur
    nb = 600
    peaks = [float(v) for v in np.abs(x[:len(x) // nb * nb]).reshape(nb, -1).max(1)] if len(x) >= nb else [float(abs(v)) for v in x]
    m = max(peaks) or 1.0
    return {"duration": round(dur, 3), "speech_in": round(s0, 3), "speech_out": round(s1, 3), "peaks": [round(v / m, 3) for v in peaks]}


def segments(wav: Path, min_gap: float = 0.45, min_len: float = 0.3) -> list[tuple[float, float]]:
    x = decode(wav)
    sp, win = speech_frames(x)
    segs, start, quiet = [], None, 0
    need = int(min_gap / win)
    for i, v in enumerate(sp):
        if v:
            if start is None:
                start = i
            quiet = 0
        elif start is not None:
            quiet += 1
            if quiet >= need:
                segs.append((start, i - quiet + 1)); start, quiet = None, 0
    if start is not None:
        segs.append((start, len(sp)))
    dur = len(x) / AN_SR
    return [(round(max(0, a * win - 0.08), 3), round(min(dur, b * win + 0.12), 3)) for a, b in segs if (b - a) * win >= min_len]


# ------------------------------------------------------------------ ingest / split / assign
def ingest(film: str, track: str, src: Path, name: str | None = None, source: str = "upload",
           line: str | None = None, anchor: float | None = None) -> dict:
    d = tdir(film, track)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name or src.name)[-80:]
    fid = f"{stamp}-{os.urandom(2).hex()}"
    keep = d / "incoming" / f"{fid}-{safe}"
    shutil.copy2(src, keep)
    wav = d / "files" / f"{fid}.wav"
    r = subprocess.run([FF, "-v", "error", "-i", str(keep), "-vn", "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(wav)],
                       capture_output=True, text=True)
    if r.returncode or not wav.exists() or wav.stat().st_size < 1000:
        keep.unlink(missing_ok=True); wav.unlink(missing_ok=True)
        raise ValueError(f"{name or src.name} is not an audio or video file that can be read")
    meta = {"id": fid, "name": name or src.name, "source": source, "created": datetime.now().isoformat(timespec="seconds"),
            "original": str(keep.relative_to(ROOT / "films" / film)), "wav": str(wav.relative_to(ROOT / "films" / film)),
            **analyse(wav)}
    if line:
        meta["line"] = line
    if anchor is not None:
        meta["anchor"] = round(float(anchor), 3)
    (d / "files" / f"{fid}.json").write_text(json.dumps(meta, ensure_ascii=False))
    clip = {"id": f"c-{fid}", "file": fid, "in": meta["speech_in"], "out": meta["speech_out"], "name": meta["name"],
            "source": source, **({"line": line} if line else {})}
    with locked_state(film, track) as st:
        st["clips"].append(clip)
        if line and anchor is not None:          # recorded against picture: it is already in sync
            L = {l["id"]: l for l in load_lines(film, track)["lines"]}
            if line in L:
                st["placement"][line] = {"clip": clip["id"], "in": clip["in"], "out": clip["out"],
                                         "nudge": round(anchor + clip["in"] - L[line]["start"], 3), "gain_db": 0.0}
    return {"file": meta, "clip": clip}


def file_meta(film: str, track: str, fid: str) -> dict:
    return json.loads((tdir(film, track) / "files" / f"{fid}.json").read_text())


def split(film: str, track: str, fid: str, gap: float = 0.45) -> list[dict]:
    meta = file_meta(film, track, fid)
    segs = segments(ROOT / "films" / film / meta["wav"], gap)
    new = [{"id": f"c-{fid}-{i + 1:02d}", "file": fid, "in": a, "out": b, "name": f"{meta['name']} · part {i + 1}",
            "source": "split", "parent": f"c-{fid}"} for i, (a, b) in enumerate(segs)]
    with locked_state(film, track) as st:
        st["clips"] = [c for c in st["clips"] if not (c["file"] == fid and c.get("source") == "split")] + new
        for c in st["clips"]:
            if c["id"] == f"c-{fid}":
                c["split"] = len(new)
    return new


def whisper_model() -> Path | None:
    env = os.environ.get("WHISPER_MODEL")
    if env and Path(env).exists():
        return Path(env)
    for d in MODEL_DIRS:
        for name in ("ggml-large-v3-turbo.bin", "ggml-large-v3.bin", "ggml-medium.bin", "ggml-small.bin"):
            if (d / name).exists():
                return d / name
    return None


def transcribe(film: str, clip: dict, lang: str) -> str:
    model = whisper_model()
    if not model or not shutil.which("whisper-cli"):
        return ""
    wav = ROOT / "films" / film / file_meta(film, clip.get("_track", "te-narration"), clip["file"])["wav"]
    with tempfile.TemporaryDirectory() as td:
        seg = Path(td) / "c.wav"
        subprocess.run([FF, "-v", "error", "-ss", str(clip["in"]), "-to", str(clip["out"]), "-i", str(wav), "-ac", "1", "-ar", "16000",
                        str(seg)], check=True)
        subprocess.run(["whisper-cli", "-m", str(model), "-l", lang, "-f", str(seg), "-oj", "-of", str(Path(td) / "o"), "-np"],
                       capture_output=True)
        try:
            return " ".join(s["text"] for s in json.loads((Path(td) / "o.json").read_text())["transcription"]).strip()
        except (FileNotFoundError, KeyError, json.JSONDecodeError):
            return ""


def autoassign(film: str, track: str, dialogue: bool = False) -> dict:
    lines = [l for l in load_lines(film, track)["lines"] if dialogue or l["kind"] == "narration"]
    st = read_state(film, track)
    used = {p["clip"] for p in st["placement"].values()}
    clips = [c for c in st["clips"] if c["id"] not in used and not c.get("split")]
    clips.sort(key=lambda c: (c["file"], c["in"]))
    empty = [l for l in lines if l["id"] not in st["placement"]]
    lang = load_lines(film, track).get("lang", "te")
    assign = {}
    if whisper_model():
        for c in clips:
            c["_track"] = track
            c["text"] = transcribe(film, c, lang)
        pairs = sorted(((difflib.SequenceMatcher(None, c.get("text", ""), l["text"]).ratio(), c["id"], l["id"])
                        for c in clips for l in empty if c.get("text")), reverse=True)
        cu, lu = set(), set()
        for r, cid, lid in pairs:
            if r >= 0.35 and cid not in cu and lid not in lu:
                assign[lid] = cid; cu.add(cid); lu.add(lid)
        method = "whisper"
    else:
        for l, c in zip(empty, clips):
            assign[l["id"]] = c["id"]
        method = "order"
    byid = {c["id"]: c for c in clips}
    with locked_state(film, track) as s2:
        for lid, cid in assign.items():
            c = byid[cid]
            s2["placement"][lid] = {"clip": cid, "in": c["in"], "out": c["out"], "nudge": 0.0, "gain_db": 0.0}
            if c.get("text"):
                for x in s2["clips"]:
                    if x["id"] == cid:
                        x["text"] = c["text"]
    return {"method": method, "assigned": assign}


def fit(line: dict, p: dict) -> dict:
    dur = p["out"] - p["in"]
    r = dur / line["slot"] if line["slot"] else 1
    return {"dur": round(dur, 2), "ratio": round(r, 3), "state": "ok" if r <= 1 else ("stretch" if r <= MAX_STRETCH else "long")}


# ------------------------------------------------------------------ render
def to_spans(intervals: list[tuple[float, float]], E: dict) -> list[list]:
    fps = E["fps"]
    shots = E["shots"]

    def anc(t):
        f = min(max(0, int(round(t * fps))), E["total_frames"] - 1)
        s = next(s for s in shots if s["rec_in"] <= f < s["rec_out"])
        return s["id"], round(t - s["rec_in"] / fps, 3)
    merged = []
    for a, b in sorted(intervals):
        if merged and a <= merged[-1][1] + 0.3:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [[*anc(a), *anc(b)] for a, b in merged]


def newest_audio(film: str, stem: str) -> str:
    """audio/<stem>-v<N>.yaml with the highest N (e.g. sound-design -> audio/sound-design-v7.yaml)."""
    vs = [(int(m.group(1)), p) for p in (ROOT / "films" / film / "audio").glob(f"{stem}-v*.yaml")
          if (m := re.fullmatch(rf"{re.escape(stem)}-v(\d+)\.yaml", p.name))]
    if not vs:
        sys.exit(f"no audio/{stem}-v*.yaml in {film}")
    return f"audio/{max(vs)[1].name}"


def render(film: str, track: str, version: str, base_sheet: str | None = None, master_db: float = 1.0, voice_lufs: float = -18.0,
           verse_subs: str | None = None) -> dict:
    F = ROOT / "films" / film
    base_sheet = base_sheet or newest_audio(film, "sound-design")
    verse_subs = verse_subs or newest_audio(film, "verse-subtitles")
    base = latest_cut(film)
    E = edl(film, base)
    lines_doc = load_lines(film, track)
    st = read_state(film, track)
    clips = {c["id"]: c for c in st["clips"]}
    n = E["total_frames"] * (SR // E["fps"])
    stem = np.zeros((n, 2), np.float32)
    rep, spans = [], []
    for l in lines_doc["lines"]:
        p = st["placement"].get(l["id"])
        if not p:
            continue
        c = clips[p["clip"]]
        wav = F / file_meta(film, track, c["file"])["wav"]
        f = fit(l, p)
        af = [f"atrim={p['in']}:{p['out']}", "asetpts=PTS-STARTPTS", "highpass=f=70", "afftdn=nf=-28",
              f"loudnorm=I={voice_lufs}:TP=-2:LRA=7"]
        tempo = 1.0
        if p.get("tempo"):                       # set per placement (long narration squeezed into a gap), <= MAX_STRETCH
            tempo = min(max(float(p["tempo"]), 1.0), MAX_STRETCH)
        elif f["state"] == "stretch":
            tempo = f["ratio"]
        if tempo != 1.0:
            af.append(f"atempo={tempo:.4f}")
        if p.get("gain_db"):
            af.append(f"volume={p['gain_db']}dB")
        x = decode(wav, SR, ",".join(af))
        t0 = line_start(l, E) + float(p.get("nudge", 0))
        i0 = max(0, int(round(t0 * SR)))
        seg = x[: max(0, n - i0)]
        stem[i0:i0 + len(seg)] += seg[:, None]
        spans.append((t0 - 0.3, t0 + len(seg) / SR + 0.4))
        rep.append({"line": l["id"], "cue": l["cue"], "kind": l["kind"], "clip": c["id"], "in": p["in"], "out": p["out"],
                    "nudge": float(p.get("nudge", 0)), "start": round(t0, 3), "dur": round(len(seg) / SR, 3),
                    "end": round(t0 + len(seg) / SR, 3), "slot": l["slot"], "fit": f["state"], "tempo": round(tempo, 4)})
    if not rep:
        sys.exit("nothing placed on this track yet")
    # bed: same sound sheet, duck moved to where the Telugu voice actually is
    sheet = yaml.safe_load((F / base_sheet).read_text())
    sheet["voice_duck"]["spans"] = to_spans(spans, E)
    vdir = F / "audio" / "voice" / track / "renders"
    vdir.mkdir(exist_ok=True)
    sp = vdir / f"sheet-{version}.yaml"
    sp.write_text(f"# {base_sheet} with voice_duck spans on the {track} lines (tools/voice_track.py render {version})\n" + yaml.safe_dump(sheet, sort_keys=False, allow_unicode=True))
    me = vdir / f"bed-me-{version}.wav"
    subprocess.run([sys.executable, str(ROOT / "tools/mix_sound.py"), film, str(sp), str(me), "--verse-subs", verse_subs],
                   check=True, stdout=subprocess.DEVNULL)
    bed = np.frombuffer(subprocess.run([FF, "-v", "error", "-i", str(me), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                                       capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    m = min(len(bed), n)
    mix = bed[:m] + stem[:m]
    peak = float(np.abs(mix).max())
    if peak > 0.89:                                  # keep headroom for the verses added by assemble_cut
        mix *= 0.89 / peak
    stem_p = vdir / f"voice-stem-{version}.wav"
    out_bed = vdir / f"bed-{version}.wav"
    for path, arr in ((stem_p, stem[:m]), (out_bed, mix)):
        subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(path)],
                       input=arr.astype(np.float32).tobytes(), check=True)
    # Telugu subtitles: the base cut's cues, translated; narration captions under the Telugu voice dropped, dialogue
    # captions dropped only where that dialogue line itself is voiced
    kind = {l["cue"]: l["kind"] for l in lines_doc["lines"]}
    voiced = {r["cue"] for r in rep if r["kind"] == "narration" or abs(r["nudge"]) <= 1.5}
    under = [(r["start"], r["end"]) for r in rep]
    en = parse_srt(F / "cut" / f"{base}.srt")
    trans = {}
    for tp in sorted((F / "cut").glob(f"v*-{lines_doc['lang']}.srt")):
        ref = F / "cut" / tp.name.replace(f"-{lines_doc['lang']}.srt", ".srt")
        if ref.exists():
            for a, b in zip(parse_srt(ref), parse_srt(tp)):
                trans[a["text"].strip()] = b["text"].strip()
    srt, k = [], 0
    for c in en:
        if c["n"] in voiced or (kind.get(c["n"]) == "narration" and any(a < c["t1"] and c["t0"] < b for a, b in under)):
            continue
        txt = trans.get(c["text"].strip())
        if not txt:
            continue
        tag, body = split_tag(txt)
        k += 1
        ts = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)):03d}"
        srt += [str(k), f"{ts(c['t0'])} --> {ts(c['t1'])}", body if tag else txt, ""]
    subs = vdir / f"subs-{version}.srt"
    subs.write_text("\n".join(srt))
    cmd = [sys.executable, str(ROOT / "tools/assemble_cut.py"), film, version, "--bed", str(out_bed), "--master-db", str(master_db),
           "--verse-subs", verse_subs, "--fade-out", "1.5", "--subs-srt", str(subs), "--subs-font", TE_FONT]
    r = subprocess.run(cmd, capture_output=True, text=True)
    report = {"version": version, "base_cut": base, "track": track, "base_sheet": base_sheet, "verse_subs": verse_subs, "lines": rep, "stretched": [x["line"] for x in rep if x["fit"] == "stretch"],
              "too_long": [x["line"] for x in rep if x["fit"] == "long"], "duck_spans": sheet["voice_duck"]["spans"],
              "bed": str(out_bed.relative_to(F)), "stem": str(stem_p.relative_to(F)), "subs": str(subs.relative_to(F)),
              "assemble_rc": r.returncode, "assemble_err": r.stderr[-600:] if r.returncode else ""}
    (vdir / f"render-{version}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return report


# ------------------------------------------------------------------ CLI
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["lines", "ingest", "split", "autoassign", "status", "render"])
    ap.add_argument("film"); ap.add_argument("arg", nargs="?")
    ap.add_argument("--track", default="te-narration"); ap.add_argument("--lang", default="te"); ap.add_argument("--cut")
    ap.add_argument("--line"); ap.add_argument("--anchor", type=float); ap.add_argument("--gap", type=float, default=0.45)
    ap.add_argument("--dialogue", action="store_true"); ap.add_argument("--version")
    ap.add_argument("--base-sheet", help="sound sheet (default: newest audio/sound-design-v*.yaml)")
    ap.add_argument("--verse-subs", help="verse stems + cues (default: newest audio/verse-subtitles-v*.yaml)")
    ap.add_argument("--master-db", type=float, default=1.0)
    a = ap.parse_args()
    if a.cmd == "lines":
        d = build_lines(a.film, a.track, a.lang, a.cut)
        for l in d["lines"]:
            print(f"{l['id']} cue {l['cue']:2d} {l['kind']:9s} {l['start']:7.2f}s slot {l['slot']:5.2f}s {l['shot']}+{l['offset']}: {l['text'][:60]}")
    elif a.cmd == "ingest":
        r = ingest(a.film, a.track, Path(a.arg), line=a.line, anchor=a.anchor, source="record" if a.anchor is not None else "upload")
        print(json.dumps({k: v for k, v in r["file"].items() if k != "peaks"}, ensure_ascii=False))
    elif a.cmd == "split":
        for c in split(a.film, a.track, a.arg, a.gap):
            print(c["id"], c["in"], c["out"])
    elif a.cmd == "autoassign":
        print(json.dumps(autoassign(a.film, a.track, a.dialogue), indent=1))
    elif a.cmd == "status":
        st = read_state(a.film, a.track)
        for l in load_lines(a.film, a.track)["lines"]:
            p = st["placement"].get(l["id"])
            f = fit(l, p) if p else None
            print(f"{l['id']} {l['kind']:9s} {l['start']:7.2f}s slot {l['slot']:5.2f}  " + (f"{p['clip']} {f['dur']}s {f['state']}" if p else "-"))
    elif a.cmd == "render":
        if not a.version:
            sys.exit("render needs --version, e.g. v021-te1")
        print(json.dumps(render(a.film, a.track, a.version, a.base_sheet, a.master_db, verse_subs=a.verse_subs), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
