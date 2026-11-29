# var-02-fromkey.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `key-v1.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **speak, lamp, water, leaves** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-02.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): speak 0.0, lamp 0.0, water 0.0, leaves 0.0, protect 0.0, tear 0.0, blink 0.0, vaidya_head 0.0, eyes 0.0
