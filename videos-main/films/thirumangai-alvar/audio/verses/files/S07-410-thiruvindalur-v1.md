# S07-410-thiruvindalur-v1

§7, Thiruvindalur, the shut door (Periya Thirumozhi 4.9 ... Vazhndhe pom neere), slot S07-410..S07-440 (verse_audio on S07-410). Director 2026-11-23: "use this one in section 6 when alvar doesnt have darshan" (the no-darshan song is in §7).

- Source: `films/thirumangai-alvar/audio/verses/incoming/WhatsApp Ptt Nov 23 2026 (4).ogg` (sha1 d0a0f22d21aae21008d417ff584e4fb738d04349), 24.634 s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I -17.9 LUFS, LRA 2.2 LU, true peak 0.0 dBTP, sample peak 0.01 dBFS,
  6 samples at full scale; sustained voice 2.24-24.00 s.
- Output: `films/thirumangai-alvar/audio/verses/files/S07-410-thiruvindalur-v1.wav`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept 2.120-24.345 s of the source (0.12 s before the first sustained
   voice, 0.35 s after the last), 20 ms fade-in at the very start, 0.25 s fade-out at the very end
   (both inside the kept silence).
2. Light declip: 4 clipped runs (|x| >= 0.95, 35 samples in all; 0 left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass 70 Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain +1.80 dB to -16.3 LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at -1.5 dBTP (5 ms look-ahead, 80 ms release; deepest gain reduction
   -4.02 dB; more than 1 dB on 2.5% of the file: the loudest attacks only).
No noise reduction (noise floor between phrases -55.9 dBFS, -90.5 dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| 22.225 s | -16.3 LUFS | 1.7 LU | -1.5 dBTP | -1.51 dBFS | 0 | 0.120 s | 21.875 s |
