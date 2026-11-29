# S05-160 take-01-markfix: tiruman stripes on the forearms painted out (no new generation)

Director note 2026-11-23 (chat, on the §5 cut S05-v001 at 1:14): "remove thiruman on hands".
The Wan take drew two white stripes on each forearm (not Thenkalai body-mark places). Removed on both arms.

Source: S05-160-take-01.mp4 (raw Wan take; see S05-160-take-01.prompt.md). Not overwritten.

Commands (from renders/S05-160/; two passes because the left arm's outer stripe sits at the limb's edge):
    python3 ../../../../tools/mark_fix_video.py S05-160-take-01.mp4 <scratch>/passL.mp4 bands \
        --box 250,0,660,280 --t0 0 --bthr 128 --ring 0.15
    python3 ../../../../tools/mark_fix_video.py <scratch>/passL.mp4 S05-160-take-01-markfix.mp4 bands \
        --box 1370,10,1760,280 --t0 0 --bthr 128 --ring 0.35
    python3 ../../../../tools/post_look.py S05-160-take-01-markfix.mp4 S05-160-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1
(--bthr 128: stripes have blue ~145-150, the bluish ground beside the arms ~108-123. --ring is new in
mark_fix_video.py, default 0.55 unchanged.)

Checks: every frame scanned for pale elongated blobs in the left box after pass 1 (none in 120 frames);
before/after at 0.05, 0.7, 2.0, 3.5 s: no stripes; the right forearm keeps a faint lighter patch in the lit
area, barely visible at full frame.
