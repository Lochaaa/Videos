#!/usr/bin/env python3
"""Swap a cut's narration stem for a re-voiced one with the SAME timing, keep everything else.

Use when the director takes an exported voice stem (renders/voice-stem-<base>.wav/.mp3, full cut length), re-voices it
outside (voice changer, new TTS voice) and hands back one file of the same length. The new file is placed at t=0;
each narration line span of the base render (render-<base>.json) is gain-matched to the base stem's loudness in that
span (short ramps between spans), so the balance against the bed stays as approved. The bed is the base render's
bed-me (ambience/music/sfx with the voice duck already on these spans); verses are added by assemble_cut as before.

  python3 tools/swap_voice_stem.py mudhal-alvars v031-te4 v031-te5 <new.mp3> [--check]

Writes renders/voice-stem-<new>.wav, bed-<new>.wav, subs-<new>.srt (copy of the base subtitles: same words, same
timing) and render-<new>.json. Prints the assemble_cut commands; it does not run them.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
RAMP = 0.08


def decode(p: Path, af: str = "") -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(p)] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def lufs(x: np.ndarray) -> float:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(re.findall(r"\n\s+I:\s+(-?[\d.]+) LUFS", r.stderr.decode())[-1])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film"); ap.add_argument("base"); ap.add_argument("version"); ap.add_argument("new_audio", type=Path)
    ap.add_argument("--track", default="te-narration")
    ap.add_argument("--max-gain", type=float, default=4.0, help="refuse per-line gains larger than this (dB)")
    ap.add_argument("--check", action="store_true", help="measure and report only, write nothing")
    a = ap.parse_args()
    F = ROOT / "films" / a.film
    vdir = F / "audio" / "voice" / a.track / "renders"
    base = json.loads((vdir / f"render-{a.base}.json").read_text())
    if (vdir / f"render-{a.version}.json").exists():
        sys.exit(f"render-{a.version}.json exists: pick a new version (never overwrite)")
    old = decode(F / base["stem"])
    me = decode(vdir / f"bed-me-{a.base}.wav")
    n = min(len(old), len(me))
    new = decode(a.new_audio, "highpass=f=70")
    if abs(len(new) - n) > SR * 0.05:
        sys.exit(f"length mismatch: new {len(new) / SR:.2f}s vs cut {n / SR:.2f}s (this tool needs the same timing)")
    new = np.pad(new, ((0, max(0, n - len(new))), (0, 0)))[:n]
    old = old[:n]

    spans = sorted((l["start"], l["end"], l["line"]) for l in base["lines"])
    gain = np.ones(n, np.float32)
    rep = []
    for i, (s, e, lid) in enumerate(spans):
        i0, i1 = max(0, int(s * SR)), min(n, int(e * SR))
        lo, ln = lufs(old[i0:i1]), lufs(new[i0:i1])
        g = lo - ln
        if abs(g) > a.max_gain:
            sys.exit(f"{lid}: gain {g:+.1f} dB > {a.max_gain} dB, check the file")
        # region for this gain: from the midpoint with the previous span to the midpoint with the next one
        a0 = 0 if i == 0 else int((spans[i - 1][1] + s) / 2 * SR)
        a1 = n if i == len(spans) - 1 else int((e + spans[i + 1][0]) / 2 * SR)
        gain[a0:a1] = 10 ** (g / 20)
        rep.append({"line": lid, "start": s, "end": e, "base_lufs": lo, "new_lufs": ln, "gain_db": round(g, 2)})
        print(f"{lid} {s:7.2f}-{e:7.2f}  base {lo:6.1f}  new {ln:6.1f}  gain {g:+.1f} dB")
    k = int(RAMP * SR)
    if k > 1:                                         # smooth the gain steps (they sit in the gaps between lines)
        gain = np.convolve(np.pad(gain, (k // 2, k - k // 2 - 1), mode="edge"), np.ones(k) / k, mode="valid").astype(np.float32)
    stem = new * gain[:, None]
    # peak limit like the base stems (voice_track.render loudnorm TP=-2): a few plosives must not scale the whole mix down
    stem = np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
         "alimiter=limit=0.794:attack=2:release=40:level=disabled:latency=1", "-f", "f32le", "-"],
        input=stem.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:n]
    stem = np.pad(stem, ((0, n - len(stem)), (0, 0)))
    print(f"stem peak after limit {np.abs(stem).max():.3f}")
    if a.check:
        return
    mix = me[:n] + stem
    peak = float(np.abs(mix).max())
    overs = int((np.abs(mix) > 0.89).any(1).sum())
    print(f"mix peak {peak:.3f}, {overs} samples over 0.89")
    if peak > 0.89:                                   # same 0.89 headroom as voice_track.render, but limit the few overs
        mix = np.frombuffer(subprocess.run(           # instead of turning the whole film down
            ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af",
             "alimiter=limit=0.87:attack=2:release=40:level=disabled:latency=1", "-f", "f32le", "-"],
            input=mix.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)[:n]
        mix = np.pad(mix, ((0, n - len(mix)), (0, 0)))
        peak = float(np.abs(mix).max())
        if peak > 0.89:
            mix *= 0.89 / peak
    stem_p, bed_p = vdir / f"voice-stem-{a.version}.wav", vdir / f"bed-{a.version}.wav"
    for path, arr in ((stem_p, stem), (bed_p, mix)):
        subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le",
                        str(path)], input=arr.astype(np.float32).tobytes(), check=True)
    subs = vdir / f"subs-{a.version}.srt"
    shutil.copyfile(F / base["subs"], subs)
    out = {"version": a.version, "base_render": a.base, "base_cut": base["base_cut"], "track": a.track,
           "new_audio": str(a.new_audio.resolve().relative_to(F)) if a.new_audio.resolve().is_relative_to(F) else str(a.new_audio),
           "method": "same-timing voice swap (tools/swap_voice_stem.py): new file at t=0, per-line gain to base loudness, "
                     f"base bed-me-{a.base}.wav, mix peak {peak:.3f} after limit ({overs} samples were over 0.89)",
           "verse_subs": base["verse_subs"], "lines": rep, "bed": str(bed_p.relative_to(F)), "stem": str(stem_p.relative_to(F)),
           "subs": str(subs.relative_to(F))}
    (vdir / f"render-{a.version}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    common = f"--bed {bed_p} --master-db 1.0 --verse-subs {base['verse_subs']} --fade-out 1.5"
    print(f"\nwrote {stem_p.name}, {bed_p.name}, {subs.name}, render-{a.version}.json\nassemble:")
    print(f"  python3 tools/assemble_cut.py {a.film} {a.version} {common} --subs-srt {subs} --subs-font 'Kohinoor Telugu'")
    print(f"  python3 tools/assemble_cut.py {a.film} {a.version}-clean {common} --no-captions")


if __name__ == "__main__":
    main()
