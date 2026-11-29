# seq-03i.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03i.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **father, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1611/1973 inliers, median residual 0.50px, max corner correction 1.0px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 24.0, lamps 13.7, reflections 15.1, palms 18.8, baby_eyes 8.6, protect 9.5, father 20.8
