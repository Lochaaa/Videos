# var-05-env01.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-01.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-05.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 14.8, lamps 11.9, reflections 9.9, palms 12.1, baby_eyes 0.0, protect 0.0, father 0.4, baby_mouth 0.0
