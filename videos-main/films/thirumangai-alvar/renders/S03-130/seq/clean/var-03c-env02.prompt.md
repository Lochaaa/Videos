# var-03c-env02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03c.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 30.4, lamps 21.9, petals 20.3, festoons 28.9, banana 20.9, boy 0.0, wife 0.1, protect 0.3, boy_head 0.0
