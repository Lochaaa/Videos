# S05-230 take-01-fix: the glowing figure of light and its glow removed (no new generation, free)

Director note 2026-11-23 on the §5 cut S05-v004: "remove the same glow that appears at 1:51 again". In S05-v004 this
shot fills 107.29-113.29 s. The 3 s raw take is retimed x1.25 and then held for 2.25 s. From frame 45 (1.50 s) of the
raw Wan take, a glowing figure of light grows on the track in the background centre (x ~440-700). At full strength it
washes the banyan, track and canal with warm light (+90 levels at the figure), and also the hand (+18), the landed sword
(+7) and the near foot (+6).

USE: `S05-230-take-01-fix-post.mp4` (Style C look). `S05-230-take-01-fix.mp4` is the raw-rate fixed take (30 fps).
Source: `S05-230-take-01.mp4` (raw Wan, 1920x1078, 30 fps, 90 frames), not modified. Old `S05-230-take-01-post.mp4` kept.
NOTE FOR THE CUT: S05-v004 builds this slot from the RAW take ("retime + living hold", base raw). A new cut should
point that fill at `S05-230-take-01-fix.mp4`, or it brings the glow back.

## Method (`_glowfix/fix_glow.py`)
After about frame 40, nothing in this take moves except the glow:
- hand, sword and legs: phase-correlation shift from frame 44 to 89 <= 0.08 px, structure NCC 0.97-0.99;
- the sword has landed by about frame 36;
- the landing's dust puff still drifts 1-2 levels per frame at frames 41-44.
So the clean plate is the take's own frame 44, the last frame before the glow.
- T0 = 45: the first frame whose glow zone is > 1.0 level above the 5 frames before (96.9, 97.0, 97.3 -> 99.6, 112.2).
- Spill map: |median(frames 70-89) - frame 44|, blurred with sigma 9. The glow lifts the whole picture by > 3 levels
  (even the sky and legs by about 4), so the replaced region covers 1,952,869 of 2,069,760 px. The 15,840 px left
  untouched have spill <= 2.8 levels.
- Frames < 45 are untouched: the sword falling and landing are exactly the take. Frames >= 45 = `frame*(1-w) + frame44*w`
  (w feathered with sigma 15).
- The falling and landed sword, the hand and the legs are therefore the take's own drawing in the same place, without
  the glow's light on them.
- Film look re-applied exactly (same swscale accurate-rounding read/write as S05-080).

## Commands (from renders/S05-230/)
    python3 _glowfix/fix_glow.py S05-230-take-01.mp4 S05-230-take-01-fix.mp4 </dev/null > _glowfix/fix_glow.log 2>&1
    python3 _glowfix/qa_scan.py S05-230-take-01.mp4 S05-230-take-01-fix.mp4 > _glowfix/qa_scan.log 2>&1
    python3 ../../../../tools/post_look.py S05-230-take-01-fix.mp4 S05-230-take-01-fix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null
    python3 _glowfix/ba_sheet.py S05-230-take-01-post.mp4 S05-230-take-01-fix-post.mp4 _glowfix/qa-before-after.png 0.5,1.0,1.45,1.6,2.0,2.5,2.95
Outputs: -fix.mp4 1920x1078, 30 fps, 90 frames, 3.00 s. -fix-post.mp4 1920x1078, 24 fps, 72 frames, 3.00 s (same as the old -post).

## QA
- Full-frame residue scan (`_glowfix/qa_scan.log`), every frame 45-89:
  - vs the clean frame: mean <= 1.19, p99 <= 3.7 levels.
  - Largest blob > 8 levels brighter: 0 px.
  - Glow-zone mean (x 430-700, y 250-830): raw 97 -> 183, fixed flat at 97.1.
  - Frames 0-44 differ from the raw only by re-encode (max 37 at saturated edges).
- Post files: glow-zone mean per 0.5 s is old -post 93 -> 180, new -fix-post 93-95 (flat).
- Sheet `_glowfix/qa-before-after.png` (0.5, 1.0, 1.45, 1.6, 2.0, 2.5, 2.95 s): the sword's fall and landing are
  unchanged. From 1.6 s there is no figure, no warm wash, and the hand, sword and foot are unlit by it.
- Limits:
  - From 1.50 s the picture is a held drawing (frame 44 plus the look's boil and texture). In the take everything was
    already still there except the glow and a faint fading of the landing dust; that small fade is lost, and the dust
    holds as at 1.47 s.
  - The director asked to keep the hand and legs "exactly as in the take". Their shape, pose and paint are the take's
    own; only the glow's light on them (+18 on the hand) is gone. If the director wants that light kept, it can be
    redone with the hand masked out of the plate.
