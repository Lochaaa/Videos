# var-02-from01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 13.2, lamp 28.3, water 25.1, leaves 14.8, protect 0.4, tear 0.1, blink 0.0, vaidya_head 0.1, eyes 0.0
