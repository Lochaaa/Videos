# S07-270 take-01-fix-v2b: the Lord's LEFT foot (inner side) carried into the existing take (no new generation)

Director note 2026-11-23 on S07-270-take-01-fix-post.mp4: "these are two right foots. need a left foot".
This take carries key-v1c.png's stepping foot (LEFT foot seen from its inner side: big toe near and leading, smaller
toes behind it, arch visible) into every frame of the raw Wan take. See key-v1c.prompt.md for the drawing.

USE THIS ONE: S07-270-take-01-fix-v2b-post.mp4. (S07-270-take-01-fix-v2*.mp4 has a hard horizontal seam at y 760 and
is rejected, see S07-270-take-01-fix-v2.prompt.md; take-01-fix*.mp4 is v1 with two right feet.)

Source: S07-270-take-01.mp4 (raw Wan, 1918x1080, 30 fps, 120 frames). Not overwritten.

Commands (from renders/S07-270/):
    python3 _footfix/paste_take_v2b.py S07-270-take-01.mp4 /dev/null --preview 44 <png>
    python3 _footfix/paste_take_v2b.py S07-270-take-01.mp4 S07-270-take-01-fix-v2b.mp4 </dev/null > _footfix/paste_take_v2b.log 2>&1
    python3 ../../../../tools/post_look.py S07-270-take-01-fix-v2b.mp4 S07-270-take-01-fix-v2b-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null

_footfix/paste_take_v2b.py = paste_take.py (v1 method: per-frame affine ECC to key-v1 on the foot/floor outside the
mask, warp key-v1 / key-v1c / paste-mask-v2, per-frame colour gain+offset and sharpness match measured in box FIT,
alpha composite) with key-v1c.png and paste-mask-v2.png, and the composite applied over box PASTE
(1040, 700, 1660, 1060), which contains the whole taller v2 mask (logged mask weight outside PASTE: <= 0.008).
Output: -fix-v2b.mp4 30 fps, 120 frames, 4.00 s; -fix-v2b-post.mp4 24 fps, 96 frames, 4.00 s, 1918x1080 (same as the
old -post).

QA (sheets in _footfix/):
- qa-before-after-v2b.png: old -post | v1 fix | v2b at 0.0, 1.0, 1.46, 2.0, 2.5, 3.0, 3.96 s: the inner-side left foot
  holds in every sample, no ghost of the old toe row, sole/arch shadow sits on the floor.
- qa-bothfeet-v2b.png (1.46 s, the director's 2:36): reads as a right foot on the lotus (outer side, toes fanned)
  and a left foot stepping onto the stone (inner side, big toe leading, arch).
- qa-seam-raw-v2-v2b.png: raw | v2 | v2b at frames 1, 60, 120 at 400 %: the v2 seam at y 760 is gone in v2b (row
  jump across y 759/760 is 1.24x the local median at worst, v2: 1.7-2.6x).
- qa-ankle-old-vs-v2b.png: the top ink contour and light shape under the anklet are continuous at 1x and 2x.
- Outside the (dilated) mask: re-encode noise only (<= 0.12 % px > 14 levels).
- Temporal: pasted foot changes 0.21/0.10/0.19 (BGR) per frame on average, the untouched skin above 0.35/0.14/0.37:
  no flicker or pop. ECC cc 0.995 at the start, 0.85 at the end (Wan texture drift; contours line up).
- Limit: the foot is a still carried by the tracked transform, so it lacks the take's own texture shimmer; the
  post look's boil and texture cover it, and the foot is planted on the floor in this shot.
