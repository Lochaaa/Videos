# Cut v007: notes (fork for the showrunner, 2026-11-18)

First assembly of the director's take2 verse recordings (see **v008-notes.md**: identical picture, stems, subtitles and
re-timing; 6350 frames = 4:24.58; verses sample-exact, 0 samples off; -16.5 LUFS).

**Superseded by v008. Do not use v007:** its master peaked at **0.0 dBTP** (target <= -1). On the take2 timing the S06-040
lamp-catch SFX lands on V1's loudest syllable (2:13) and the sum reached +0.19 dBFS before encoding. v008 ducks that SFX
under the singing (audio/sound-design-v3.yaml) and measures -1.3 dBTP. Bed used here: audio/beds/bed-v007-r2.wav
(audio/sound-design-v2.yaml). (An earlier bed-v007.wav had a slow drone handover inside S06-080 that dipped the bed to
-51 dB for ~1 s; replaced before assembly by -r2, which hands over on the cut into Scene 7.)

Built by `tools/assemble_cut.py mudhal-alvars v007 --bed audio/beds/bed-v007-r2.wav --master-db 1.0 --verse-subs audio/verse-subtitles-v2.yaml`.
