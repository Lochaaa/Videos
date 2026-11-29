# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, tear** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2464/2629 inliers, median residual 0.44px, max corner correction 0.5px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 27.2, tear 12.2, child_hands 7.3, child_mouth 5.6, woman_eyes 7.8, protect 7.2
