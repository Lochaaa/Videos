# seq-04b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, woman_eyes** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2049/2276 inliers, median residual 0.60px, max corner correction 0.8px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 38.3, tear 9.8, child_hands 9.8, child_mouth 8.0, woman_eyes 40.3, protect 11.6
