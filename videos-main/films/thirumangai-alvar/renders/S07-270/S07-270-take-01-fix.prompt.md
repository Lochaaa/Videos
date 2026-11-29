# S07-270 take-01-fix: the Lord's left foot corrected in the existing take (no new generation)

Director note 2026-11-23 (on the §7 cut S07-v001, "v7 feedback"): "correct left foot of perumal at 2:36".
2:36 = S07-270 (cut 154.54-158.54 s; 156.0 s is 1.46 s into the take).

Diagnosis (details in key-v1b.prompt.md): His LEFT foot (frame right, the foot that has stepped onto the stone) has
its toes in reverse order: the biggest toe at the back next to the instep, the little toe leading at the front tip.
The fault is already in the approved keyframe key-v1.png; the Wan take keeps the foot unchanged in all 120 frames (no
morphing, five toes throughout). The foot does not move on the floor; the take only drifts 2-7 px with a slow camera
creep and a 1.5 % vertical squash by the end. The frame-left foot (His right, on the lotus) is correct and untouched.

Fix: the toes of key-v1b.png (Codex crop edit, pasted back into key-v1) are tracked into every frame of the raw take.

Source: S07-270-take-01.mp4 (raw Wan take, 1918x1080, 30 fps, 120 frames; see S07-270-take-01.prompt.md).
Not overwritten; S07-270-take-01-post.mp4 is also untouched.

Commands (from renders/S07-270/):
    python3 _footfix/paste_take.py S07-270-take-01.mp4 /dev/null --preview 44 <png>   # before | after at 1.47 s
    python3 _footfix/paste_take.py S07-270-take-01.mp4 S07-270-take-01-fix.mp4 </dev/null > _footfix/paste_take.log 2>&1
    python3 ../../../../tools/post_look.py S07-270-take-01-fix.mp4 S07-270-take-01-fix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null

_footfix/paste_take.py, per frame:
  1. affine ECC of the frame to key-v1 (scaled to 1918x1080) on the gradient magnitude of the foot and floor around
     the toes (x 1100-1640, y 740-1060: away from the swinging hem and the lotus), with the paste area itself
     excluded, initialised from the previous frame (ECC cc 0.997 at the start, 0.85 at the end: Wan's texture drift,
     the contours line up, see QA);
  2. key-v1, key-v1b and _footfix/paste-mask-v1.png warped into the frame with that transform;
  3. per channel gain + offset mapping warped key-v1 -> this frame, fitted on the foot skin and floor around the toes
     outside the mask, applied to warped key-v1b (follows the lamp flicker and the take's grade);
  4. sharpness: the patch high-pass (sigma 1.5) scaled to the frame's own level (ratio 1.00-1.09);
  5. out = frame * (1 - mask) + matched key-v1b * mask.
Output: S07-270-take-01-fix.mp4 libx264 crf 12, yuv420p, 30 fps, 120 frames, 4.00 s;
S07-270-take-01-fix-post.mp4 24 fps, 96 frames, 4.00 s, 1918x1080 (same as the old -post, same cut length).

QA:
- Before/after crops (old -post vs -fix-post) at 0.0, 1.0, 1.46, 2.0, 2.5, 3.0 and 3.96 s: five toes, big toe at the
  front tip, smaller toes stepping back, in every sample; no ghost of the old toes; the anklet, heel, instep light
  shape, sole line and the floor shadow join the untouched foot without a seam or double contour (checked at 250 % on
  the last frame with the mask outline drawn over it).
- Outside the mask: raw vs fix differs only by re-encode noise (at most 0.12 % of pixels > 14 levels in any frame).
- Temporal: the pasted toes' mean colour changes 0.17/0.08/0.16 (BGR) per frame on average (max ~1.0), the untouched
  instep above 0.33/0.13/0.35 (max ~1.2): no popping or flicker. Alignment and colour fits change smoothly frame to frame
  (log in _footfix/paste_take.log).
- Limit: the new toes are a still (from key-v1b) carried by the tracked transform, so they do not carry Wan's own
  texture shimmer; the post look's boil and texture go over them like everything else, and the toes are planted on
  the floor in this shot anyway.

A new take from key-v1b.png is optional (only if the director prefers a clean regeneration; paid, run by the
director after approving key-v1b).

## SUPERSEDED 2026-11-23
Director note: "these are two right foots. need a left foot". Use S07-270-take-01-fix-v2b-post.mp4 (see S07-270-take-01-fix-v2b.prompt.md).
