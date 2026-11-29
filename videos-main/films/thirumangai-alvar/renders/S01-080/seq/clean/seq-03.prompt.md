# seq-03.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **father, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1657/1985 inliers, median residual 0.45px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 29.6, lamps 20.3, reflections 13.7, palms 18.1, baby_eyes 6.4, protect 7.4, father 27.4
