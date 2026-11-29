# seq-04b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **woman_hands, boy_mouth, lamps, kitchen, rice_steam2** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 3116/3216 inliers, median residual 0.42px, max corner correction 0.2px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 28.0, kitchen 16.2, rice_steam 28.9, pot_steam 23.1, rice 14.3, protect 8.6, alvar 9.2, woman_hands 36.2, boy_mouth 9.8, rice_steam2 31.3
