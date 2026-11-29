# seq-03ie.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03i.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **alvar, lamps, kitchen, rice_steam, pot_steam** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2892/3111 inliers, median residual 0.39px, max corner correction 0.2px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 29.4, kitchen 16.5, rice_steam 23.5, pot_steam 21.5, rice 35.0, protect 15.9, alvar 25.7, woman_hands 6.3, boy_mouth 6.3
