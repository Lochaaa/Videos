# Cut v011: notes (2026-11-18)
Item 5 (director approved: break up the Verse 3 Perumal block with inserts and reactions). Assembled by the showrunner:
`tools/assemble_cut.py mudhal-alvars v011 --bed audio/beds/bed-v010.wav --master-db 1.0 --verse-subs audio/verse-subtitles-v2.yaml --fade-out 1.5`
- 64 shots, 6,422 frames = 4:27.58 (unchanged from v009). Verse cuts unchanged (drift V1 0 / V2 0 / V3 -0.2 frames).
- New/changed: S08-060 chest insert (Seedance 2.0 take-02, Srivatsa repainted as the gita's inverted triangle), S08-070 trimmed to 2.83 s, S08-075 NEW Poigai reaction (Seedance 2.5), S08-090 conch-hand insert (2.0 take-03), S08-115 NEW Bhoothathalvar reaction (2.5), S08-120 trimmed to 5 s (take-03, eyes open).
- Sound: bed-v010 from sound-design-v5 (= v4 with the S09-010 narration duck re-anchored to the 5 s S08-120). -17.5 LUFS, -1.2 dBTP.
- v010 exists but shows the two new reaction shots as still keyframes (assembler gate); tools/assemble_cut.py now plays motion.select even before approval and flags it.
