#!/usr/bin/env python3
"""Clean one verse recording into a stem, keeping the voice itself untouched.

Chain (all optional except the fades and the loudness gain):
  gentle high-pass (2-pole Butterworth) for rumble
  -> light FFT noise reduction (afftdn), noise profile learned from a quiet stretch of the same recording
  -> mute a head click (everything before --mute-head is silenced, then a short fade-in)
  -> short fade-in / fade-out at the recording's start and end
  -> one static gain to the loudness target (no compression, no limiting).
The output keeps the recording's own timeline sample for sample (same length, zero lag), so the
`audio_in`/`audio_out` times in shots.yaml stay valid. A JSON sidecar records the parameters, the
measured loudness before/after and the sung phrases (silencedetect -35 dB, 0.25 s on the source).

Usage:
  tools/clean_verse.py <in.m4a> <out.wav> [--hp 60] [--nr 6 --noise A B] [--mute-head 0.37]
                       [--fade-in 0.02] [--fade-out 0.03] [--target -16]
Never overwrites: refuses if <out.wav> or its sidecar exists.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

FF = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
SR = 48000


def ff(args, **kw):
    return subprocess.run([FF, "-hide_banner", "-nostats", *args], capture_output=True, text=True, **kw)


def loudness(path) -> dict:
    err = ff(["-i", str(path), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"]).stderr
    summ = err[err.rfind("Summary:"):]
    get = lambda pat: float(re.search(pat, summ).group(1))
    return {"I_lufs": get(r"I:\s+(-?[\d.]+) LUFS"), "LRA_lu": get(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak_dbtp": get(r"True peak:\s+Peak:\s+(-?[\d.]+) dBFS")}


def phrases(path, noise_db=-35, min_sil=0.25) -> list:
    err = ff(["-i", str(path), "-af", f"silencedetect=n={noise_db}dB:d={min_sil}", "-f", "null", "-"]).stderr
    ev = [(m.group(1), float(m.group(2))) for m in re.finditer(r"silence_(start|end): (-?[\d.]+)", err)]
    out, t = [], 0.0
    for kind, v in ev:
        if kind == "start":
            if v - t > 0.05:
                out.append([round(t, 3), round(v, 3)])
        else:
            t = v
    return out


def pcm(path) -> np.ndarray:
    raw = subprocess.run([FF, "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--hp", type=float, default=60.0, help="high-pass corner in Hz (0 = off)")
    ap.add_argument("--nr", type=float, default=0.0, help="afftdn noise reduction in dB (0 = off)")
    ap.add_argument("--noise", type=float, nargs=2, metavar=("A", "B"), help="quiet stretch (s) to learn the noise from")
    ap.add_argument("--mute-head", type=float, default=0.0, help="silence everything before this time (s), e.g. a click")
    ap.add_argument("--fade-in", type=float, default=0.02)
    ap.add_argument("--fade-out", type=float, default=0.03)
    ap.add_argument("--target", type=float, default=-16.0, help="integrated loudness target, LUFS")
    a = ap.parse_args()

    side = a.out.with_suffix(".json")
    for p in (a.out, side):
        if p.exists():
            sys.exit(f"refusing to overwrite {p}")
    src = pcm(a.src)
    n = len(src)
    dur = n / SR

    def build(comp: int) -> list:
        chain = []
        if a.hp > 0:
            chain.append(f"highpass=f={a.hp}:p=2")
        if a.nr > 0:
            if not a.noise:
                sys.exit("--nr needs --noise A B (a quiet stretch to learn the noise profile from)")
            # afftdn delays its output (25 ms at 48 kHz in ffmpeg 9) but keeps the length: pad the tail by the
            # measured latency, then drop that many samples at the head, so the stem stays sample-aligned
            if comp:
                chain.append(f"apad=pad_len={comp}")
            chain.append(f"asendcmd=c='{a.noise[0]} afftdn sn start\\; {a.noise[1]} afftdn sn stop'")
            chain.append(f"afftdn=nr={a.nr}:nf=-50:tn=0")
            if comp:
                chain.append(f"atrim=start_sample={comp},asetpts=PTS-STARTPTS")
        chain.append(f"afade=t=in:st={a.mute_head}:d={a.fade_in}")          # afade-in also silences everything before st
        chain.append(f"afade=t=out:st={dur - a.fade_out:.6f}:d={a.fade_out}")
        return chain

    def lag_of(y: np.ndarray) -> int:
        seg = slice(int(1.0 * SR), int(min(dur - 0.5, 9.0) * SR))
        p, q = src[seg].mean(1), y[seg].mean(1)
        c = np.fft.irfft(np.fft.rfft(q, 2 * len(q)) * np.conj(np.fft.rfft(p, 2 * len(p))))
        k = int(np.argmax(np.abs(c)))
        return k if k < len(p) else k - 2 * len(p)

    with tempfile.TemporaryDirectory() as td:
        pre = Path(td) / "pre.wav"
        comp = 0
        for _ in range(2):
            chain = build(comp)
            r = ff(["-y", "-i", str(a.src), "-af", ",".join(chain), "-ar", str(SR), "-c:a", "pcm_f32le", str(pre)])
            if r.returncode:
                sys.exit(r.stderr)
            lg = lag_of(pcm(pre))
            if a.nr > 0 and comp == 0 and lg > 8:
                comp = lg            # measured latency of the NR stage; rebuild once with compensation
                continue
            break
        before = loudness(a.src)
        mid = loudness(pre)
        gain = a.target - mid["I_lufs"]
        a.out.parent.mkdir(parents=True, exist_ok=True)
        r = ff(["-i", str(pre), "-af", f"volume={gain:.3f}dB", "-c:a", "pcm_s24le", "-ar", str(SR), str(a.out)])
        if r.returncode:
            sys.exit(r.stderr)
    after = loudness(a.out)
    out = pcm(a.out)
    # timeline check: same length and no lag against the source (cross-correlation on the voiced part).
    # A few tens of samples are the high-pass's phase response, not a delay.
    lag = lag_of(out)
    rep = {
        "source": str(a.src), "stem": str(a.out), "samples": len(out), "source_samples": n, "duration_s": round(dur, 4),
        "lag_samples": lag, "nr_latency_compensated_samples": comp,
        "filter_chain": ",".join(chain) + f",volume={gain:.3f}dB",
        "params": {"highpass_hz": a.hp, "nr_db": a.nr, "noise_profile_s": a.noise, "mute_head_s": a.mute_head,
                   "fade_in_s": a.fade_in, "fade_out_s": a.fade_out, "target_lufs": a.target},
        "gain_db": round(gain, 2), "loudness_source": before, "loudness_stem": after,
        "sung_phrases_s": phrases(a.src),
    }
    side.write_text(json.dumps(rep, indent=2) + "\n")
    print(json.dumps({k: rep[k] for k in ("stem", "samples", "source_samples", "lag_samples", "gain_db",
                                          "loudness_source", "loudness_stem")}, indent=1))
    if len(out) != n or abs(lag) > 48:           # > 1 ms would be a real delay (the 60 Hz high-pass alone reads -3..-23)
        sys.exit("TIMELINE CHANGED: stem length or lag differs from the source")
    if after["true_peak_dbtp"] > -1.0:
        print(f"WARNING: true peak {after['true_peak_dbtp']} dBTP above -1 dBTP", file=sys.stderr)


if __name__ == "__main__":
    main()
