# seq-04ib.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04i.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **woman_hands, lamps, kitchen, rice_steam2, pot_steam** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2805/3009 inliers, median residual 0.38px, max corner correction 0.1px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 29.3, kitchen 18.0, rice_steam 31.7, pot_steam 27.6, rice 35.9, protect 18.6, alvar 30.0, woman_hands 24.1, boy_mouth 6.8, rice_steam2 33.1
