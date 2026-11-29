# seq-04.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **father, baby_eyes, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1641/1924 inliers, median residual 0.49px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 30.3, lamps 16.1, reflections 15.4, palms 19.2, baby_eyes 17.1, protect 13.6, father 28.9, baby_mouth 10.6
