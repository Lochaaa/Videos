# seq-04h.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04h.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, woman_eyes** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2093/2275 inliers, median residual 0.52px, max corner correction 0.6px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 43.4, tear 13.4, child_hands 27.2, child_mouth 7.3, woman_eyes 27.0, protect 9.1
