# seq-04i.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04i.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **vaidya_head, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1882/2016 inliers, median residual 0.41px, max corner correction 0.5px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 18.8, lamp 27.5, water 29.6, leaves 19.7, protect 41.1, tear 18.1, blink 38.9, vaidya_head 47.0, eyes 28.6
