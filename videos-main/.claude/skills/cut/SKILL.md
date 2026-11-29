---
name: cut
description: Assemble a new cut version (animatic or full) and run the blind critic on it. Use for "/cut", "assemble the film" or "make an animatic".
---
# Cut

Args: `<film-slug> [--animatic]`

1. Delegate to **editor-sound**: assemble `cut/v<NNN>.mp4` from the approved takes; with `--animatic`, hold the approved keyframes as stills for each shot's duration, with temp audio.
2. Verify the frame count equals the sum of the shot durations × fps.
3. Run the **blind-critic** on the new cut (give it only the video). Save its report to `dailies/critic-v<NNN>.md`.
4. Refresh `/dailies` with the new cut, the critic's scores and their change from the previous version.
