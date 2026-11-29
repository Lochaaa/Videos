# seq-04.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **vaidya_head, eyes, speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1627/1846 inliers, median residual 0.60px, max corner correction 0.5px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 10.0, lamp 24.7, water 34.3, leaves 19.0, protect 44.5, tear 10.0, blink 18.7, vaidya_head 55.3, eyes 17.8
