#!/usr/bin/env python3
"""Render a film's sound bed (ambience, effects, music, drone) from a cue sheet, as one 48 kHz stereo WAV whose length
matches the cut exactly (total frames x 2000 samples at 24 fps). The verses are NOT in the bed: tools/assemble_cut.py
mixes them on top (--bed). The bed is ducked under the verses using the verse stems' own envelope.

Cue sheet (films/<film>/audio/sound-design-v*.yaml):
  sources:  {key: {file: audio/..., filter: "<ffmpeg -af chain, optional>"}}
  layers:   continuous beds, looped with a crossfade:
            - {name, src, loop_xfade: s, duck_db: dB (applied in proportion to verse activity), filter: optional,
               gain: [[shot, offset_s, dB, ramp_s?], ...]}  # level holds, then ramps (default `ramp` or 0.2 s) to reach
                                                             # dB at shot+offset; silent before the first / after the last point
  events:   one-shots:
            - {name, src, at: [shot, offset_s], gain: dB, in: s, out: s, fade_in: s, fade_out: s, filter: optional, duck_db}
Times are anchored to shot ids (shots.yaml order, `status: omitted` skipped, round(duration_s * fps) frames each), so
a cue follows its shot if the cut is re-timed.

v4 options (cut v009 on; critic v008: mono storm, a 27 s loop repeating a baked-in thunder roll, a lopsided climax):
  sources.<key>.stereo_fix: {width: w, balance: true}  M/S: side x w, and a slow L/R level balance (music cues)
  layers[].shuffle: {seg: [min_s, max_s], xfade: s, seed: n, ranges: [[t0, t1], ...]}
            the bed is built from random segments of the allowed source ranges (excluding baked-in thunder etc.),
            equal-power crossfaded, so it never repeats on a fixed period
  layers[].stereo: {width: w, seed: n}   a mono source made stereo: L = M + w*S, R = M - w*S, with S an independent
            shuffle of the same source (decorrelated; L/R correlation (1-w^2)/(1+w^2) stays positive)
  layers[].pan_lfo: {rate: hz, depth: d}  slow constant-power pan movement (wind)
  events[].pan: p (-1 left .. 1 right, constant power)
  voice_duck: {db: dB, ramp: s, spans: [[shot, off, shot, off], ...]}  the whole bed lowered under the narration and
            dialogue caption spans, so the voices fit when they are recorded

Usage: tools/mix_sound.py <film> <cue-sheet.yaml> <out.wav> [--report out.json] [--verse-subs audio/verse-subtitles-v2.yaml]
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
SR = 48000


def decode(path: Path, af: str = "") -> np.ndarray:
    cmd = [FF, "-v", "error", "-i", str(path)] + (["-af", af] if af else []) + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def timeline(film: Path, fps: int):
    shots = [s for s in yaml.safe_load((film / "shots.yaml").read_text())["shots"] if s.get("status") != "omitted"]
    start, f = {}, 0
    for s in shots:
        start[s["id"]] = f
        f += int(math.floor(float(s["duration_s"]) * fps + 0.5))
    return shots, start, f


def verse_activity(film: Path, shots, start, fps: int, n: int, vs_path: Path) -> np.ndarray:
    """0..1 envelope of the sung verses as placed in the cut (same rule as assemble_cut: first verse shot's
    first frame = that shot's audio_in in the recording)."""
    vs = yaml.safe_load(vs_path.read_text()) or {}
    act = np.zeros(n)
    seen = set()
    for s in shots:
        for d in s.get("dialogue") or []:
            v = d.get("verse")
            if not v or v in seen:
                continue
            seen.add(v)
            stem = film / (vs.get(v, {}).get("stem") or f"audio/stems/{v.lower()}-clean.wav")
            x = decode(stem).mean(1)
            off = int(round((start[s["id"]] / fps - float(d["audio_in"])) * SR))
            w = int(0.05 * SR)
            k = len(x) // w
            rms = np.sqrt((x[:k * w].reshape(k, w) ** 2).mean(1)) + 1e-9
            a = np.clip((20 * np.log10(rms) + 50) / 18, 0, 1)            # -50 dBFS -> 0, -32 dBFS and up -> 1
            # attack fast, release slow (in 50 ms steps)
            sm = np.zeros_like(a); acc = 0.0
            for i, v_ in enumerate(a):
                acc = v_ if v_ > acc else acc * 0.93 + v_ * 0.07
                sm[i] = acc
            env = np.repeat(sm, w)
            lo, hi = max(0, off), min(n, off + len(env))
            act[lo:hi] = np.maximum(act[lo:hi], env[lo - off:hi - off])
    return act


def env_from_points(points, tsec, n: int) -> np.ndarray:
    """points: (t, dB, ramp_s): the level holds, then ramps over ramp_s to reach dB at t (step-with-ramp automation)."""
    pts = sorted(points, key=lambda p: p[0])
    bp, prev = [], None
    for t_, db_, r_ in pts:
        if prev is not None:
            bp.append((max(t_ - r_, bp[-1][0]), prev))
        bp.append((t_, db_))
        prev = db_
    ts = np.array([p[0] for p in bp]); db = np.array([p[1] for p in bp], float)
    t = np.arange(n) / SR
    g = np.interp(t, ts, db)
    lin = 10 ** (g / 20)
    lin[(t < ts[0]) | (t > ts[-1])] = 0.0
    return lin


def looped(src: np.ndarray, n: int, xf_s: float) -> np.ndarray:
    xf = int(xf_s * SR)
    L = len(src)
    if L >= n:
        return src[:n].copy()
    out = np.zeros((n + L, 2))
    fade_in = np.sqrt(np.linspace(0, 1, xf))[:, None]
    fade_out = np.sqrt(np.linspace(1, 0, xf))[:, None]
    seg = src.copy()
    pos = 0
    first = True
    while pos < n:
        s = seg.copy()
        if not first:
            s[:xf] *= fade_in
        s[-xf:] *= fade_out
        out[pos:pos + L] += s
        pos += L - xf
        first = False
    return out[:n]


def shuffled(src: np.ndarray, n: int, sh: dict, seed: int) -> np.ndarray:
    """Random segments of the allowed ranges, equal-power crossfaded: no fixed loop period."""
    rng = np.random.default_rng(seed)
    ranges = [(int(r0 * SR), int(min(r1 * SR, len(src)))) for r0, r1 in sh.get("ranges", [[0, len(src) / SR]])]
    lo, hi = sh.get("seg", [6.0, 10.0]); xf = int(sh.get("xfade", 1.5) * SR)
    out = np.zeros((n + int(hi * SR) + xf, 2)); pos = 0
    w = np.array([r1 - r0 for r0, r1 in ranges], float)
    while pos < n:
        r0, r1 = ranges[rng.choice(len(ranges), p=w / w.sum())]
        L = min(int(rng.uniform(lo, hi) * SR), r1 - r0)
        s0 = int(rng.integers(r0, max(r0 + 1, r1 - L)))
        seg = src[s0:s0 + L].copy()
        k = min(xf, len(seg) // 2)
        if pos > 0:
            seg[:k] *= np.sqrt(np.linspace(0, 1, k))[:, None]
        seg[-k:] *= np.sqrt(np.linspace(1, 0, k))[:, None]
        out[pos:pos + len(seg)] += seg
        pos += len(seg) - k
    return out[:n]


def stereo_fix(x: np.ndarray, width: float, balance: bool) -> np.ndarray:
    """Narrow the side (M/S) and even out a slowly drifting L/R level imbalance (pitch-shifted music cues)."""
    if balance:
        w = SR // 2
        k = -(-len(x) // w); pad = np.zeros((k * w, 2)); pad[:len(x)] = x
        e = np.sqrt((pad.reshape(k, w, 2) ** 2).mean(1)) + 1e-6                 # per 0.5 s RMS of L and R
        ker = np.ones(5) / 5
        e = np.stack([np.convolve(e[:, c], ker, mode="same") for c in (0, 1)], 1)
        tgt = np.sqrt((e ** 2).mean(1, keepdims=True))
        g = np.clip(tgt / e, 0.35, 2.8)
        gi = np.stack([np.interp(np.arange(len(x)), np.arange(k) * w + w / 2, g[:, c]) for c in (0, 1)], 1)
        x = x * gi
    m = (x[:, 0] + x[:, 1]) / 2; s = (x[:, 0] - x[:, 1]) / 2 * width
    return np.stack([m + s, m - s], 1)


def pan_gains(p):
    th = (np.clip(p, -1, 1) + 1) * np.pi / 4
    return np.cos(th) * np.sqrt(2), np.sin(th) * np.sqrt(2)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("film"); ap.add_argument("sheet", type=Path); ap.add_argument("out", type=Path)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--verse-subs", type=Path, default=Path("audio/verse-subtitles.yaml"),
                    help="verse stems file (relative to the film) used for the ducking envelope; must match the cut's")
    a = ap.parse_args()
    if a.out.exists():
        sys.exit(f"refusing to overwrite {a.out}")
    film = ROOT / "films" / a.film
    cs = yaml.safe_load(a.sheet.read_text())
    fps = int(cs.get("fps", 24))
    shots, start, total = timeline(film, fps)
    n = total * (SR // fps)
    T = lambda anchor: start[anchor[0]] / fps + float(anchor[1])
    cache = {}

    def src(key: str, extra: str = "") -> np.ndarray:
        s = cs["sources"][key]
        af = ",".join(x for x in (s.get("filter", ""), extra) if x)
        ck = (s["file"], af)
        if ck not in cache:
            x = decode(film / s["file"], af)
            if s.get("stereo_fix"):
                x = stereo_fix(x, float(s["stereo_fix"].get("width", 0.5)), bool(s["stereo_fix"].get("balance", True)))
            cache[ck] = x
        return cache[ck]

    vs_path = a.verse_subs if a.verse_subs.is_absolute() else film / a.verse_subs
    act = verse_activity(film, shots, start, fps, n, vs_path)
    bed = np.zeros((n, 2))
    rep = {"film": a.film, "sheet": str(a.sheet), "total_frames": total, "samples": n, "layers": [], "events": []}
    for ly in cs.get("layers", []):
        pts = [(T(p[:2]), float(p[2]), float(p[3]) if len(p) > 3 else ly.get("ramp", 0.2)) for p in ly["gain"]]
        g = env_from_points(pts, None, n)
        if ly.get("duck_db"):
            g *= 10 ** (ly["duck_db"] * act / 20)
        t0 = min(p[0] for p in pts); i0 = int(t0 * SR)
        s_ = src(ly["src"], ly.get("filter", ""))
        if ly.get("shuffle"):
            x = shuffled(s_, n - i0, ly["shuffle"], int(ly["shuffle"].get("seed", 1)))
        else:
            x = looped(s_, n - i0, ly.get("loop_xfade", 2.0))
        if ly.get("stereo"):                                            # mono source -> decorrelated stereo
            st = ly["stereo"]; sh = dict(ly.get("shuffle") or {"seg": [6.0, 10.0], "xfade": 1.5})
            side = shuffled(s_, n - i0, sh, int(st.get("seed", 97))).mean(1)
            m = x.mean(1); wd = float(st.get("width", 0.6))
            # the side's level follows the mid's (100 ms RMS), so S/M stays = wd everywhere and L/R correlation
            # stays positive ((1-wd^2)/(1+wd^2)) even where the independent shuffle lands on a louder passage
            blk = 4800; k = -(-len(m) // blk)
            def rms(v):
                pv = np.zeros(k * blk); pv[:len(v)] = v
                r = np.sqrt((pv.reshape(k, blk) ** 2).mean(1)) + 1e-9
                return np.interp(np.arange(len(v)), np.arange(k) * blk + blk / 2, r)
            side = side * (rms(m) / rms(side))
            x = np.stack([m + wd * side, m - wd * side], 1) / np.sqrt(1 + wd * wd)
        if ly.get("pan_lfo"):
            pl = ly["pan_lfo"]; tt = np.arange(n - i0) / SR
            pos = float(pl.get("depth", 0.5)) * np.sin(2 * np.pi * float(pl.get("rate", 0.05)) * tt + float(pl.get("phase", 0.0)))
            gl, gr = pan_gains(pos); m = x.mean(1); sd = (x[:, 0] - x[:, 1]) / 2
            x = np.stack([m * gl + sd, m * gr - sd], 1)
        bed[i0:] += x * g[i0:, None]
        rep["layers"].append({"name": ly["name"], "from_s": round(t0, 3), "to_s": round(max(p[0] for p in pts), 3)})
    for ev in cs.get("events", []):
        x = src(ev["src"], ev.get("filter", ""))
        i_in, i_out = int(ev.get("in", 0) * SR), int(min(ev.get("out", len(x) / SR), len(x) / SR) * SR)
        x = x[i_in:i_out].copy()
        fi, fo = int(ev.get("fade_in", 0.005) * SR), int(ev.get("fade_out", 0.05) * SR)
        if fi: x[:fi] *= np.linspace(0, 1, fi)[:, None]
        if fo: x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        x *= 10 ** (ev.get("gain", 0) / 20)
        if "pan" in ev:
            gl, gr = pan_gains(float(ev["pan"])); m = x.mean(1); sd = (x[:, 0] - x[:, 1]) / 2
            x = np.stack([m * gl + sd, m * gr - sd], 1)
        t = T(ev["at"]); i = int(round(t * SR))
        j = min(n, i + len(x))
        seg = x[:j - i]
        if ev.get("duck_db"):
            seg = seg * (10 ** (ev["duck_db"] * act[i:j] / 20))[:, None]
        bed[i:j] += seg
        rep["events"].append({"name": ev.get("name", ev["src"]), "at_s": round(t, 3), "dur_s": round((j - i) / SR, 3)})
    vd = cs.get("voice_duck")
    if vd:                                                              # headroom for the narration / dialogue to come
        dk = np.zeros(n); rmp = float(vd.get("ramp", 0.5))
        for s0, o0, s1, o1 in vd["spans"]:
            a_, b_ = T([s0, o0]), T([s1, o1])
            tt = np.arange(n) / SR
            up = np.clip((tt - (a_ - rmp)) / rmp, 0, 1); dn = np.clip(((b_ + rmp) - tt) / rmp, 0, 1)
            dk = np.maximum(dk, np.minimum(up, dn))
        bed *= (10 ** (float(vd["db"]) * dk / 20))[:, None]
        rep["voice_duck_s"] = round(float((dk > 0.5).sum()) / SR, 1)
    bed *= 10 ** (cs.get("bed_gain_db", 0) / 20)
    peak = float(np.abs(bed).max())
    rep["bed_peak_dbfs"] = round(20 * np.log10(peak + 1e-12), 2)
    lim = 10 ** (cs.get("bed_peak_max_db", -3.0) / 20)
    if peak > lim:                                                      # look-ahead peak limiter (bed only)
        blk = 240                                                       # 5 ms blocks
        k = -(-n // blk)
        mag = np.zeros(k * blk); mag[:n] = np.abs(bed).max(1)
        need = np.minimum(1.0, lim / np.maximum(mag.reshape(k, blk).max(1), 1e-12))
        la = 2                                                           # 10 ms look-ahead / hold either side
        need = np.min(np.stack([np.roll(need, s) for s in range(-la, la + 1)]), 0)
        g = np.empty(k); acc = 1.0; rel = np.exp(-blk / (0.15 * SR))      # 150 ms release
        for i in range(k):
            acc = need[i] if need[i] < acc else 1 - (1 - acc) * rel
            g[i] = acc
        gs = np.interp(np.arange(n), np.arange(k) * blk + blk / 2, g)
        bed *= gs[:, None]
        rep["limited_s"] = round(float((g < 0.999).sum()) * blk / SR, 2)
        rep["max_reduction_db"] = round(float(20 * np.log10(g.min())), 2)
    floor = 10 ** (-80 / 20)                                             # never digital silence: tiny dither floor
    rng = np.random.default_rng(0)
    bed += rng.normal(0, floor, bed.shape)
    pcm = np.clip(bed, -1, 1).astype(np.float32)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(a.out)],
                   input=pcm.tobytes(), check=True)
    rep["verse_activity_s"] = round(float((act > 0.5).sum()) / SR, 1)
    if a.report:
        a.report.write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: rep[k] for k in ("total_frames", "samples", "bed_peak_dbfs", "verse_activity_s", "limited_s", "max_reduction_db") if k in rep}))


if __name__ == "__main__":
    main()
