# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, steam, leaves, boy** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2194/2303 inliers, median residual 0.38px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 16.0, steam 25.8, leaves 15.8, boy 7.4, protect 8.5
