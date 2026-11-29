# seq-03.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **alvar, lamps, kitchen, rice_steam, pot_steam** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 2740/2976 inliers, median residual 0.41px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 24.0, kitchen 16.1, rice_steam 25.7, pot_steam 25.4, rice 36.2, protect 18.7, alvar 30.1
