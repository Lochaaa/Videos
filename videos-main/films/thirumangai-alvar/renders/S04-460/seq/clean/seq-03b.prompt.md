# seq-03b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, steam, leaves, boy, boy_eyes** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2036/2157 inliers, median residual 0.47px, max corner correction 0.6px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 17.7, steam 28.2, leaves 17.8, boy 13.3, protect 14.6, boy_eyes 40.3
