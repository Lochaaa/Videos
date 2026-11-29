# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam, pot_steam, rice** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 3080/3180 inliers, median residual 0.42px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 26.8, kitchen 15.2, rice_steam 25.3, pot_steam 20.9, rice 30.1, protect 7.3
