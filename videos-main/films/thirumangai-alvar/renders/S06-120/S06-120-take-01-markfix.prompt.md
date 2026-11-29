# S06-120 take-01-markfix: one lower-back mark instead of two (no new generation)

Director note 2026-11-23 (chat, on the §6 cut S06-v001 at 1:17): "thiruman on back bottom should be only one".
The Wan take drew two namams side by side on the lower back. Now one, centred on the spine.

Source: S06-120-take-01.mp4 (raw Wan take; see S06-120-take-01.prompt.md). Not overwritten.

Commands (from renders/S06-120/):
    python3 _markfix/one_mark.py S06-120-take-01.mp4 S06-120-take-01-markfix.mp4
    python3 ../../../../tools/post_look.py S06-120-take-01-markfix.mp4 S06-120-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1

one_mark.py: per frame (the camera pushes in), the pair of pale U marks is found near the tracked spot (found in all
240 frames), both are painted out by mirroring the back skin just above them (feathered), and a copy of the LEFT
mark (its own pixels, with its red line) is pasted centred between the two, on the spine. Checked at 0.5, 4.0, 6.5,
7.9 s: one mark, no white bleed from the waistband, spine line intact above.
