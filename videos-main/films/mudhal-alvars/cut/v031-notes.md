# Cut v031: notes (2026-11-21): the SWA verse renderings
Director: "I have uploaded three new audio files: V1-SWA, V2-SWA, and so on. Replace the pasuram renderings with this MP3s."
No credits spent; no reshoots.

- **Verses:** `audio/recordings/v1/v2/v3-swa.mp3` cleaned by `tools/clean_verse.py` into `audio/stems/v*-clean-swa.wav`
  (60 Hz high-pass, 20/30 ms fades, static gain to -16 LUFS: +0.9 / +1.6 / +0.9 dB; timeline sample-exact). The SWA
  renditions are much faster than take2: 19.37 / 15.62 / 17.16 s against 24.66 / 25.09 / 29.18 s.
- **Re-timing:** every verse shot covers the same words as before. Take2 -> SWA mapped by a DTW alignment (MFCC); each cut
  put in the middle of the matching SWA pause (silencedetect -32 dB / 0.12 s), frame-quantized. 8 of 9 V1/V2 cuts and the
  last 4 V3 cuts sit in pauses; 4 cuts sit in short quiet dips inside a phrase (no pause there in the SWA rendering):
  V2 S07-040/050 (-36 dB, as in take2), V3 S08-050/060 (-46 dB), S08-060/070 (-50 dB), S08-070/075 (-42 dB).
  New durations: V1 S06-010..060 = 3.875, 2.875, 3.5417, 3.1667, 2.625, 3.2917 s (24.67 -> 19.375 s);
  V2 S07-010..050 = 4.6667, 2.8333, 3.7083, 2.9167, 1.5 s (25.08 -> 15.625 s);
  V3 S08-050..100 = 1.9167, 3.0417, 1.5417, 0.9583, 3.2083, 2.375, 4.125 s (29.17 -> 17.17 s); S08-110 keeps its 3.8 s of
  silence after the recording. Non-verse shots unchanged. Takes now longer than their shots are head-trimmed.
  Very short now: S08-075 0.96 s, S08-070 1.54 s, S07-050 1.5 s, S08-050 1.92 s.
- **Key:** same melody; pitch-class histogram match against take2: V1 +30 cents (Sa ~173 Hz), V2 +5, V3 -15 cents. The V1
  drone is raised 30 cents (sound-design-v7: rubberband x1.01748) to match; the V2/V3 drone stays.
- **Subtitles:** `audio/verse-subtitles-v3.yaml` (same text, verbatim; cues carried over by the same alignment, snapped to
  the SWA phrases).
- **Sound bed:** `audio/sound-design-v7.yaml` -> `audio/beds/bed-v013.wav`.

Checks: 5,780 frames = 4:00.83 (= the sum of the shot durations); every verse cut 0.0 frames drift, each verse ends on its
last frame; master -18.1 LUFS / -1.4 dBTP (review -18.2 / -1.1).
Review clip: dailies/v031-swa-verses-1m58-3m33.mp4 (all three verses).
The 1080p master (v030) is still on the take2 verses; a 1080p version of v031 can be built from the same 1080p takes (free).
