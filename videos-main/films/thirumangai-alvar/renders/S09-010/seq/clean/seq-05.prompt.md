# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam, pot_steam** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 3167/3252 inliers, median residual 0.42px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 28.6, kitchen 16.6, rice_steam 24.5, pot_steam 20.4, rice 30.6, protect 7.4, alvar 8.8, woman_hands 6.0, boy_mouth 6.3
