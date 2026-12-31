# Using this skill in Video AI Studio (videos-main)

Local addition, not part of the upstream skill. Where it differs from `SKILL.md`, this file wins.
`videos-main/CLAUDE.md` and each film's gita still come first.

Upstream: https://github.com/maobao-ai/banana3-25d-parallax at commit a78e63015e6cb18a83f02917c18af2d3cd704623 (MIT).
The upstream READMEs and showcase images are left out.

## Before starting
- Use only a keyframe the director has approved. Never change a locked shot.
- Style C calls for a locked camera, so a 2.5D move on a Style C shot needs the director's yes for that shot.
- 2.5D moves flat layers. For walking, talking or changing expressions, use the normal image-to-video step.

## Layers (replaces the Antigravity `image-generator` in Step 3)
- Make the layers with Codex (`tools/codex-image.sh`) or a Higgsfield image model, with the keyframe attached.
  The spend gate (hard rule 5) applies to Higgsfield. Layers cut by hand also work.
- L1 is the full opaque background. L2 and up must be PNGs with real transparency, the same size as the keyframe.
  `verify_layers.py` returns FAIL when transparency is missing.
- Check faces, tiruman and hands against the keyframe by eye; a PASS verdict does not cover sacred marks.

## Folders
From `videos-main`, use a new version name each time (never overwrite):

    python3 <SKILL_DIR>/scripts/init_task.py --image <keyframe.png> \
      --base-dir films/<slug>/renders/<shot> --timestamp parallax-v1

`init_task.py` trims plain borders. If it reports `"border_cropped": true` on a keyframe, check nothing was lost.

## Settings for `scene_config.json` (replace the upstream defaults)
- `width` 1920, `height` 1080, `fps` 24, `output_name` "raw.mp4", `vignette` 0, `fx` {"type": "none"}
- `camera.preset`: `push_in`, `pull_out` or `pan_drift`, at the `low` intensity values.
  Avoid `aerial_roll` and `dolly_zoom` unless the director asks.
- No bob, rotation or pulse on deities or Alvars unless the director asks.

## Film look
Style C finish, run from `videos-main`:

    python3 tools/post_look.py <task>/output/raw.mp4 <task>/output/take-01.mp4 --twos --boil 1 --texture 0.22 --offset 1

Add the scene's `--grade` if it has one. Log the take in `shots.yaml` and put it in the "To review" tab.
Only the director approves it.
