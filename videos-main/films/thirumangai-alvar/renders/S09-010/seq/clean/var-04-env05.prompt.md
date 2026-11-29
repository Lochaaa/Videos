# var-04-env05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam2** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 27.2, kitchen 15.7, rice_steam 24.2, pot_steam 18.4, rice 30.9, protect 0.1, alvar 2.8, woman_hands 0.0, boy_mouth 0.0, rice_steam2 26.1
