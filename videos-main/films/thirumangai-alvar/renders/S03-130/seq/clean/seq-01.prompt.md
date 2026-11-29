# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `S03-130/seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `S03-130/key-v1.png` and only the regions **fire, lamps, petals, festoons, banana** were pasted (soft masks, feather 14px; protected regions kept) onto `S03-130/key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `S03-130/seq/regions.json`

align: 1425/1562 inliers, median residual 0.45px, max corner correction 0.8px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 26.2, lamps 22.9, petals 22.4, festoons 42.3, banana 29.4, boy 9.8, wife 15.1, protect 15.4
