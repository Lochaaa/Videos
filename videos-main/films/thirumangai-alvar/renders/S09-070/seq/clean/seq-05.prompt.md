# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-01.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1938/2154 inliers, median residual 0.58px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 33.6, tear 8.7, child_hands 8.7, child_mouth 13.2, woman_eyes 9.7, protect 9.0
