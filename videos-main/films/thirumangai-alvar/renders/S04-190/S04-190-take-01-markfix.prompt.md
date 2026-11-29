# S04-190 take-01-markfix: mid-back mark painted out (no new generation)

Director note 2026-11-23 (chat, on the §4 cut S04-v001 at 1:19): "remove thiruman on the middle of back".
The Wan take drew a namam (white U with red line) between the shoulder blades; it is not one of the body marks.
The nape mark, both shoulder marks and the lower-back mark are kept.

Source: S04-190-take-01.mp4 (raw Wan take; source file and prompt as in S04-190-take-01.prompt.md). Not overwritten.

Commands (from renders/S04-190/):
    python3 _markfix/rect_fill.py S04-190-take-01.mp4 S04-190-take-01-markfix.mp4
    python3 ../../../../tools/post_look.py S04-190-take-01-markfix.mp4 S04-190-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1

rect_fill.py: locked camera, near-still body, so a fixed rectangle (935,676)-(984,744) over the mark is inpainted
from the surrounding skin every frame (OpenCV TELEA, radius 9), with high-pass watercolour texture from a clean
skin tile at (900,715) mirror-tiled back in; 2 px feathered edge. Checked at 0, 1, 2, 2.8 and 3.05 s: no ghost of
the mark, spine line and shoulder-blade lines intact, no seam.
(tools/mark_fix_video.py remove was tried first and left a streak; it gained --pale/--red/--skin-r options in the
attempt, defaults unchanged.)
