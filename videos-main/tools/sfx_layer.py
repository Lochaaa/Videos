#!/usr/bin/env python3
"""Lay natural sound (ambience beds + spot effects) under an already-built section cut, as a NEW cut version.

The source is a cut made by tools/section_cut.py: cut/<S0X-vNNN>.mp4 (picture + the director's narration only) and its
cut/<S0X-vNNN>-edl.json (shots with start/len in seconds). The output is the next free version of the same section
(e.g. S04-v003 -> S04-v004): <new>.mp4, <new>-review.mp4 (960x540), <new>-edl.json (a copy of the source EDL plus an
`sfx` block: source cut, plan, every placed bed/cue, levels and the QA numbers), and the SFX stem on its own as
audio/sfx/stems/<new>-sfx.flac (for the later mix with the sung pasurams). Nothing is ever overwritten.

  * Picture: the video streams of the source cut and of its -review.mp4 are COPIED untouched (no re-encode).
  * Narration: the source cut's audio is decoded and summed at unity gain; its level and timing are not touched.
    (A source that is itself an SFX version is refused: layer onto the plain narration cut.)
  * Beds: per shot, a mapping {sound: gain_db}. gain_db is the bed's mean (RMS) level in dBFS where nobody speaks; it
    is ducked under the narration. A bed is built from random segments of its source (equal-power crossfades, never a
    fixed loop period; optional `range` in the sound's settings limits the part of the file used), made stereo from two
    independent shuffles (M/S, width 0.6), high-passed at 24 dB/oct (defaults.bed_hp, 100 Hz) so it never muddies the voice,
    and its transients held to its RMS + defaults.bed_crest_db (12 dB) so no chirp or crackle pops out of it. A layer
    that continues into the next shot plays on unbroken; level changes and layer swaps are crossfaded over
    defaults.xfade seconds centred on the cut (equal power when a layer starts/stops, linear in dB when it only changes
    level; shortened on very short shots). `bed_end: {sound: gain_db}` ramps a layer over the shot (linear in dB) from
    its `bed` level at the first frame to this level at the last frame. The section fades in over defaults.fade_in and
    out over defaults.fade_out.
  * Spot effects: per shot, `cues: [{sound, at, gain_db, fade, in, dur, pan}]`: `at` = seconds from the shot's first
    frame (may run on past the cut), gain_db = the cue's PEAK level in dBFS before ducking, `in`/`dur` pick the part of
    the file (default all of it), `fade` = fade-out seconds (or [in, out]), pan -1..1 (default centre).
  * Ducking (sidechain from the narration): speech activity is measured on the source cut's own audio (10 ms RMS above
    -42 dBFS, held 0.25 s, 0.12 s look-ahead, attack 50 ms, release 350 ms); beds go down defaults.duck_bed_db and spot
    effects defaults.duck_spot_db while it speaks. On top of that a sidechain limiter keeps the whole SFX stem at least
    defaults.clear_db below the narration's short-term (0.4 s) level wherever speech is active, so speech always stays
    clear. Finally a safety stage lowers only the SFX wherever narration + SFX would pass -1 dBFS (reported; normally 0).
  * Verse slots: a shot with `verse: true` (a pasuram slot, or the §9 mangala slokam) may carry only a bed, capped at
    defaults.verse_bed_max_db; a cue there is refused, so the sung verse can sit on top later.

Plan (YAML, default films/<film>/audio/sfx/sfx-plan.yaml):
  library: audio/sfx/library            # relative to the film; sound <name> = <library>/<name>.mp3
  defaults: {master_db (overall SFX level, dB, default 0), bed_hp, bed_crest_db, xfade, duck_bed_db, duck_spot_db,
             clear_db, verse_bed_max_db, fade_in, fade_out,
             width}
  sounds:   {alias-or-name: {file: <path rel. to the library>, filter: <ffmpeg -af chain>, range: [t0, t1]}}  optional
  shots:    {<shot id>: {bed: {sound: dB, ...}, bed_end: {...}, cues: [...], verse: bool, xfade: s, note: text}}
A shot of the cut missing from the plan inherits the bed of the shot before it (reported). Plan entries for shots that
are not in this cut are ignored.

QA (printed, and stored in the EDL's sfx.qa): per narration line, the level of the line in the new cut vs the source
(dB), the alignment lag (cross-correlation, samples) and the measured speech onset (tools/narration_onsets.py rule) in
the source and in the new file's narration (new mix minus the SFX stem: a bed alone trips the -35 dBFS onset rule); the SFX stem's mean level in and out of speech; the smallest speech-to-SFX margin; the sample peak of the mix and
clipped samples; integrated loudness before/after.

Usage: tools/sfx_layer.py <film> <cut-version, e.g. S04-v003> [--plan FILE] [--out-version S04-v004] [--seed N]
                          [--dry-run]
  --dry-run prints the resolved bed/cue timeline (with how much of each cue's first second falls on speech) and writes
  nothing.
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from narration_onsets import onset as speech_onset, voiced  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
CR = 100                      # control rate (Hz) of envelopes: 10 ms grid
HOP = SR // CR
DEFAULTS = {"bed_hp": 100.0, "xfade": 1.0, "duck_bed_db": 5.0, "duck_spot_db": 6.0, "clear_db": 12.0,
            "verse_bed_max_db": -40.0, "fade_in": 0.3, "fade_out": 1.0, "width": 0.6, "speech_db": -42.0,
            "bed_crest_db": 12.0, "master_db": 0.0}
LIMIT = 10 ** (-1 / 20)       # -1 dBFS: the mix never passes this
VER = re.compile(r"^(?:(?P<p>[A-Z]\d\d)-)?v(?P<n>\d{3})$")


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-12))


def undb(d):
    return 10 ** (np.asarray(d, dtype=np.float64) / 20)


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def decode(path: Path, ch: int, filt: str | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vn"]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)
    return x.reshape(-1, ch) if ch > 1 else x


# ------------------------------------------------------------------ library
class Library:
    def __init__(self, film: Path, plan: dict):
        self.dir = film / plan.get("library", "audio/sfx/library")
        self.settings = plan.get("sounds") or {}
        self.crest = float((plan.get("defaults") or {}).get("bed_crest_db", DEFAULTS["bed_crest_db"]))
        self.cache = {}

    def path(self, name: str) -> Path:
        st = self.settings.get(name) or {}
        p = (self.dir / st["file"]) if st.get("file") else self.dir / f"{name}.mp3"
        if not p.exists():
            sys.exit(f"sound '{name}': {p} not found")
        return p

    def get(self, name: str, hp: float | None = None) -> np.ndarray:
        """Mono 48 kHz samples of a sound (its `filter` and `range` applied; high-passed at hp for beds)."""
        key = (name, hp)
        if key not in self.cache:
            st = self.settings.get(name) or {}
            chain = [c for c in [st.get("filter"), f"highpass=f={hp}:poles=2,highpass=f={hp}:poles=2" if hp else None] if c]
            x = decode(self.path(name), 1, ",".join(chain) or None)
            if st.get("range"):
                a, b = st["range"]
                x = x[int(a * SR):int(b * SR)]
            if len(x) < SR // 4:
                sys.exit(f"sound '{name}': less than 0.25 s of audio")
            if hp and self.crest:
                x = tame(x, self.crest)
            self.cache[key] = x
        return self.cache[key]


def tame(x: np.ndarray, crest_db: float) -> np.ndarray:
    """Hold a bed's peaks to its RMS + crest_db (a chirp or a crackle must not pop out of a gentle bed): 1 ms blocks,
    5 ms look-ahead, instant attack, 120 ms release."""
    B = SR // 1000
    n = len(x) // B
    thr = float(np.sqrt((x ** 2).mean())) * 10 ** (crest_db / 20)
    blk = np.abs(x[:n * B]).reshape(n, B).max(1)
    blk = dilate(blk, 5, 5)
    g = np.minimum(1.0, thr / np.maximum(blk, 1e-12))
    a = math.exp(-1 / (0.12 * 1000))
    v = 1.0
    for i in range(n):
        v = g[i] if g[i] < v else a * v + (1 - a) * g[i]
        g[i] = v
    gs = np.ones(len(x))
    gs[:n * B] = np.repeat(g, B)
    gs[n * B:] = g[-1] if n else 1.0
    return x * gs


def shuffle(src: np.ndarray, n: int, rng, xf: float = 1.0) -> np.ndarray:
    """n samples built from random segments of src, joined by equal-power crossfades (no fixed loop period)."""
    L = len(src)
    xfn = min(int(xf * SR), L // 4)
    hi = min(8.0, L / SR - 0.05)
    lo = min(4.0, hi * 0.6)
    out = np.zeros(n + L + xfn)
    t = np.linspace(0, np.pi / 2, xfn) if xfn else np.zeros(0)
    fin, fout = np.sin(t), np.cos(t)
    pos, first = 0, True
    while pos < n:
        sn = max(2 * xfn + 1, int(rng.uniform(lo, hi) * SR))
        sn = min(sn, L)
        st = int(rng.integers(0, L - sn + 1))
        piece = src[st:st + sn].copy()
        if xfn:
            if not first:
                piece[:xfn] *= fin
            piece[-xfn:] *= fout
        out[pos:pos + sn] += piece
        pos += sn - xfn
        first = False
    return out[:n]


# ------------------------------------------------------------------ plan resolution
def resolve(plan: dict, shots: list, D: dict, notes: list):
    """Per cut shot: bed (dict), bed_end (dict), cues (list), verse, xfade."""
    P = plan.get("shots") or {}
    out, prev = [], {}
    for s in shots:
        e = P.get(s["id"])
        if e is None:
            notes.append(f"{s['id']}: not in the plan; inherits the bed of the shot before it")
            e = {"bed": dict(prev)}
        bed = {k: float(v) for k, v in (e.get("bed") or {}).items()}
        bed_end = {k: float(v) for k, v in (e.get("bed_end") or {}).items()}
        verse = bool(e.get("verse"))
        cues = list(e.get("cues") or [])
        if verse:
            if cues:
                sys.exit(f"{s['id']}: verse slot with spot cues ({', '.join(c['sound'] for c in cues)}): refused; "
                         f"a verse slot carries only a very low bed")
            for d in (bed, bed_end):
                for k, v in d.items():
                    if v > D["verse_bed_max_db"]:
                        notes.append(f"{s['id']}: verse bed {k} {v:+.0f} dB capped at {D['verse_bed_max_db']:+.0f}")
                        d[k] = D["verse_bed_max_db"]
        for k in bed_end:
            if k not in bed:
                sys.exit(f"{s['id']}: bed_end layer {k} is not in its bed")
        out.append({"id": s["id"], "start": float(s["start"]), "len": float(s["len"]), "bed": bed, "bed_end": bed_end,
                    "cues": cues, "verse": verse, "xfade": float(e.get("xfade", D["xfade"]))})
        prev = bed
    return out


def layer_envelope(R: list, name: str, nctl: int) -> np.ndarray:
    """Linear amplitude (unnormalised: in units of 'gain_db re the bed's own RMS') of one bed layer on the 10 ms grid."""
    g = np.zeros(nctl)
    starts = [int(round(r["start"] * CR)) for r in R]
    ends = starts[1:] + [nctl]

    def lvl(r, frac):
        if name not in r["bed"]:
            return 0.0
        a = r["bed"][name]
        b = r["bed_end"].get(name, a)
        return float(undb(a + (b - a) * frac))

    for r, i0, i1 in zip(R, starts, ends):
        i1 = min(i1, nctl)
        if i1 <= i0:
            continue
        if name in r["bed"]:
            fr = (np.arange(i0, i1) - i0) / max(1, i1 - i0 - 1)
            a = r["bed"][name]
            b = r["bed_end"].get(name, a)
            g[i0:i1] = undb(a + (b - a) * fr)
    for k in range(1, len(R)):            # crossfades centred on each cut
        c = starts[k]
        xf = min(R[k]["xfade"], R[k - 1]["len"], R[k]["len"])
        h = int(round(xf * CR / 2))
        if h < 1 or c >= nctl:
            continue
        a, b = lvl(R[k - 1], 1.0), lvl(R[k], 0.0)
        if a == b:
            continue
        i0, i1 = max(0, c - h), min(nctl, c + h)
        w = (np.arange(i0, i1) - (c - h)) / (2 * h)
        if a > 0 and b > 0:
            g[i0:i1] = np.exp(np.log(a) * (1 - w) + np.log(b) * w)
        else:
            g[i0:i1] = a * np.cos(w * np.pi / 2) + b * np.sin(w * np.pi / 2)
    return g


def upsample(env: np.ndarray, n: int) -> np.ndarray:
    t = (np.arange(n) + 0.5) / HOP - 0.5
    return np.interp(t, np.arange(len(env)), env)


def smooth(x: np.ndarray, att: float, rel: float) -> np.ndarray:
    """One-pole smoothing on the control grid with separate attack/release time constants (s)."""
    a_up, a_dn = math.exp(-1 / (att * CR)), math.exp(-1 / (rel * CR))
    y, v = np.empty_like(x), 0.0
    for i, xi in enumerate(x):
        a = a_up if xi > v else a_dn
        v = a * v + (1 - a) * xi
        y[i] = v
    return y


def dilate(x: np.ndarray, back: int, fwd: int) -> np.ndarray:
    """max over [i - fwd, i + back] (a frame is active if speech is within `back` frames ahead or `fwd` behind)."""
    y = x.copy()
    for s in range(1, back + 1):
        y[:-s] = np.maximum(y[:-s], x[s:])
    for s in range(1, fwd + 1):
        y[s:] = np.maximum(y[s:], x[:-s])
    return y


def frame_power(x: np.ndarray) -> np.ndarray:
    """Mean power per 10 ms frame, averaged over the channels (per-channel dBFS, not a mono sum)."""
    m = x ** 2 if x.ndim == 1 else (x ** 2).mean(1)
    n = len(m) // HOP
    return m[:n * HOP].reshape(n, HOP).mean(1)


def speech_level(pw: np.ndarray, sp: np.ndarray, w: int = 100) -> np.ndarray:
    """Mean power of the VOICED frames within +-w/2 frames (the level of the speech nearby; silences ignored)."""
    num = moving(pw * sp, w)
    den = moving(sp.astype(float), w)
    return np.where(den > 1e-6, num / np.maximum(den, 1e-6), 0.0)


def moving(x: np.ndarray, w: int) -> np.ndarray:
    k = np.ones(w) / w
    return np.convolve(x, k, mode="same")


# ------------------------------------------------------------------ main
def next_version(cut_dir: Path, prefix: str | None) -> str:
    pat = re.compile(rf"^{re.escape(prefix) + '-' if prefix else ''}v(\d{{3}})(?:-edl\.json|-review\.mp4|\.mp4)$")
    nums = [int(m.group(1)) for p in cut_dir.iterdir() if (m := pat.match(p.name))]
    n = max(nums, default=0) + 1
    return f"{prefix + '-' if prefix else ''}v{n:03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("cut", help="source cut version, e.g. S04-v003")
    ap.add_argument("--plan", help="plan YAML (default films/<film>/audio/sfx/sfx-plan.yaml)")
    ap.add_argument("--out-version", help="output version (default: the next free number of the section)")
    ap.add_argument("--seed", type=int, default=7, help="seed of the bed shuffles (default 7)")
    ap.add_argument("--dry-run", action="store_true", help="print the resolved timeline; write nothing")
    ap.add_argument("--preview-dir", help="write every output into this directory instead of cut/ and audio/sfx/stems/ "
                                          "(a trial render that is not a cut version)")
    a = ap.parse_args()

    film = ROOT / "films" / a.film
    cut_dir = film / "cut"
    m = VER.match(a.cut)
    if not m:
        sys.exit(f"cut version '{a.cut}' is not like S04-v003 or v012")
    src, src_edl, src_rev = cut_dir / f"{a.cut}.mp4", cut_dir / f"{a.cut}-edl.json", cut_dir / f"{a.cut}-review.mp4"
    for p in (src, src_edl):
        if not p.exists():
            sys.exit(f"missing {p}")
    E = json.loads(src_edl.read_text())
    if E.get("sfx"):
        sys.exit(f"{a.cut} already carries an SFX layer (from {E['sfx'].get('source_cut')}); layer onto the plain cut")
    plan_path = Path(a.plan) if a.plan else film / "audio/sfx/sfx-plan.yaml"
    if not plan_path.is_absolute():
        plan_path = (Path.cwd() / plan_path).resolve()
    plan_text = plan_path.read_text()
    plan = yaml.safe_load(plan_text)
    D = {**DEFAULTS, **(plan.get("defaults") or {})}
    new = a.out_version or next_version(cut_dir, m.group("p"))
    odir = Path(a.preview_dir).resolve() if a.preview_dir else cut_dir
    out, out_rev, out_edl = odir / f"{new}.mp4", odir / f"{new}-review.mp4", odir / f"{new}-edl.json"
    stem_path = (odir if a.preview_dir else film / "audio/sfx/stems") / f"{new}-sfx.flac"
    if a.preview_dir:
        odir.mkdir(parents=True, exist_ok=True)
    if not a.dry_run:
        for p in (out, out_rev, out_edl, stem_path):
            if p.exists():
                sys.exit(f"refusing to overwrite {p}")

    notes = []
    R = resolve(plan, E["shots"], D, notes)
    lib = Library(film, plan)

    # narration (the source cut's audio, untouched) and its speech activity
    nar = decode(src, 2)
    N = len(nar)
    nctl = math.ceil(N / HOP)
    pw = frame_power(nar)
    pw = np.concatenate([pw, np.zeros(nctl - len(pw))])
    sp = (10 * np.log10(pw + 1e-20) > D["speech_db"]).astype(float)
    act = smooth(dilate(sp, back=12, fwd=25), 0.05, 0.35)          # 0.12 s look-ahead, 0.25 s hold
    on_src = voiced(_mono16k(src))                                  # for the onset report (16 kHz, 5 ms frames)

    # timeline report
    total = N / SR
    print(f"{a.cut} -> {new}: {len(R)} shots, {total:.2f}s, plan {os.path.relpath(plan_path, ROOT)}")
    placed, cue_of = [], []
    for r in R:
        beds = ", ".join(f"{k} {v:+.0f}" + (f"->{r['bed_end'][k]:+.0f}" if k in r["bed_end"] else "")
                         for k, v in r["bed"].items()) or "(silence)"
        print(f"{r['id']:9}{r['start']:8.2f}{r['len']:7.2f}  {'VERSE ' if r['verse'] else ''}{beds}")
        for c in r["cues"]:
            t0 = r["start"] + float(c.get("at", 0.0))
            i0, i1 = int(t0 * CR), int((t0 + 1.0) * CR)
            ov = float(sp[max(0, i0):max(0, min(nctl, i1))].mean()) if i1 > i0 and i0 < nctl else 0.0
            placed.append({"shot": r["id"], "sound": c["sound"], "t": round(t0, 3), "at": float(c.get("at", 0.0)),
                           "gain_db": float(c["gain_db"]), "speech_first_s": round(ov, 2)})
            cue_of.append(c)
            print(f"{'':9}{t0:8.2f}  + {c['sound']} at {c.get('at', 0.0):.2f}s, peak {float(c['gain_db']):+.0f} dBFS"
                  f"{'' if ov < 0.05 else f'  (on speech {ov:.0%} of its first second: ducked)'}")
    for n_ in notes:
        print(" -", n_)
    if a.dry_run:
        return

    rng = np.random.default_rng(a.seed)
    # beds
    names = sorted({k for r in R for k in r["bed"]})
    beds = np.zeros((N, 2))
    bed_info = {}
    w = float(D["width"])
    for name in names:
        x = lib.get(name, D["bed_hp"])
        rms = float(np.sqrt((x ** 2).mean()))
        env = layer_envelope(R, name, nctl) / max(rms, 1e-9)
        if env.max() <= 0:
            continue
        seed = int(hashlib.md5(f"{name}-{a.seed}".encode()).hexdigest()[:8], 16)
        r1, r2 = np.random.default_rng(seed), np.random.default_rng(seed + 1)
        M, S = shuffle(x, N, r1), shuffle(x, N, r2)
        g = upsample(env, N)
        k = 1 / math.sqrt(1 + w * w)
        beds[:, 0] += (M + w * S) * k * g
        beds[:, 1] += (M - w * S) * k * g
        bed_info[name] = {"file": os.path.relpath(lib.path(name), film), "source_rms_db": round(float(db(rms)), 1)}
    # spots
    spots = np.zeros((N, 2))
    for c, cue in zip(placed, cue_of):
        x = lib.get(c["sound"])
        i_in = int(float(cue.get("in", 0.0)) * SR)
        x = x[i_in:]
        if cue.get("dur"):
            x = x[:int(float(cue["dur"]) * SR)]
        x = x.copy()
        fd = cue.get("fade", 0.05)
        f_in, f_out = (fd if isinstance(fd, list) else [0.01, fd])
        ni, no = min(len(x), int(f_in * SR)), min(len(x), int(f_out * SR))
        if ni:
            x[:ni] *= np.linspace(0, 1, ni)
        if no:
            x[-no:] *= np.linspace(1, 0, no) ** 2
        pk = float(np.abs(x).max())
        if pk <= 0:
            notes.append(f"{c['shot']}: cue {c['sound']} is silent in the part used; skipped")
            continue
        x *= float(undb(c["gain_db"])) / pk
        p = float(cue.get("pan", 0.0))
        gl, gr = math.cos((p + 1) * math.pi / 4) * math.sqrt(2), math.sin((p + 1) * math.pi / 4) * math.sqrt(2)
        i0 = int(round(c["t"] * SR))
        j0, j1 = max(0, i0), min(N, i0 + len(x))
        if j1 <= j0:
            notes.append(f"{c['shot']}: cue {c['sound']} falls outside the cut; skipped")
            continue
        seg = x[j0 - i0:j1 - i0]
        spots[j0:j1, 0] += seg * gl
        spots[j0:j1, 1] += seg * gr
        c["source"] = os.path.relpath(lib.path(c["sound"]), film)

    # section fades
    fi, fo = int(D["fade_in"] * SR), int(D["fade_out"] * SR)
    ramp = np.ones(N)
    if fi:
        ramp[:fi] = np.linspace(0, 1, fi)
    if fo:
        ramp[-fo:] = np.minimum(ramp[-fo:], np.linspace(1, 0, fo))
    beds *= ramp[:, None]
    spots *= ramp[:, None]

    # ducking under the narration
    duck_b = upsample(undb(-D["duck_bed_db"] * act), N)
    duck_s = upsample(undb(-D["duck_spot_db"] * act), N)
    sfx = beds * duck_b[:, None] + spots * duck_s[:, None]
    sfx *= 10 ** (float(D["master_db"]) / 20)          # overall level of the whole natural-sound layer
    # sidechain limiter: wherever the voice sounds (+-50 ms), keep the SFX (50 ms level) >= clear_db under the level of
    # the speech around it (mean power of the voiced frames within +-0.5 s; pauses do not lower the reference)
    ref = speech_level(pw, sp)
    fps = frame_power(sfx)
    spw = moving(np.concatenate([fps, np.zeros(nctl - len(fps))]), 5)
    excess = (10 * np.log10(spw + 1e-20)) - (10 * np.log10(ref + 1e-20) - D["clear_db"])
    near = dilate(sp, 5, 5) > 0
    red = np.where(near & (ref > 0), np.maximum(0.0, excess), 0.0)
    red = smooth(dilate(red, 3, 3), 0.02, 0.3)
    sfx *= upsample(undb(-red), N)[:, None]
    # safety: never let narration + SFX pass -1 dBFS (only the SFX is lowered)
    mix = nar + sfx
    over = np.abs(mix).max(1) > LIMIT
    n_safety = int(over.sum())
    if n_safety:
        k = np.ones(N)
        idx = np.where(over)[0]
        for i in idx:
            for ch in range(2):
                s_ = sfx[i, ch]
                if abs(nar[i, ch] + s_) > LIMIT and s_ != 0:
                    k[i] = min(k[i], max(0.0, (LIMIT * np.sign(nar[i, ch] + s_) - nar[i, ch]) / s_))
        kc = np.minimum.reduceat(k, np.arange(0, N, HOP))
        kc = 1 - smooth(1 - kc, 0.001, 0.2)
        sfx *= np.minimum(upsample(kc, N), 1.0)[:, None]
        mix = nar + sfx
        notes.append(f"safety: SFX lowered on {n_safety} samples where narration + SFX would pass -1 dBFS")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        wav = td / "mix.wav"
        _write_wav(wav, mix)
        stem_wav = td / "stem.wav"
        _write_wav(stem_wav, sfx)
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-i", str(wav), "-map", "0:v", "-map", "1:a",
             "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", str(SR), str(out)])
        if src_rev.exists():
            run(["ffmpeg", "-v", "error", "-y", "-i", str(src_rev), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                 "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), str(out_rev)])
        else:
            run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "24",
                 "-c:a", "aac", "-b:a", "160k", str(out_rev)])
            notes.append(f"{src_rev.name} missing: review file re-encoded from the new cut")
        stem_path.parent.mkdir(parents=True, exist_ok=True)
        run(["ffmpeg", "-v", "error", "-i", str(stem_wav), "-c:a", "flac", "-sample_fmt", "s32", str(stem_path)])

    qa = measure(src, out, E, sp, act, sfx, nar, on_src)
    print_qa(new, qa)
    E2 = dict(E)
    E2["sfx"] = {"source_cut": a.cut, "plan": os.path.relpath(plan_path, ROOT),
                 "plan_sha1": hashlib.sha1(plan_text.encode()).hexdigest()[:12], "seed": a.seed, "defaults": D,
                 "stem": os.path.relpath(stem_path, film), "beds": bed_info,
                 "shots": [{"id": r["id"], "bed": r["bed"], "bed_end": r["bed_end"], "verse": r["verse"]} for r in R],
                 "cues": placed, "notes": notes, "qa": qa}
    out_edl.write_text(json.dumps(E2, indent=1, ensure_ascii=False))
    for n_ in notes:
        print(" -", n_)
    print(f"{out}\n{out_rev}\n{out_edl}\n{stem_path}")


def _mono16k(p: Path) -> np.ndarray:
    x = run(["ffmpeg", "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
            capture_output=True).stdout
    return np.frombuffer(x, np.float32)


def _write_wav(path: Path, x: np.ndarray):
    run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le",
         str(path)], input=np.ascontiguousarray(x, dtype=np.float64).tobytes())


def loudness(p: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-vn", "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1]) if m else None


def measure(src: Path, out: Path, E: dict, sp, act, sfx, nar, on_src) -> dict:
    new = decode(out, 2)
    n = min(len(new), len(nar), len(sfx))
    # the narration as it is in the new file: new mix minus the SFX stem (a bed alone trips the -35 dBFS onset rule)
    from scipy.signal import resample_poly
    on_new = voiced(resample_poly((new[:n] - sfx[:n]).mean(1), 1, 3).astype(np.float32))
    lines = []
    for g in E.get("narration") or []:
        if g.get("placeholder"):
            continue
        t0, t1 = float(g["at"]), float(g["at"]) + float(g["end"]) - float(g["a0"])
        i0, i1 = int(t0 * SR), min(n, int(t1 * SR))
        if i1 - i0 < SR // 10:
            continue
        a_, b_ = nar[i0:i1].mean(1), new[i0:i1].mean(1)
        lvl = float(db(np.sqrt((b_ ** 2).mean())) - db(np.sqrt((a_ ** 2).mean())))
        # alignment: cross-correlation of the first 1.5 s of the line, +-10 ms
        j1 = min(i1, i0 + int(1.5 * SR))
        ref, tst = nar[i0:j1].mean(1), new[i0:j1].mean(1)
        best, lag = -1e9, 0
        for L in range(-480, 481, 8):
            if L >= 0:
                c = float(np.dot(ref[:len(ref) - L], tst[L:]))
            else:
                c = float(np.dot(ref[-L:], tst[:len(tst) + L]))
            if c > best:
                best, lag = c, L
        o_s, o_n = speech_onset(on_src, t0, back=0.03), speech_onset(on_new, t0, back=0.03)
        lines.append({"shot": g["shot"], "t": round(t0, 2), "level_diff_db": round(lvl, 2), "lag_samples": lag,
                      "onset_src": o_s, "onset_new": o_n,
                      "onset_diff": None if o_s is None or o_n is None else round(o_n - o_s, 3)})
    p = frame_power(sfx)
    k = min(len(p), len(sp))
    p, v_ = p[:k], sp[:k] > 0.5                    # v_: voiced frames
    u_, q_ = act[:k] > 0.5, act[:k] < 0.05         # under speech (duck engaged) / out of speech (pauses >~0.6 s)
    lv = 10 * np.log10(p + 1e-20)
    npw = speech_level(frame_power(nar)[:k], v_.astype(float))
    marg = (10 * np.log10(npw + 1e-20) - 10 * np.log10(moving(p, 5) + 1e-20))[v_]
    peak = float(np.abs(new).max())
    return {"lines": lines,
            "sfx_mean_db_speech": round(float(10 * np.log10(p[u_].mean() + 1e-20)), 1) if u_.any() else None,
            "sfx_mean_db_no_speech": round(float(10 * np.log10(p[q_].mean() + 1e-20)), 1) if q_.any() else None,
            "sfx_p95_db_no_speech": round(float(np.percentile(lv[q_], 95)), 1) if q_.any() else None,
            "no_speech_s": round(float(q_.sum()) / CR, 1),
            "margin_db_p5": round(float(np.percentile(marg, 5)), 1) if len(marg) else None,
            "margin_db_min": round(float(marg.min()), 1) if len(marg) else None,
            "peak_dbfs": round(float(db(peak)), 2), "clipped": int((np.abs(new) >= 0.999).sum()),
            "lufs_src": loudness(src), "lufs_new": loudness(out)}


def print_qa(new: str, q: dict):
    L = q["lines"]
    ld = [x["level_diff_db"] for x in L]
    od = [x["onset_diff"] for x in L if x["onset_diff"] is not None]
    print(f"QA {new}: {len(L)} narration lines; level change in speech {min(ld):+.2f}..{max(ld):+.2f} dB; "
          f"alignment lag {sorted({x['lag_samples'] for x in L})} samples; onset change "
          f"{(min(od) if od else 0):+.3f}..{(max(od) if od else 0):+.3f} s")
    print(f"   SFX stem (per channel) mean {q['sfx_mean_db_speech']} dBFS under speech, {q['sfx_mean_db_no_speech']} dBFS "
          f"out of speech ({q['no_speech_s']} s; p95 {q['sfx_p95_db_no_speech']}); speech-to-SFX margin on voiced frames "
          f"p5 {q['margin_db_p5']} dB, min {q['margin_db_min']} dB")
    print(f"   mix peak {q['peak_dbfs']} dBFS, clipped samples {q['clipped']}; loudness {q['lufs_src']} -> {q['lufs_new']} LUFS")
    for x in L:
        if abs(x["level_diff_db"]) > 0.5 or x["lag_samples"] or (x["onset_diff"] is not None and abs(x["onset_diff"]) > 0.02):
            print(f"   ! {x['shot']} @{x['t']}: level {x['level_diff_db']:+.2f} dB, lag {x['lag_samples']}, "
                  f"onset {x['onset_src']} -> {x['onset_new']}")


if __name__ == "__main__":
    main()
