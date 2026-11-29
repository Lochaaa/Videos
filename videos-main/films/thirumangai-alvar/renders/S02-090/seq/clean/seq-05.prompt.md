# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1985/2102 inliers, median residual 0.43px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 27.6, lamp 22.1, water 34.9, leaves 19.9, protect 13.8, tear 14.4, blink 23.4, vaidya_head 12.7, eyes 21.2
