# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **baby_eyes, baby_mouth, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1532/1797 inliers, median residual 0.48px, max corner correction 0.2px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 31.2, lamps 15.3, reflections 17.1, palms 24.7, baby_eyes 23.6, protect 14.6, father 30.5, baby_mouth 19.9
