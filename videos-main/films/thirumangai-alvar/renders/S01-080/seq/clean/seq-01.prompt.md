# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `S01-080/seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `S01-080/key-v1.png` and only the regions **whisper, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `S01-080/key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `S01-080/seq/regions.json`

align: 2009/2194 inliers, median residual 0.49px, max corner correction 0.5px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 15.9, lamps 13.0, reflections 10.4, palms 12.5, baby_eyes 8.3, protect 8.3
