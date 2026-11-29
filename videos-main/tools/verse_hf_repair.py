#!/usr/bin/env python3
"""Repair short high-frequency crackles / clicks in a sung verse (phone recordings: AGC clipping, PTT clicks).

Usage: python3 tools/verse_hf_repair.py in.wav out.wav [--hf 4000] [--jump 14] [--max-ms 120] [--force T0:T1 ...]

Detection (STFT, 20 ms frames, 5 ms hop): a frame is suspect when its energy above 6 kHz, relative to its own
200-3000 Hz energy, jumps more than --jump dB above the running median of that ratio over +-0.25 s, and the event is
short (<= --max-ms). Sustained sibilants (longer than --max-ms) are left alone.
Repair: inside each event (padded 10 ms) the magnitude of every bin above --hf Hz is scaled down to the median
magnitude of the same bin over the 0.25 s around the event (never up); phase and everything below --hf are kept,
the gain is smoothed over 3 frames so there is no edge. Nothing is cut, moved, sped up or pitch-shifted.
Never overwrites. Prints every repaired event (time, length, reduction).
"""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("dst")
ap.add_argument("--hf", type=float, default=4000.0)
ap.add_argument("--jump", type=float, default=14.0)
ap.add_argument("--max-ms", type=float, default=120.0)
ap.add_argument("--force", action="append", default=[], metavar="T0:T1",
                help="also repair this window (seconds), e.g. a clipped attack the detector only partly caught")
a = ap.parse_args()
if Path(a.dst).exists():
    sys.exit(f"refusing to overwrite {a.dst}")
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.src, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
N, H = 960, 240
win = np.hanning(N)
pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
nfr = (len(pad) - N) // H + 1
F = np.stack([np.fft.rfft(pad[i * H:i * H + N] * win) for i in range(nfr)])
fq = np.fft.rfftfreq(N, 1 / SR)
P = np.abs(F) ** 2
hf = 10 * np.log10(P[:, fq > 6000].sum(1) + 1e-14)
lf = 10 * np.log10(P[:, (fq > 200) & (fq < 3000)].sum(1) + 1e-14)
rel = hf - lf
k = int(0.25 * SR / H)
med = np.array([np.median(rel[max(0, i - k):i + k + 1]) for i in range(nfr)])
active = hf > hf.max() - 40
sus = (rel - med > a.jump) & active
events, i = [], 0
while i < nfr:
    if sus[i]:
        j = i
        while j < nfr and sus[j]:
            j += 1
        if (j - i) * H / SR * 1000 <= a.max_ms:
            events.append((i, j))
        i = j
    else:
        i += 1
for w_ in a.force:
    t0, t1 = (float(v) for v in w_.split(":"))
    events.append((max(0, int((t0 * SR + N) / H)), min(nfr, int((t1 * SR + N) / H) + 1)))
G = np.ones(F.shape)
hb = fq > a.hf
for i, j in events:
    i0, j0 = max(0, i - 2), min(nfr, j + 2)
    ctx = np.r_[max(0, i0 - k):i0, j0:min(nfr, j0 + k)]
    ref = np.median(np.abs(F[ctx][:, hb]), axis=0) if len(ctx) else None
    for f in range(i0, j0):
        mag = np.abs(F[f, hb])
        G[f, hb] = np.minimum(1.0, ref / np.maximum(mag, 1e-12))
for c in range(G.shape[1]):     # smooth the gain over time so there is no edge
    G[:, c] = np.minimum(G[:, c], np.convolve(G[:, c], np.ones(3) / 3, "same"))
Y = F * G
out = np.zeros(len(pad)); norm = np.zeros(len(pad))
for f in range(nfr):
    out[f * H:f * H + N] += np.fft.irfft(Y[f], N) * win
    norm[f * H:f * H + N] += win ** 2
y = (out / np.maximum(norm, 1e-9))[N:N + len(x)]
subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_s24le", a.dst],
               input=y.astype(np.float64).tobytes(), check=True)
for i, j in events:
    red = 20 * np.log10(np.mean(np.abs(Y[i:j][:, hb])) / max(np.mean(np.abs(F[i:j][:, hb])), 1e-12))
    print(f"  repaired {(i * H - N) / SR:6.2f}s  {(j - i) * H / SR * 1000:4.0f} ms  HF {red:+.1f} dB")
print(f"{a.dst}: {len(events)} events; max diff below {a.hf:.0f} Hz should be ~0")
