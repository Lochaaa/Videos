# S09-120-mangalam-v1

§9 at the end: the mangala slot S09-120 (N09-010, Srimad Ali Srinagari Nathaya Kalivairine ..., a 7 s placeholder in the narration recording). Director 2026-11-23: "use the last one in section 9 at the end".

- Source: `films/thirumangai-alvar/audio/verses/incoming/WhatsApp Ptt Nov 23 2026 (6).ogg` (sha1 cf64335d7a12a40d412a34679c609a286a0d670b), 14.954 s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I -17.8 LUFS, LRA 3.1 LU, true peak 0.1 dBTP, sample peak 0.07 dBFS,
  2 samples at full scale; sustained voice 1.43-13.85 s.
- Output: `films/thirumangai-alvar/audio/verses/files/S09-120-mangalam-v1.wav`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept 1.310-14.200 s of the source (0.12 s before the first sustained
   voice, 0.35 s after the last), 20 ms fade-in at the very start, 0.25 s fade-out at the very end
   (both inside the kept silence).
2. Light declip: 7 clipped runs (|x| >= 0.95, 23 samples in all; 0 left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass 70 Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain +1.80 dB to -16.3 LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at -1.5 dBTP (5 ms look-ahead, 80 ms release; deepest gain reduction
   -4.22 dB; more than 1 dB on 1.8% of the file: the loudest attacks only).
No noise reduction (noise floor between phrases -69.1 dBFS, -90.6 dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| 12.890 s | -16.3 LUFS | 1.6 LU | -1.5 dBTP | -1.51 dBFS | 0 | 0.120 s | 12.545 s |
