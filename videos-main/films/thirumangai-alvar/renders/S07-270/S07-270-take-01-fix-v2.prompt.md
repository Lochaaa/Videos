# S07-270 take-01-fix-v2: REJECTED (hard seam), use S07-270-take-01-fix-v2b-post.mp4

Made 2026-11-23 with _footfix/paste_take_v2.py (key-v1c.png + paste-mask-v2.png), then post_look as usual.
Defect found in QA: a hard horizontal seam at y 760 across the instep light shape and the floor just right of the
ankle, in every frame. Cause: the script composited only inside its colour-fit box FIT (top edge y 760), while the
taller v2 mask reaches up to ~y 733. Fixed in _footfix/paste_take_v2b.py (composite over a box containing the whole
mask) -> S07-270-take-01-fix-v2b.mp4 / -fix-v2b-post.mp4. Files kept, not used.

Commands as run (from renders/S07-270/):
    python3 _footfix/paste_take_v2.py S07-270-take-01.mp4 S07-270-take-01-fix-v2.mp4 </dev/null > _footfix/paste_take_v2.log 2>&1
    python3 ../../../../tools/post_look.py S07-270-take-01-fix-v2.mp4 S07-270-take-01-fix-v2-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null
