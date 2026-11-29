# seq-01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `S02-090/seq/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `S02-090/key-v1.png` and only the regions **speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `S02-090/key-v1.png`. Everything else is pixel-identical to that image.

Regions file: `S02-090/seq/regions.json`

align: 1605/1756 inliers, median residual 0.56px, max corner correction 0.9px

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 15.4, lamp 31.0, water 25.9, leaves 15.4, protect 12.0
