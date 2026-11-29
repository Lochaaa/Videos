#!/usr/bin/env python3
"""Synthesize a soft tanpura drone (numpy only) tuned to a given Sa, for a film's sound bed.

Four strings plucked in the classic cycle Pa (mandra) - Sa - Sa - Sa (mandra, an octave below), each string ringing
on under the next. Each pluck is additive: harmonics 1..H with a slow per-harmonic decay, and the jawari "buzz" as a
bright formant that sweeps down through the harmonics while the string rings. A few pre-rendered variants per string,
slight detune between the two Sa strings, small timing/level humanisation, a gentle stereo spread.

Usage: tools/make_tanpura.py <out.wav> --sa 142.0 --seconds 140 [--cycle 5.2] [--ma] [--seed 7]
  --ma   tune the first string to Ma (4/3 below... i.e. mandra Ma = Sa*2/3) instead of Pa (Sa*3/4)
Writes 48 kHz stereo 24-bit WAV peaking at -6 dBFS, plus <out>.json with the settings.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np

SR = 48000
FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"


def pluck(f0: float, dur: float, rng: np.random.Generator, bright: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n) / SR
    H = int(min(48, 9000 / f0))
    out = np.zeros(n)
    sweep_from, sweep_to = rng.uniform(22, 30), rng.uniform(4, 7)          # jawari formant: harmonic index over time
    tau = rng.uniform(1.6, 2.4)
    centre = sweep_to + (sweep_from - sweep_to) * np.exp(-t / tau)
    width = 3.5
    att = 1 - np.exp(-t / 0.006)                                          # soft finger pluck
    for h in range(1, H + 1):
        fh = f0 * h * (1 + 0.00004 * h * h)                                # a hint of string stiffness
        base = (1.0 / h ** 1.15)
        decay = np.exp(-t / (7.5 / (1 + 0.06 * (h - 1))))
        jaw = 1 + 2.2 * bright * np.exp(-((h - centre) / width) ** 2)       # the buzz moving down the spectrum
        ph = rng.uniform(0, 2 * np.pi)
        beat = 1 + 0.004 * np.sin(2 * np.pi * rng.uniform(0.15, 0.4) * t + ph)
        out += base * decay * jaw * np.sin(2 * np.pi * fh * t * beat + ph)
    out *= att
    fade = int(0.4 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    return out / np.max(np.abs(out))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    ap.add_argument("--sa", type=float, required=True)
    ap.add_argument("--seconds", type=float, required=True)
    ap.add_argument("--cycle", type=float, default=5.2)
    ap.add_argument("--ma", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    if a.out.exists():
        raise SystemExit(f"refusing to overwrite {a.out}")
    rng = np.random.default_rng(a.seed)
    sa = a.sa
    first = sa * (2 / 3 if a.ma else 3 / 4)
    strings = [("first", first, 0.80, -0.25), ("sa1", sa, 0.62, 0.15), ("sa2", sa * 1.0007, 0.62, 0.30), ("kharaj", sa / 2, 0.95, -0.10)]
    ring = 9.0
    variants = {name: [pluck(f, ring, rng) for _ in range(3)] for name, f, _, _ in strings}
    n = int(a.seconds * SR)
    L = np.zeros(n + int((ring + a.cycle + 1) * SR)); R = np.zeros_like(L)
    offs = [0.0, 0.30, 0.52, 0.74]                                         # pluck positions within the cycle (fraction)
    t0 = 0.0
    while t0 < a.seconds - 0.1:
        for (name, f, g, pan), o in zip(strings, offs):
            ts = t0 + o * a.cycle + rng.normal(0, 0.025)
            k = max(0, int(ts * SR))
            v = variants[name][rng.integers(0, 3)] * g * rng.uniform(0.9, 1.05)
            seg = slice(k, k + len(v))
            L[seg] += v * np.sqrt((1 - pan) / 2) * 1.2
            R[seg] += v * np.sqrt((1 + pan) / 2) * 1.2
        t0 += a.cycle * rng.uniform(0.98, 1.02)
    y = np.stack([L[:n], R[:n]], 1)
    fin = int(2.0 * SR)
    y[:fin] *= np.linspace(0, 1, fin)[:, None]
    y[-fin:] *= np.linspace(1, 0, fin)[:, None]
    y *= 10 ** (-6 / 20) / np.max(np.abs(y))
    pcm = (np.clip(y, -1, 1) * (2 ** 23 - 1)).astype("<i4")
    raw = np.zeros((n, 2, 3), np.uint8)
    b = pcm.view(np.uint8).reshape(n, 2, 4)
    raw[:] = b[:, :, :3]
    # warm it: gentle 2-pole low-pass at 3.5 kHz
    subprocess.run([FF, "-v", "error", "-y", "-f", "s24le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "lowpass=f=3500:p=2",
                    "-c:a", "pcm_s24le", str(a.out)],
                   input=raw.tobytes(), check=True)
    a.out.with_suffix(".json").write_text(json.dumps({"sa_hz": sa, "first_string": "Ma" if a.ma else "Pa", "first_hz": first,
                                                       "kharaj_hz": sa / 2, "cycle_s": a.cycle, "seconds": a.seconds,
                                                       "seed": a.seed, "peak_dbfs": -6}, indent=1) + "\n")
    print(a.out, n / SR, "s")


if __name__ == "__main__":
    main()
