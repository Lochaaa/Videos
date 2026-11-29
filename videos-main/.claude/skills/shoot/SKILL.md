---
name: shoot
description: Produce or redo one or more shots, keyframe or motion stage, respecting lock states and the spend gate. Use for "/shoot S01-010", "redo shot X" or "animate the approved shots".
---
# Shoot

Args: `<film-slug> <shot-id...> [--stage key|motion]`

For each shot:
1. Read its entry in shots.yaml. If the status is `locked`, stop and tell the director it needs an explicit unlock.
2. Stage `key` (default if no keyframe is approved): delegate to **keyframe-artist**.
3. Stage `motion` (only if `keyframe_ok`): collect all motion jobs, preflight the cost with `get_cost: true`, show the total, wait for the director's yes, then delegate to **animator**.
4. Run the **continuity-checker** on the new takes. Discard blockers and retry once.
5. Update shots.yaml (takes, notes) and refresh `/dailies`.
