# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam, pot_steam, rice** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 3171/3248 inliers, median residual 0.40px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 22.6, kitchen 15.2, rice_steam 23.2, pot_steam 15.1, rice 31.6, protect 7.5
