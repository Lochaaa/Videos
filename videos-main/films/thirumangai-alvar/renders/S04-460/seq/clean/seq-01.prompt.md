# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `S04-460/seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `S04-460/key-v1.png` and only the regions **lamps, steam, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `S04-460/key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `S04-460/seq/regions.json`

align: 1913/2030 inliers, median residual 0.54px, max corner correction 0.6px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 17.5, steam 25.7, leaves 14.4, boy 6.9, protect 9.7
