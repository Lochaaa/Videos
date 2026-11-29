# var-04-env03.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam2, pot_steam** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 22.6, kitchen 15.5, rice_steam 25.1, pot_steam 24.1, rice 35.7, protect 13.7, alvar 29.5, woman_hands 0.0, boy_mouth 0.0, rice_steam2 26.4
