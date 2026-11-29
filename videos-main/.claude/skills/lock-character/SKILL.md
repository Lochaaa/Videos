---
name: lock-character
description: Lock a character after the director approves an exploration. Builds the model sheet and creates the Higgsfield reference element. Use when the director says a design is approved, "lock X", or "/lock-character".
---
# Lock a character

Args: `<film-slug> <character-id> <approved-exploration-path>`

1. Confirm the exact approved image path with the director.
2. Update `characters/<id>/gita.md`: rewrite the canonical block so it matches the approved image exactly (colours, hair, marks, build), set status to `sheet_in_progress`, and record the approved path.
3. Model sheets for EVERY kept style (a and b): record the approved identity refs in `characters/<id>/approved.json`, then run
   `tools/build_pack_jobs.py <film> <tag> <id> > jobs.txt && tools/run_jobs.sh jobs.txt 4`
   (it writes `sheet/style-<x>/<id>-turnaround-<tag>-codex.png` and `-expressions-`). The details below are what each pack contains:
   - `sheet/turnaround.png`: front, 3/4, side and back on a plain background
   - `sheet/expressions.png`: six expressions (calm, joy, awe, sorrow, speaking, eyes closed)
   - `sheet/hands-props.png`: hands and signature props
4. Run the **continuity-checker** on the sheet against the approved image. Fix failures.
5. Show the sheet to the director. On approval, set status to `locked`.
6. Create the Higgsfield reference element: upload the approved front view (media_upload → PUT → media_confirm), then `manage_reference_elements` create with category `character`. Save `{ "element_id", "name", "source_image", "created" }` to `characters/<id>/element.json`.
