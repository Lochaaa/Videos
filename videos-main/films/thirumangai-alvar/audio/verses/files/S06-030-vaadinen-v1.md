# S06-030-vaadinen-v1

§6, Vaadinen vaadi (Periya Thirumozhi 1.1.1), sung over the slot S06-030..S06-070 (verse_audio on S06-030). Director 2026-11-23: "use this recording in section 6 - vaadinen".

- Source: `films/thirumangai-alvar/audio/verses/incoming/WhatsApp PTT Nov 23 2026.ogg` (sha1 2f50ccf6f5105bda196d989ed6ff5e14d3a2a922), 30.634 s, Opus mono 48 kHz (WhatsApp voice note). Original kept untouched.
- Source measured: I -16.7 LUFS, LRA 3.2 LU, true peak 3.9 dBTP, sample peak 3.57 dBFS,
  1180 samples at full scale; sustained voice 1.56-29.53 s.
- Output: `films/thirumangai-alvar/audio/verses/files/S06-030-vaadinen-v1.wav`, 48 kHz mono 24-bit PCM, made by `tools/verse_clean.py` on 2026-11-23.

## Processing chain (nothing else; the singing is not cut, trimmed inside, retimed or pitch-shifted)
1. Trim leading/trailing silence only: kept 1.440-29.880 s of the source (0.12 s before the first sustained
   voice, 0.35 s after the last), 20 ms fade-in at the very start, 0.25 s fade-out at the very end
   (both inside the kept silence).
2. Light declip: 138 clipped runs (|x| >= 0.95, 1554 samples in all; 2 left as they were) redrawn
   by cubic spline through the nearest unclipped samples (never below the clipped value, soft-limited to 1.4x the
   clip level).
3. High-pass 70 Hz, 2nd-order Butterworth (12 dB/oct).
4. Gain +1.00 dB to -16.3 LUFS integrated (the narration recording measures -16.3 LUFS), with a look-ahead
   true-peak limiter at -1.5 dBTP (5 ms look-ahead, 80 ms release; deepest gain reduction
   -9.12 dB; more than 1 dB on 2.9% of the file: the loudest attacks only).
No noise reduction (noise floor between phrases -63.8 dBFS, -93.3 dBFS above 4 kHz: no hiss), no de-click
filter (no clicks inside the singing; an isolated knock before the singing, if any, is outside the kept part), no reverb.

## Measured on the output
| duration | integrated | LRA | true peak | sample peak | full-scale samples | voice onset | voice end |
|---|---|---|---|---|---|---|---|
| 28.440 s | -16.3 LUFS | 1.9 LU | -1.5 dBTP | -1.51 dBFS | 0 | 0.120 s | 28.095 s |

## Notes
- The phone's AGC hard-clipped a few phrase attacks after pauses (source 1.58-1.66 s, 9.13-9.18 s, 26.73 s). The worst,
  source 9.13-9.18 s (output 7.69-7.74 s), is a ~45 ms attack that is almost a square wave: the declip rounds its tops
  and the limiter lowers it, but it cannot be fully repaired; it may still be heard as a short crackle on that attack.
  If it bothers the director, a re-record of the verse is the only real fix (nothing in the singing is edited).
