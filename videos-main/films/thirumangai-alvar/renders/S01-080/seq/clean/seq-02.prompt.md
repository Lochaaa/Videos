# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **whisper, lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1867/2067 inliers, median residual 0.49px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 10.4, lamps 14.0, reflections 13.0, palms 18.8, baby_eyes 5.5, protect 6.0
