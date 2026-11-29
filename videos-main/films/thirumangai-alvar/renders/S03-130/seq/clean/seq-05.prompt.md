# seq-05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1386/1491 inliers, median residual 0.40px, max corner correction 0.5px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 30.1, lamps 30.0, petals 24.9, festoons 34.3, banana 25.2, boy 27.6, wife 36.2, protect 22.2, boy_head 21.0
