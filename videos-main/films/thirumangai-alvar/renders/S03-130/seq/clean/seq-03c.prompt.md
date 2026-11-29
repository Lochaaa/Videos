# seq-03c.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/seq-03b.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **fire, lamps, petals, festoons, banana, boy_head** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: 1473/1593 inliers, median residual 0.40px, max corner correction 0.3px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): fire 28.1, lamps 19.9, petals 22.3, festoons 31.6, banana 22.7, boy 28.1, wife 12.3, protect 16.1, boy_head 21.0
