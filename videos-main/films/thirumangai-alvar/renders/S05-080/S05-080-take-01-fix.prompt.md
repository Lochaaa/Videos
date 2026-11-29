# S05-080 take-01-fix: the glowing figure of light and its glow removed (no new generation, free)

Director note 2026-11-23 on the §5 cut S05-v004: "remove the faint glow at 0:42". In S05-v004 this shot runs
37.79-42.58 s, so 0:42 = 4.2 s into the shot. From frame 61 (2.03 s) of the raw Wan take, a white-gold human figure of light
grows on the road at frame left and washes the left half of the picture (banyan, road, canal, paddy, cloth, jewel
chest) with warm light. By the end it is +100 grey levels in the glow zone. The fix removes the figure and all of its
light; the couple are the take's own pixels.

USE: `S05-080-take-01-fix-post.mp4` (Style C look). `S05-080-take-01-fix.mp4` is the raw-rate fixed take (30 fps).
Source: `S05-080-take-01.mp4` (raw Wan, 1920x1078, 30 fps, 150 frames), not modified. Old `S05-080-take-01-post.mp4` kept.

## Method (scripts in `_glowfix/`)
The camera is locked and the left background never moves in the take (< 1 grey level change per frame before and
after the glow), so it is rebuilt from the take's own clean frames and held:
1. `build_plate.py` builds the clean plate (`plate.png`, provenance in `plate-src.png`, numbers in `build.json`):
   - T0 = 61: the first frame where the far road under the figure is > 0.6 level above frames 45-55. The plate uses
     frames <= 60 only.
   - The couple in the late frames (ML.png): GrabCut on the median of frames 120-149, seeded by NCC(early, late).
     NCC is local normalised cross-correlation; the glow only changes local gain/offset, so the static background
     scores high and people score low. The mask is closed 21 px, holes filled, dilated 2 px.
   - Per pixel, the latest frame <= 60 in which it is background (frame 60 for x < 825; else NCC with the late
     plate > 0.65, eroded 4 px).
   - A strip behind the elder's early pose (where his hands and arm were in all of frames 0-60; 32,135 px) comes from
     the first frame in 61-110 where it is open, stable background. That pixel is de-glowed with a local linear colour
     map fitted on the known plate around it. The glow is still weak there, so the map is near identity. This keeps the
     road's dark shadow band that the full glow later fills.
   - The rest (9,203 px, a thin band along the elder's late outline) is the late plate de-glowed. Checked where the
     truth is known: mean error 6.7 levels.
2. `render_fix.py`: frames < 61 pass through untouched. In each frame >= 61, inside x < 1100 (fading out over
   1040-1100; nothing right of it is touched), it computes a couple matte and composites `frame*C + plate*(1-C)`:
   - The matte is |frame - plate mapped to the frame's glow| > 28, around a low-NCC core.
   - It keeps only components connected to the couple's late silhouette.
   - From frame 94 (the elder holds still) it is limited to within 15 px of that silhouette.
   - It is not dilated (dilation left a glow halo) and is feathered with sigma 0.8.
   This keeps the elder's own motion (he draws back during 2.0-3.4 s) pixel for pixel.
3. Film look re-applied exactly. Read and write use swscale `accurate_rnd+full_chroma_int+bitexact`, because the
   default rounding shifted untouched pixels by about -1.4 levels in B and R.

## Commands (from renders/S05-080/)
    python3 _glowfix/build_plate.py > _glowfix/build_plate.log 2>&1
    python3 _glowfix/render_fix.py S05-080-take-01.mp4 S05-080-take-01-fix.mp4 </dev/null > _glowfix/render_fix.log 2>&1
    python3 _glowfix/qa_scan.py S05-080-take-01.mp4 S05-080-take-01-fix.mp4 > _glowfix/qa_scan.log 2>&1
    python3 ../../../../tools/post_look.py S05-080-take-01-fix.mp4 S05-080-take-01-fix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null
    python3 _glowfix/ba_sheet.py S05-080-take-01-post.mp4 S05-080-take-01-fix-post.mp4 _glowfix/qa-before-after.png 1.0,2.1,2.6,3.0,3.5,4.21,4.75
    python3 _glowfix/ba_sheet.py S05-080-take-01-post.mp4 S05-080-take-01-fix-post.mp4 _glowfix/qa-before-after-elder-edge.png 2.4,2.9,3.5,4.21 600,150,1300,1078 700
Outputs: -fix.mp4 1920x1078, 30 fps, 150 frames, 5.00 s. -fix-post.mp4 1920x1078, 24 fps, 120 frames, 5.00 s (same as the old -post).

## QA
- Full-frame residue scan (`_glowfix/qa_scan.log`), every frame 61-149:
  - Background left of the couple (x < 790; x < 940 from frame 94) vs the clean plate: mean <= 0.83, p99 <= 3.0 levels
    (re-encode noise).
  - Largest blob > 12 levels brighter than the plate: 0 px.
  - Glow-zone mean (x 300-750, y 250-800): raw 105 -> 201 over the shot, fixed flat at 96.7.
- Right part (x >= 1100: torch, woman, moon) is never modified. Its max per-pixel difference to the raw (up to 43,
  p99.9 <= 18) is chroma re-encode at saturated edges, the same size as in the untouched frames 0-60.
- Post files: glow-zone mean per 0.5 s is old -post 98 -> 198, new -fix-post 94-97 (flat).
- Sheets: `_glowfix/qa-before-after.png` (full frame at 1.0, 2.1, 2.6, 3.0, 3.5, 4.21 = the director's 0:42, 4.75 s)
  and `_glowfix/qa-before-after-elder-edge.png` (the elder's edge and the chest at 2.4-4.21 s):
  - no figure, no warm wash on the banyan, road, canal or cloth;
  - the elder's outline, hands and face are intact, with no halo;
  - the road's shadow band by the chest is continuous.
- Rejected on the way (not delivered):
  - a dilated matte, which kept a 4-8 px glow halo around the elder;
  - a plate whose road patch by the chest was de-glowed from the full-glow frames, which left a pale haze patch;
  - a version that let strong-glow road blobs read as "person".
- Limits:
  - The left background is a held picture from 2.03 s. The take's background was static there too; the torch at the
    right edge is untouched and flickers as before.
  - The couple keep the take's pixels, including any very faint warm light the glow put on the elder's left edge
    (not visible in the sheets).
