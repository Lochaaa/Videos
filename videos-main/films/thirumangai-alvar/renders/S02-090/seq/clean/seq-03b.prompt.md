# seq-03b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, tear, eyes, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1785/1909 inliers, median residual 0.49px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 19.3, lamp 28.5, water 28.4, leaves 18.0, protect 13.3, tear 20.2, blink 37.9, vaidya_head 11.8, eyes 28.5
