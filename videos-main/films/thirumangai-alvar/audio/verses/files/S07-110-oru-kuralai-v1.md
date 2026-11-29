# S07-110-oru-kuralai-v1

§7, the Thadalan hymn (Periya Thirumozhi 3.4.1, Oru kuralai ... Kazhicheerama Vinnagare), slot S07-110..S07-150 (verse_audio on S07-110). Director 2026-11-23: "use this one in section 7 at tadalan idol". (WhatsApp Ptt (2).ogg is byte-identical to (1) and was not used.)

- Source: `films/thirumangai-alvar/audio/verses/incoming/WhatsApp Ptt Nov 23 2026 (1).ogg` (sha1 cf4fda0fb4034e149df502c42fdb2f8fb3cff7d0), 31.794 s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I -17.7 LUFS, LRA 1.8 LU, true peak 1.7 dBTP, sample peak 1.73 dBFS,
  201 samples at full scale; sustained voice 2.74-30.24 s.
- Output: `films/thirumangai-alvar/audio/verses/files/S07-110-oru-kuralai-v1.wav`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept 2.620-30.590 s of the source (0.12 s before the first sustained
   voice, 0.35 s after the last), 20 ms fade-in at the very start, 0.25 s fade-out at the very end
   (both inside the kept silence).
2. Light declip: 29 clipped runs (|x| >= 0.95, 298 samples in all; 0 left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass 70 Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain +1.60 dB to -16.3 LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at -1.5 dBTP (5 ms look-ahead, 80 ms release; deepest gain reduction
   -5.31 dB; more than 1 dB on 2.6% of the file: the loudest attacks only).
No noise reduction (noise floor between phrases -59.3 dBFS, -91.7 dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| 27.970 s | -16.3 LUFS | 1.3 LU | -1.5 dBTP | -1.51 dBFS | 0 | 0.120 s | 27.635 s |

## Notes
- An isolated knock (a ~40 ms clipped pop, source 2.185-2.225 s, 0.5 s before the singing starts) lies outside the
  kept part (it is leading noise, not singing).
- Two clipped attacks inside the singing (source 13.21-13.24 s and its neighbours) are declipped and limited.
- `WhatsApp Ptt Nov 23 2026 (2).ogg` is byte-identical to (1) (same sha1); not used.
