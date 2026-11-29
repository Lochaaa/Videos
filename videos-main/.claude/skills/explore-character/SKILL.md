---
name: explore-character
description: Generate exploration designs for a film character in a candidate style. Use when the director wants to see or try a character look, e.g. "/explore-character mudhal-alvars poigai-alvar" or "show me X in this style".
---
# Explore a character

Args: `<film-slug> <character-id> [style file] [scene idea]`

1. Read `films/<slug>/gita.md` and `films/<slug>/characters/<id>/gita.md`. If the character gita is missing, delegate to the **character-designer** agent to draft it, then show the canonical block to the director before generating.
2. Build the prompt with `tools/build_prompt.py` (style block plus character block, verbatim). Default composition: full body, head to toe, vertical 2:3. Save it to `films/<slug>/prompts/<id>-explore-v<N>.md`, where N is the next free version.
3. Generate: `tools/codex-image.sh <prompt> films/<slug>/characters/<id>/explorations/<id>-explore-v<N>.png style/refs/<style-ref>.png`. Run several characters in parallel in the background.
4. Look at each result yourself. Check it against the gita's canonical block and Never list; if it clearly fails, regenerate once with a targeted fix and say what you fixed.
5. Show the director each image (path plus a short critique: what matches the gita, what drifted, how it fits the style). Ask for notes. Nothing is approved until the director says so.
