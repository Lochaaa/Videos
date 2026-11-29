# var-04h-env05.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-05.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-04h.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): lamps 31.6, tear 11.4, child_hands 0.0, child_mouth 0.0, woman_eyes 0.0, protect 0.5
