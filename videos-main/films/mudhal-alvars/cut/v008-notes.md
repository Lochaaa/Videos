# Cut v008: notes (fork for the showrunner, 2026-11-18)

**v008 = the director's take2 verse recordings stitched into the film** (director: "I uploaded a better rendition of the three
verses ... Can you just stitch it back into this video?"; approved: "If there are no reshoots required, then I am aligned").
No credits spent; no reshoots. Picture otherwise = v006 (+ S08-120 take-03-retimed, selected by the showrunner).
v007 was the first assembly of this; it peaked at 0.0 dBTP (see v007-notes.md). v008 fixes that and is the one to watch.

Built by `tools/assemble_cut.py mudhal-alvars v008 --bed audio/beds/bed-v008.wav --master-db 1.0 --verse-subs audio/verse-subtitles-v2.yaml`.

## What changed vs v006
- **Verses:** take2 of V1-V3 (`audio/recordings/v*-take2.m4a`), cleaned by `tools/clean_verse.py` into
  `audio/stems/v*-clean-t2.wav` (60 Hz high-pass, 20/30 ms fades, static gain to -16.0 LUFS: +0.2 / +1.5 / +0.9 dB; no
  noise reduction needed, floor about -50 dBFS; voice otherwise untouched; length and timeline identical to the source).
  Take2 is slower: recordings 24.66 / 25.09 / 29.18 s against take1's 22.19 / 20.91 / 27.14 s.
- **Re-timing:** Scenes 6/7/8 re-cut so every verse shot covers the same words as before. Take1 -> take2 mapped by a DTW
  alignment of log-mel features (every take1 phrase boundary landed within ~0.1 s of a take2 pause), then each cut put
  in the middle of the matching take2 pause (silencedetect -32 dB / 0.12 s), frame-quantized. Of the three take1 cuts
  that were mid-phrase, V1 S06-040/050 and V3 S08-060/070 now sit in breaths; V2 S07-040/050 is again mid-phrase, in a
  -43 dB syllable gap (no pause in the take2 phrase there). V3 S08-060/070 was pinned by content (loudness + pitch:
  take2 "thigazhum" = 8.15-9.45 s, then a 0.14 s gap); the DTW put it inside a held note.
- **Running time:** 6350 frames = **4:24.58** (v006: 6050 = 4:12.08). Scene 6 34.7 s (was 32.2), Scene 7 35.1 s (30.9),
  Scene 8 56.0 s (50.1). Non-verse shots unchanged. S08-110 keeps its 3.8 s, now entirely after the recording ends
  (take2 has only 0.58 s after the last note; S08-100 runs to the end of the recording).
- **Slowed takes** (`motion.fit: slow` in shots.yaml; the assembler stretches time by N/T and resamples to 24 fps with frame
  blending, ffmpeg `framerate`): S06-030 x1.175, S07-010 x1.006, S07-020 x1.093, S07-030 x1.165, S07-040 x1.155,
  S08-050 x1.062, **S08-060 x1.309**, **S08-070 x1.237**, S08-080 x1.033, S08-090 x1.021. Over 15%: S06-030, S07-030,
  S07-040 (borderline) and the two near-still Perumal shots S08-060/S08-070. Checked frame by frame: no visible ghosting.
- **Subtitles:** `audio/verse-subtitles-v2.yaml` (same text, verbatim, "Lakshmi"; new times). Every cue contains its whole
  sung phrase(s); V3's first cue ends 15 ms before its phrase (under half a frame).
- **Key:** the singer sang take2 a major third higher. Transposition measured on aligned syllables: V1 +311 c, V2 +437 c,
  V3 +419 c -> Sa 170.0 Hz (V1), 182.8 / 180.9 Hz (V2 / V3). New drones `audio/music/drone-tanpura-sa170-v1.wav` (V1) and
  `drone-tanpura-sa182-v1.wav` (Sa 181.85 Hz, V2+V3); they hand over on the cut into Scene 7 (0.4 s cross), so the key
  changes with the new verse. Presence cue (v1b, C#) shifted x1.2319 -> Sa 170.0; darshan cue (v1a, C#) x1.3102 ->
  Sa 181.85 (rubberband, quality mode, formants kept, tempo kept). Measured: drones peak at 169.9 / 182.2 Hz; shifted cues
  centre at 340 Hz (= 2 x 170) and 363.7 Hz (= 2 x 181.85).
- **Sound bed:** `audio/sound-design-v3.yaml` -> `audio/beds/bed-v008.wav` (= v1 cue sheet with the re-pitched music, two
  drones, verse ducking from the take2 stems, and the S06-040 lamp-catch SFX ducked under the V1 syllable it now lands on).

## Verified
- 6350 frames in v008.mp4 and v008-review.mp4 = the sum of the new durations; every cut frame-accurate (dry pass).
- Verses sample-exact: cross-correlation 0 samples off for V1/V2/V3 in the master; every verse cut 0.0 frames drift.
- Loudness: master -16.5 LUFS, true peak -1.3 dBTP; review -16.6 LUFS / -1.2 dBTP.
- No dead air: quietest 50 ms after 0.5 s is -50.8 dBFS, in the final fade.

## Per-verse cut alignment

**V1** (stem `audio/stems/v1-clean-t2.wav`, 24.66 s; placed at 2:00:21)

| Shot | Phrase | Take2 in-out (s) | Old (take1) s | New s (frames) | Cut placed | Take | Speed |
|---|---|---|---|---|---|---|---|
| S06-010 | vaiyam thagaLiyA | 0-3.0417 | 3.5 | 3.0417 (73) | verse start | S06-010-take-01-post-v3.mp4 (97 f) | 1.0 |
| S06-020 | vArkadalE neyyAga | 3.0417-6.7917 | 3.1 | 3.75 (90) | pause 2.86-3.21 | S06-020-take-01-post-v3.mp4 (97 f) | 1.0 |
| S06-030 | veyya kadhirOn viLakkAga - seyya | 6.7917-11.5417 | 3.5 | 4.75 (114) | pause 6.53-7.02 | S06-030-take-01-post-v3.mp4 (97 f) | 1.175x slower (blended) |
| S06-040 | sudarAzhiyAn adikkE | 11.5417-15.5417 | 3.0 | 4 (96) | pause 11.33-11.77 | S06-040-take-01-post-v3.mp4 (97 f) | 1.0 |
| S06-050 | sUttinEn solmAlai | 15.5417-19.0833 | 3.5 | 3.5417 (85) | pause 15.32-15.75 (take1 cut was mid-phrase) | S06-050-take-01-post-v3.mp4 (97 f) | 1.0 |
| S06-060 | idarAzhi nIngugavE enRu | 19.0833-24.6667 | 5.6 | 5.5833 (134) | pause 18.85-19.35 | S06-060-take-01-post-v3.mp4 (145 f) | 1.0 |

**V2** (stem `audio/stems/v2-clean-t2.wav`, 25.09 s; placed at 2:35:13)

| Shot | Phrase | Take2 in-out (s) | Old (take1) s | New s (frames) | Cut placed | Take | Speed |
|---|---|---|---|---|---|---|---|
| S07-010 | anbE thagaLiyA ArvamE neyyAga | 0-7.0833 | 6.1 | 7.0833 (170) | verse start | S07-010-take-01-post-v3.mp4 (169 f) | 1.006x slower (blended) |
| S07-020 | inburugu sindhai iduthiriyA | 7.0833-11.5 | 3.2 | 4.4167 (106) | pause 6.69-7.50 | S07-020-take-01-post-v3.mp4 (97 f) | 1.093x slower (blended) |
| S07-030 | nanburugi gnAnach chudar viLakkERRinEn | 11.5-17.375 | 4.5 | 5.875 (141) | pause 11.03-11.95 | S07-030-take-01-post-v3.mp4 (121 f) | 1.165x slower (blended) |
| S07-040 | nAraNaRku / gnAnath thamizh | 17.375-22.0417 | 3.2 | 4.6667 (112) | pause 17.04-17.71 | S07-040-take-01-post-v3.mp4 (97 f) | 1.155x slower (blended) |
| S07-050 | purindha nAn | 22.0417-25.0833 | 3.9 | 3.0417 (73) | energy dip -43 dB (mid-phrase) (take1 cut was mid-phrase) | S07-050-take-01-post-v3.mp4 (97 f) | 1.0 |

**V3** (stem `audio/stems/v3-clean-t2.wav`, 29.18 s; placed at 3:25:15)

| Shot | Phrase | Take2 in-out (s) | Old (take1) s | New s (frames) | Cut placed | Take | Speed |
|---|---|---|---|---|---|---|---|
| S08-050 | thirukkaNdEn | 0-4.2917 | 3.4 | 4.2917 (103) | verse start | S08-050-take-01-post-v3.mp4 (97 f) | 1.062x slower (blended) |
| S08-060 | pon mEni kaNdEn thigazhum | 4.2917-9.5833 | 3.6 | 5.2917 (127) | pause 4.22-4.37 | S08-060-take-01-post-v3.mp4 (97 f) | 1.309x slower (blended) |
| S08-070 | arukkan aNi niRamum kaNdEn | 9.5833-14.5833 | 3.4 | 5 (120) | pause 9.52-9.66 (pinned by content) (take1 cut was mid-phrase) | S08-070-take-01-post-v3.mp4 (97 f) | 1.237x slower (blended) |
| S08-080 | serukkiLarum ponnAzhi kaNdEn | 14.5833-19.7917 | 4.2 | 5.2083 (125) | pause 14.19-14.96 | S08-080-take-01-post-v3.mp4 (121 f) | 1.033x slower (blended) |
| S08-090 | puri sangam kaikkaNdEn | 19.7917-23.9167 | 3.4 | 4.125 (99) | pause 19.51-20.05 | S08-090-take-02-post-v3.mp4 (97 f) | 1.021x slower (blended) |
| S08-100 | ennAzhi vaNNan pAl inRu | 23.9167-29.1667 | 5.3 | 5.25 (126) | pause 23.64-24.19 | S08-100-take-01-patched-post-v3.mp4 (145 f) | 1.0 |
| S08-110 | (silence) | 29.1667-32.9667 | 3.8 | 3.8 (91) | end of the recording (S08-110 keeps its 3.8 s after it) | S08-110-take-02-post-v3.mp4 (97 f) | 1.0 |

## Doubts / for the director's ear
- The S06-030 (cosmic lamp), S07-030 and S07-040 slow-downs are 15-18%: movement is a little more languid there.
- S07-040/050 cuts mid-phrase (in a syllable gap), as it did on take1.
- The key change between V1 (Sa 170) and V2/V3 (Sa ~182) is the singer's; the drone follows it at the cut into Scene 7.
- Measurements, not ears: drone and music tuning, the drone handover, the flame duck.
