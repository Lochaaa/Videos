# var-05-env03.png: cleaned drawing (no new prompt; nothing generated)

Made by `tools/seq_clean.py`: the Codex drawing `seq/clean/seq-03.png` (its prompt is next to it as .prompt.md) was aligned to the keyframe `key-v1.png` and only the regions **lamps, reflections, palms** were pasted (soft masks, feather 14px; protected regions kept) onto `seq/clean/seq-05.png`. Everything else is pixel-identical to that image.

Regions file: `seq/regions.json`

align: skipped (--no-align)

Drift of the raw drawing vs the keyframe (mean |grey diff| per region): whisper 29.6, lamps 19.3, reflections 13.5, palms 18.0, baby_eyes 0.0, protect 1.0, father 27.2, baby_mouth 0.0
