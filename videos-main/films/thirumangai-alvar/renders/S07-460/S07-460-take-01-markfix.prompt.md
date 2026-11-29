# S07-460 take-01-markfix: chest tiruman stem painted out (no new generation)

Director note 2026-11-23 (on the §7 cut S07-v001 at 4:50, "v7 feedback"): "remove exntended protrusion of thiruman on chest".
4:50 falls in S07-460 (cut 287.50-294.29 s; ~2.5 s into the take).

Diagnosis: the chest mark (cast rules mark 4: one BROAD, nearly rectangular patch, red line down its centre) has a
tapered white stem hanging from the middle of its flat base, like the forehead namam's padam: about 17 px wide and
28 px long (x 854-871, y 684-712 in the 1920x1080 take). The stem is already in the approved keyframe
renders/S07-460/key-v1.png and is present in ALL 169 frames of the Seedance take (the body is near-still, so the
mark moves only 1-2 px). Only the stem was removed. The patch, its red line, the neck/arm/belly marks, the beads and
everything else are unchanged.

Source: S07-460-take-01.mp4 (raw Seedance take, 10-bit HEVC; source file and prompt in S07-460-take-01.prompt.md).
Not overwritten. S07-460-take-01-post.mp4 is also untouched.

Commands (from renders/S07-460/):
    python3 _markfix/stem_out.py S07-460-take-01.mp4 /dev/null --preview 72 <png>      # preview at 3.0 s (before | after)
    python3 _markfix/stem_out.py S07-460-take-01.mp4 S07-460-take-01-markfix.mp4 </dev/null
    python3 ../../../../tools/post_look.py S07-460-take-01-markfix.mp4 S07-460-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null

_markfix/stem_out.py (one-off, adapted from S04-190 rect_fill.py / S06-120 one_mark.py): per frame, the base line
of the patch is measured on the columns just left (838-850) and right (875-884) of the stem and interpolated across it;
pale clay pixels (blue > 58 on the orange skin) BELOW that line inside the box x 844-882, y to 724 that touch the stem
columns are the stem (dilated 2 px for its soft edge, then clipped again to below the base line so the patch itself
is never touched). Each masked row is filled by linear interpolation between the skin just left and right of the stem
(never from the white patch above, which TELEA would have pulled down), plus the skin's own watercolour texture
(high-pass sigma 3, clipped +-14) mirrored in from both sides and cross-faded; ~1.5 px feather.
Output: libx264 crf 12, yuv420p, 24 fps, 169 frames, 7.04 s (same as the raw); no audio in the source.

QA:
- Mask found in every frame (644-690 px per frame; base line 680-684 px).
- Leftover scan, all 169 frames: pale pixels (blue > 70) in the stem zone x 846-880, y 686-722 = 0 in every
  frame (raw: ~355 per frame).
- Before/after crops (old -post vs new -markfix-post) at 0.0, 2.0, 2.5, 3.0, 3.5, 5.0 and 7.0 s: stem gone, the
  patch ends in a flat base with the same soft organic edge, red line and beads untouched, no seam or smear at 100 %.
  At 3x contrast a faint edge of the fill is visible; not at normal contrast, and post_look's texture covers it.
- Temporal: the fill's frame-to-frame change (RGB 0.18/0.10/0.21) equals the neighbouring skin's (0.18/0.10/0.22);
  fill vs neighbour colour offset std 0.3-0.4 levels: no flicker.
- Outside the 54x54 px box: raw vs markfix differs only by codec noise (10-bit HEVC -> 8-bit H.264).

Note: key-v1.png has the same stem; if this shot is ever re-generated, fix the keyframe first (key-v1b) or the new
take will draw it again.
