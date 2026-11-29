# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, steam, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2073/2190 inliers, median residual 0.48px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 21.5, steam 30.8, leaves 17.6, boy 7.9, protect 10.1, boy_eyes 12.0
