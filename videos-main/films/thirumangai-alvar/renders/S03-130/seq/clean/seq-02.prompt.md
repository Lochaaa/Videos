# seq-02.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-02.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana** were pasted (soft masks, feather 14px; protected regions kept) onto `key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1517/1626 inliers, median residual 0.41px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 32.0, lamps 25.2, petals 22.0, festoons 29.7, banana 21.3, boy 9.9, wife 12.6, protect 13.8
