# var-02-env01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, steam, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 15.2, steam 24.2, leaves 14.0, boy 0.0, protect 0.0, boy_eyes 0.0
