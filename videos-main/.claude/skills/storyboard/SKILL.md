---
name: storyboard
description: Break the script into shots and produce an animatic-ready storyboard (shots.yaml plus keyframe prompts). Use for "/storyboard", "make the shot list" or "storyboard scene N".
---
# Storyboard

Args: `<film-slug> [scene]`

Preconditions: script.md exists, and every character in the scene is `locked` (if not, warn the director; exploration designs drift).

1. Delegate to **storyboard-dp**: write or extend `shots.yaml` for the scene (ids, beats, durations, camera, action, colour-script note) and one keyframe prompt per shot.
2. Delegate to **keyframe-artist**: two takes per shot for the scene.
3. Run the **continuity-checker** on all keyframes.
4. Run `/dailies` so the director can review the storyboard as a page.
