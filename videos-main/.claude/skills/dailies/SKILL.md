---
name: dailies
description: Build or refresh the review page where the director watches shots and leaves per-shot notes and approvals. Use for "/dailies", "show me what we have" or after any shoot.
---
# Dailies

Args: `<film-slug>`

1. Gather from shots.yaml and the character folders: every shot with its current takes (keyframes and videos), status and latest notes, plus character explorations and sheets that are awaiting review.
2. Build `films/<slug>/dailies/index.html`: a grid per sequence; each card shows the shot id, beat, takes side by side, status, an approve control and a notes box. Character section: explorations side by side with their gita summary.
3. Publish it as an Artifact (load `artifact-design`, and `artifact-capabilities` for comments or stored notes, so the director's notes persist and Claude can read them back). Republish to the same URL each time.
4. Give the director the link and a two-line summary of what is new.
