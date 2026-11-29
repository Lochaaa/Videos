# Cut v005: notes (fork for the showrunner, 2026-11-18)

Built by `tools/assemble_cut.py mudhal-alvars v005 --bed audio/beds/bed-v004.wav --master-db 1.0`.
No credits spent in assembly. The sound sources cost ~55 credits (director approved).

## Picture (vs v003)
- 6050 frames = 4:12.083, 62 shots (S05-020 omitted). Every cut frame is checked against its source.
- Free fixes:
  - S08-020: the niche lamp is lit.
  - S03-040: no lightning bolt or rain inside the hut.
  - S02-040: night grade on the hut.
  - S07-070: dehalo take (`S07-070-take-02-patched-post-v3-dehalo.mp4`).
- Still flagged as in v001: S04-030 holds its last frame for 2 frames, S07-070 for 1.

## Sound (new): verses + a sound bed
The bed is rendered by `tools/mix_sound.py` from `audio/sound-design-v1.yaml`. Cues are anchored to shot ids. The bed file is `audio/beds/bed-v004.wav` (+ `.json` with every cue's resolved time).

**Storm, Scenes 1–4**
- Exterior shots: rain-ext and wind.
- Interior shots: muffled rain on the thatch, with rain-ext as a faint wash through the walls.
- The rain swells while a door is open: S03-030, and S04-050 until the thud.
- Thunder follows the lightning flashes found from luma spikes:
  - Near: S01-010 (0.1 s), S02-020 (24.8 s), S03-010 (46.7 s), S04-010 (73.1 s).
  - Far: S01-020 (8.5 s).
  - Muffled inside: S02-070 (42.4 s), S03-040 (57.3 s), S04-060 (92.9 s).
  - Each reuse is varied by small pitch/rate changes.
- Foley:
  - Steps in mud: S02-010, S02-040.
  - Knock: S03-010 at 45.2 s.
  - Door creak: S03-030 at 52.9 s, and S04-050 as the door swings shut at 87.9 s.
  - Door thud: S04-050 at 88.9 s, plus a soft one on the cut into S03-040.

**The presence, Scene 5**
- The storm sinks over S05-010 → S05-026, near-silence on the eye close-ups (~-44 dBFS RMS).
- `music-presence-v1b` enters at 100.6 s (S05-022). It swells under S05-050/S05-060 and hands over to the drone at 119–122 s.

**Verses, Scenes 6–8**
- A synthesized tanpura drone runs under all three verses and in their gaps: `audio/music/drone-tanpura-sa142-v1.wav`, made by `tools/make_tanpura.py`, Pa-Sa-Sa-Sa, Sa = 142.0 Hz.
- Under the singing it sits ~18 dB below the voice, with a further -4 dB duck on each sung phrase.
- In the gaps it comes up ~6 dB: S06-070/080, S07-060/070, S08-010..S08-040. It swells a further 3 dB at the reveal, S08-030.
- No rain after the first lamp.
- A soft flame catch at S06-040 (131.8 s).

**After V3**
- `music-darshan-v1a` enters at 222.0 s (S08-110) from 14 s into the cue, so its own ending lands on the film's last frame.
- Dawn birds and dripping eaves over S09-030/S09-040.

**Tuning**
- Singer's reciting tone measured at C# +42 cents, so Sa = 142.0 Hz. The phrase ends dip to B/A#.
- Both music cues were at equal-tempered C# and are pitch-shifted +46 cents (rubberband, tempo kept). They now sit within ±7 cents of the singer's Sa grid.

**Takes**
- presence: v1b (C# bass, C# pentatonic) over v1a (centres on G#/F#).
- darshan: v1a (C# tonic) over v1b (centres on G = a tritone against C#).

**Levels**
- Master: -16.6 LUFS integrated, -1.3 dBTP, sample peak -1.33 dBFS, no clipping.
- A bed-only look-ahead limiter touches 3 s in total, at most 1.35 dB (the darshan swells and the knock).
- Review copy: -16.7 LUFS, -0.1 dBTP. That is AAC overshoot at 96k; the master is the reference.
- Verses: placed sample-exact in the lossless mix. Cross-correlation in the AAC-decoded master puts them 0 / -2 / +2 samples off.
- No silence anywhere: the quietest 50 ms window after 0.5 s is -50 dBFS (the final fade).

## Doubts
- The sounds were checked by measurement and levels, not by ear. Worth a listen:
  - the door creak (`sfx-door-open` is a quiet, noisy file used at +12 dB);
  - the knock's own rain under the exterior rain;
  - the drone's timbre (synthesized).
- The S04-010 thunder rolls on across the cut into the interior S04-020 unmuffled.
- Dialogue and narration are still temp captions. When they are voiced, the interior rain (-9 dB) may need to come down 2–3 dB under them.
