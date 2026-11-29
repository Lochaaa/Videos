# seq-04.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-04.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana, wife** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-03c.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1354/1459 inliers, median residual 0.39px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 30.8, lamps 24.2, petals 23.3, festoons 41.9, banana 29.3, boy 27.9, wife 37.0, protect 22.1, boy_head 21.2
