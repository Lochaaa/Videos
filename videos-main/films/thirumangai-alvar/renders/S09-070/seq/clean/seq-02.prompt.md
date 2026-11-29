# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, tear** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2148/2349 inliers, median residual 0.56px, max corner correction 0.8px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 33.9, tear 14.9, child_hands 8.2, child_mouth 6.1, woman_eyes 8.4, protect 8.7
