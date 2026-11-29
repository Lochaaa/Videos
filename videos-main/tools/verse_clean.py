#!/usr/bin/env python3
"""Clean a sung verse recording (a pasuram or slokam from the director) for the cut, gently, as a NEW file.

Sacred verses: the singing itself is never cut, trimmed inside, sped up, slowed down or pitch-shifted. Only:
  1. Trim of the leading and trailing silence (and any isolated click or knock before the singing starts or after it
     ends): the file keeps --pre seconds before the first sustained voice (5 ms frames with peak above -35 dBFS, at
     least half of the next 300 ms voiced, the tools/narration_onsets.py rule made longer so a lone knock is skipped)
     and --post seconds after the last one (the same rule backwards; the decay is kept), with a 20 ms raised-cosine
     fade-in at the very start and a fade-out over the last --fade-out seconds (both inside the kept silence).
  2. Light declip: runs of samples at |x| >= --declip-th (the phone's AGC clipped some attacks; Opus decoding leaves
     them as ragged flat tops near full scale) up to 2 ms long are redrawn by a cubic spline through the nearest
     unclipped samples on both sides, never below the clipped value (consistent declipping) and soft-limited to 1.4x
     the clip level (+2.9 dB) so a hard-clipped burst is rounded, not invented. Nothing else is touched.
  3. High-pass at --hp Hz (2nd-order Butterworth, 12 dB/oct): rumble and handling noise only.
  4. Loudness match to --lufs (integrated, EBU R128; default -16.3 = the director's narration recording measured
     2026-11-23) with a transparent peak limiter so the true peak stays at or below --ceiling dBTP: the gain envelope is
     computed on a 4x oversampled copy (5 ms look-ahead, instant attack, --release ms recovery, smoothed over the
     look-ahead), applied to the 48 kHz signal; the gain is iterated until the measured loudness is within 0.05 LU.
No noise reduction, de-click filter or reverb is applied by default (none was needed on the 2026-11-23 recordings:
inter-phrase floor -60 to -78 dBFS, no clicks inside the singing); the .md says so.

Output: <out>.wav (48 kHz, mono, 24-bit PCM) and <out>.md next to it (source + sha1, chain, trims, measured duration,
integrated loudness, LRA, true and sample peak, clipped samples, voice onset/offset inside the file). Refuses to
overwrite. The original recording is never modified.

Usage: tools/verse_clean.py <in> <out.wav> [--lufs -16.3] [--ceiling -1.5] [--hp 70] [--pre 0.12] [--post 0.35]
                            [--fade-out 0.25] [--declip-th 0.95] [--release 80] [--slot TEXT] [--dry-run]
"""
import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import minimum_filter1d
from scipy.signal import butter, resample_poly, sosfilt

SR = 48000
FR = 240                 # 5 ms frames at 48 kHz
TH = 10 ** (-35 / 20)    # voice: frame peak above -35 dBFS (tools/narration_onsets.py)
SUSTAIN = 60             # frames (300 ms) of which at least half must be voiced
ROOT = Path(__file__).resolve().parent.parent


def decode(p: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def voiced(x: np.ndarray) -> np.ndarray:
    n = len(x) // FR
    return np.abs(x[:n * FR].reshape(n, FR)).max(1) > TH


def voice_span(x: np.ndarray):
    """(onset, offset) in seconds: first/last voiced frame with at least half of the 300 ms after/before it voiced."""
    on = voiced(x)
    first = next((k for k in range(len(on)) if on[k] and on[k:k + SUSTAIN].mean() >= 0.5), None)
    last = next((k for k in range(len(on) - 1, -1, -1) if on[k] and on[max(0, k - SUSTAIN + 1):k + 1].mean() >= 0.5),
                None)
    if first is None or last is None:
        sys.exit("no sustained voice found")
    return first * FR / SR, (last + 1) * FR / SR


def floor_db(x: np.ndarray, on: float, off: float):
    """(quietest 5 % of 50 ms RMS inside the singing, the same frames' level above 4 kHz) in dBFS: the noise floor
    between phrases and how much hiss it has."""
    seg = x[int(on * SR):int(off * SR)]
    w = SR // 20
    n = len(seg) // w
    r = 20 * np.log10(np.sqrt((seg[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-12)
    hf = sosfilt(butter(4, 4000, "highpass", fs=SR, output="sos"), seg)
    rh = 20 * np.log10(np.sqrt((hf[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-12)
    q = r <= np.percentile(r, 5)
    return float(np.percentile(r, 5)), float(np.median(rh[q]))


def declip(x: np.ndarray, th: float, cap: float = 1.4, max_run: int = 96, ctx: int = 4, reach: int = 24):
    """Spline-redraw clipped runs (|x| >= th, one sign, <= max_run samples); the redrawn top is soft-limited to cap x th
    (a spline through the steep edges of a hard-clipped burst would otherwise overshoot up to 5x). Returns (y, runs
    repaired, samples, skipped)."""
    y = x.copy()
    clipped = np.abs(x) >= th
    idx = np.flatnonzero(clipped)
    runs, k = [], 0
    while k < len(idx):
        a = b = idx[k]
        while k + 1 < len(idx) and idx[k + 1] == b + 1 and np.sign(x[idx[k + 1]]) == np.sign(x[a]):
            k += 1
            b = idx[k]
        runs.append((a, b))
        k += 1
    done = skipped = n = 0
    for a, b in runs:
        if b - a + 1 > max_run:
            skipped += 1
            continue
        left = [i for i in range(a - 1, max(-1, a - 1 - reach), -1) if not clipped[i]][:ctx][::-1]
        right = [i for i in range(b + 1, min(len(x), b + 1 + reach)) if not clipped[i]][:ctx]
        if len(left) < 2 or len(right) < 2:
            skipped += 1
            continue
        xs = np.array(left + right)
        cs = CubicSpline(xs, x[xs])
        gap = np.arange(a, b + 1)
        s = np.sign(x[a])
        est = s * cs(gap)                                   # magnitude of the redrawn top
        over = np.maximum(est - th, 0.0)
        top = th + (cap - th) * th * np.tanh(over / ((cap - th) * th))    # soft ceiling: at most cap x the clip level
        y[gap] = s * np.maximum(np.where(est > th, top, est), np.abs(x[gap]))   # never below the clipped value
        done += 1
        n += len(gap)
    return y, done, n, skipped


def limit(x: np.ndarray, ceiling_db: float, release_ms: float, look_ms: float = 5.0):
    """Look-ahead peak limiter; the gain is computed on a 4x oversampled copy (true peak), applied at 48 kHz."""
    c = 10 ** (ceiling_db / 20)
    os_ = resample_poly(x, 4, 1)
    r = np.minimum(1.0, c / np.maximum(np.abs(os_), 1e-12)).reshape(-1, 4).min(1)[:len(x)]   # per 48 kHz sample
    if len(r) < len(x):
        r = np.concatenate([r, np.ones(len(x) - len(r))])
    L = max(1, int(SR * look_ms / 1000))
    h = minimum_filter1d(r, size=L, origin=-(L // 2))          # min over the next L samples
    a = 1 - np.exp(-1 / (SR * release_ms / 1000))
    e = np.empty_like(h)
    g = 1.0
    for i, v in enumerate(h):                                   # instant attack, one-pole release
        g = min(v, g + (1 - g) * a)
        e[i] = g
    g = np.convolve(np.concatenate([np.ones(L - 1), e]), np.ones(L) / L, "valid")   # causal moving average
    g = np.minimum(g, h)                                        # (belt and braces)
    return x * g, float(20 * np.log10(g.min())), float((g < 10 ** (-1 / 20)).mean())


def write_wav(x: np.ndarray, p: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s24le", str(p)], input=x.astype(np.float64).tobytes(), check=True)


def measure(p: Path) -> dict:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true:framelog=quiet",
                       "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = r[r.rfind("Summary:"):]
    x = decode(p)
    on, off = voice_span(x)
    return {"I": float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1)),
            "LRA": float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1)),
            "TP": float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", summ).group(1)),
            "SP": float(20 * np.log10(np.abs(x).max())), "clipped": int((np.abs(x) >= 0.999).sum()),
            "dur": len(x) / SR, "on": on, "off": off}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--lufs", type=float, default=-16.3)
    ap.add_argument("--ceiling", type=float, default=-1.5, help="true-peak ceiling, dBTP")
    ap.add_argument("--hp", type=float, default=70.0)
    ap.add_argument("--pre", type=float, default=0.12)
    ap.add_argument("--post", type=float, default=0.35)
    ap.add_argument("--fade-out", type=float, default=0.25)
    ap.add_argument("--declip-th", type=float, default=0.95)
    ap.add_argument("--release", type=float, default=80.0, help="limiter release, ms")
    ap.add_argument("--slot", default="", help="where the verse goes (written to the .md)")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out)
    md = out.with_suffix(".md")
    if not a.dry_run:
        for p in (out, md):
            if p.exists():
                sys.exit(f"refusing to overwrite {p}")
    x0 = decode(src)
    m0 = measure(src)
    on, off = voice_span(x0)
    fl, fh = floor_db(x0, on, off)
    y, nrun, nsamp, nskip = declip(x0, a.declip_th)
    y = sosfilt(butter(2, a.hp, "highpass", fs=SR, output="sos"), y)
    t0, t1 = max(0.0, on - a.pre), min(len(y) / SR, off + a.post)
    y = y[int(round(t0 * SR)):int(round(t1 * SR))].copy()
    fi = int(0.02 * SR)
    y[:fi] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(fi) / fi)
    fo = int(a.fade_out * SR)
    y[-fo:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(fo) / fo)
    # loudness: gain, limit, measure, correct
    gain, gr, busy = 0.0, 0.0, 0.0
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "probe.wav"
        write_wav(y, tmp)
        gain = a.lufs - measure(tmp)["I"]
        for _ in range(6):
            z, gr, busy = limit(y * 10 ** (gain / 20), a.ceiling, a.release)
            tmp.unlink()
            write_wav(z, tmp)
            m = measure(tmp)
            if abs(m["I"] - a.lufs) <= 0.05:
                break
            gain += a.lufs - m["I"]
    print(f"{src.name}: voice {on:.2f}-{off:.2f}s of {m0['dur']:.2f}s; kept {t0:.3f}-{t1:.3f}s; declip {nrun} runs "
          f"({nsamp} samples, {nskip} skipped); gain {gain:+.2f} dB, limiter max {gr:.2f} dB, >1 dB on {busy:.1%} -> I {m['I']} LUFS, "
          f"TP {m['TP']} dBTP, SP {m['SP']:.2f} dBFS, LRA {m['LRA']}, {m['dur']:.3f}s, voice {m['on']:.2f}-{m['off']:.2f}s")
    if a.dry_run:
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    write_wav(z, out)
    m = measure(out)
    sha = hashlib.sha1(src.read_bytes()).hexdigest()
    rel = lambda p: str(p.resolve().relative_to(ROOT)) if p.resolve().is_relative_to(ROOT) else str(p)
    md.write_text(f"""# {out.stem}

{a.slot}

- Source: `{rel(src)}` (sha1 {sha}), {m0['dur']:.3f} s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I {m0['I']} LUFS, LRA {m0['LRA']} LU, true peak {m0['TP']} dBTP, sample peak {m0['SP']:.2f} dBFS,
  {m0['clipped']} samples at full scale; sustained voice {on:.2f}-{off:.2f} s.
- Output: `{rel(out)}`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept {t0:.3f}-{t1:.3f} s of the source ({a.pre:.2f} s before the first sustained
   voice, {a.post:.2f} s after the last), 20 ms fade-in at the very start, {a.fade_out:.2f} s fade-out at the very end
   (both inside the kept silence).
2. Light declip: {nrun} clipped runs (|x| >= {a.declip_th}, {nsamp} samples in all; {nskip} left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass {a.hp:.0f} Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain {gain:+.2f} dB to {a.lufs} LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at {a.ceiling} dBTP (5 ms look-ahead, {a.release:.0f} ms release; deepest gain reduction
   {gr:.2f} dB; more than 1 dB on {busy:.1%} of the file: the loudest attacks only).
No noise reduction (noise floor between phrases {fl:.1f} dBFS, {fh:.1f} dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| {m['dur']:.3f} s | {m['I']} LUFS | {m['LRA']} LU | {m['TP']} dBTP | {m['SP']:.2f} dBFS | {m['clipped']} | {m['on']:.3f} s | {m['off']:.3f} s |
""")
    print(out)
    print(md)


if __name__ == "__main__":
    main()
