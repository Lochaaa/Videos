# seq-04b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04b.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **vaidya_head, eyes, speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1992/2163 inliers, median residual 0.41px, max corner correction 0.2px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 7.8, lamp 22.9, water 31.1, leaves 19.6, protect 38.0, tear 8.2, blink 10.2, vaidya_head 45.1, eyes 11.4
