# var-04-env02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1b.png` and only the regions **lamps, kitchen, rice_steam2** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04b.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 21.0, kitchen 14.3, rice_steam 22.5, pot_steam 13.7, rice 30.9, protect 0.0, alvar 2.6, woman_hands 0.0, boy_mouth 0.0, rice_steam2 24.7
