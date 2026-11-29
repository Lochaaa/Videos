# seq-03.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, child_hands, child_mouth** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-01.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1931/2194 inliers, median residual 0.57px, max corner correction 1.0px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 39.3, tear 10.6, child_hands 30.0, child_mouth 6.7, woman_eyes 8.0, protect 8.6
