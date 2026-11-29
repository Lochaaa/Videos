# seq-06.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-06.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1823/1991 inliers, median residual 0.44px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 24.5, lamp 24.8, water 33.6, leaves 21.5, protect 39.1, tear 12.3, blink 14.0, vaidya_head 45.0, eyes 13.9
