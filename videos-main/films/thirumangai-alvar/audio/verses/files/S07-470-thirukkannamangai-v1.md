# S07-470-thirukkannamangai-v1

§7, Thirukkannamangai (Periya Thirumozhi 7.10.10 ... karkalam kaviyin porul thane), slot S07-470..S07-500 (verse_audio on S07-470). Director 2026-11-23: "use next one in section 6 when alvar says to perumal he can learn the poetry" (the 'learn it from me' song is in §7).

- Source: `films/thirumangai-alvar/audio/verses/incoming/WhatsApp Ptt Nov 23 2026 (5).ogg` (sha1 ad03a1bd36474eff2f0b13c9e9c102930f805146), 28.014 s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I -18.2 LUFS, LRA 1.7 LU, true peak -1.4 dBTP, sample peak -1.39 dBFS,
  0 samples at full scale; sustained voice 2.49-27.21 s.
- Output: `films/thirumangai-alvar/audio/verses/files/S07-470-thirukkannamangai-v1.wav`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept 2.370-27.560 s of the source (0.12 s before the first sustained
   voice, 0.35 s after the last), 20 ms fade-in at the very start, 0.25 s fade-out at the very end
   (both inside the kept silence).
2. Light declip: 0 clipped runs (|x| >= 0.95, 0 samples in all; 0 left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass 70 Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain +2.00 dB to -16.3 LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at -1.5 dBTP (5 ms look-ahead, 80 ms release; deepest gain reduction
   -2.33 dB; more than 1 dB on 0.3% of the file: the loudest attacks only).
No noise reduction (noise floor between phrases -69.1 dBFS, -93.2 dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| 25.190 s | -16.3 LUFS | 1.4 LU | -1.5 dBTP | -1.51 dBFS | 0 | 0.120 s | 24.845 s |
