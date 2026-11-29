# var-04-env03b.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-03c.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 27.5, lamps 18.5, petals 21.4, festoons 31.2, banana 22.6, boy 27.2, wife 0.1, protect 3.9, boy_head 20.0
