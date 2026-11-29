# var-04-env01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam2** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 24.8, kitchen 14.2, rice_steam 24.5, pot_steam 18.9, rice 29.3, protect 0.1, alvar 1.7, woman_hands 0.0, boy_mouth 0.0, rice_steam2 27.4
