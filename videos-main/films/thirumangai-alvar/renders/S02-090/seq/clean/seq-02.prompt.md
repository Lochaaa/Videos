# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, tear, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1921/2031 inliers, median residual 0.47px, max corner correction 0.4px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 19.2, lamp 22.6, water 32.5, leaves 17.2, protect 11.7, tear 11.5, blink 10.1, vaidya_head 11.5
