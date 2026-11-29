# seq-06b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-06.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam2** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 3083/3163 inliers, median residual 0.34px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 22.1, kitchen 16.0, rice_steam 28.7, pot_steam 26.0, rice 16.7, protect 8.5, alvar 10.2, woman_hands 9.6, boy_mouth 8.7, rice_steam2 31.8
