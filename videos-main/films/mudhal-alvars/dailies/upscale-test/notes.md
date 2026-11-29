# 1080p upscale experiment (2026-11-20)

Director request: "Do an experiment for upscaling the video to 1080p. Make sure you include Seedance 2.5."
Test shots (simple chains, three lighting worlds): S02-010 storm (rain, foliage, profile face + marks),
S05-060 dark hut (three faces, tiruman, neck marks), S08-040 darshan (Perumal face, ornaments, garland + Alvars).

Watch: `dailies/upscale-test/upscale-test-compare-v1.mp4` (13 s, 1920x1080, six versions side by side, every tile at
true 1080p pixel size: watch full screen). Stills: `*-face-zoom.jpg`, `*-finished-route-zoom.jpg`, `*-crops.jpg`,
`S08-040-seedance25-vs-original-full.jpg`. Full 1080p files sit next to each take in `renders/<shot>/` (`*up1080*`).

## Routes

| | Route | Cost / 4 s shot | Whole film (63 shots) | Result |
|---|---|---|---|---|
| A | today: 720p film, plain resize | 0 | 0 | soft; reference |
| B | plain resize of the original, film look applied at 1080p | 0 | 0 | same softness as A, crisper paper grain |
| C | **Topaz 1080p on the original take, then the film look at 1080p** | 3 | ~190 credits | crisp lines, faces/marks/thread faithful, no added flicker; grain identical to the film |
| D | ByteDance upscaler (aigc preset) on the original, then the look | 0.8 (1.0 for 5 s) | ~55 credits | most detail, but slightly redraws features: eyes and lips more outlined, more "digital" |
| E | **Seedance 2.5 video_edit 1080p** (prompt: change nothing) | 81 | ~5,100 credits | composition/motion kept, but it REDRAWS: Perumal's eyes and expression changed, and the namam's red line now runs down into the white base (the error fixed by hand on 2026-11-19). Least added detail of the AI routes. Not suitable |
| F | Topaz on the finished 720p shot (look and fixes baked in) | 3 | ~190 credits | keeps every fix with no rework, but sharpens the look itself: colour fringes and paper grain turn crunchy |
| G | ByteDance on the finished 720p shot | 0.8 | ~55 credits | as F, crunchier, small mouth/eye redraws |

Measured on the originals (detail = Laplacian variance at 1080p, higher = sharper; flicker = mean frame-to-frame change):
S08-040 detail: resize 193, Seedance 2.5 346, Topaz 610, ByteDance 1312. Flicker equal to the original on every
route (1.27-1.50 vs 1.36), so no AI shimmer. Seedance 2.5 differs from the original by 6-8 levels per pixel (Topaz ~5).

## Notes
- Seedance 2.5 regeneration from the keyframe (omni_reference, 1080p) was priced at 64 credits / 4 s (~4,000 for the
  film) and would need every shot re-approved and every fix redone; not tested.
- `tools/post_look.py --tex-base 1280x720` (new) builds the paper texture at 720p and scales it, so the 1080p grain
  matches the film. Boil and print offset stay 1 px (they are whole pixels), which is slightly subtler at 1080p.
- Plan for route C across the film: 62 of 63 shots still have their pre-look source (original, patched, time-fit,
  namam-fixed, darkened, arm-fixed); upscale that, re-apply the look, then re-run cool-skin (12 shots, colour only,
  resolution independent). S07-070 (dehalo after the look) needs one manual pass. Trims and EDL unchanged.
- A free local AI upscaler (Real-ESRGAN, animation-video model) was downloaded to the scratchpad but running it was
  blocked by the session's permission check; it needs the director's permission to try.

Spent: 104.26 credits (Seedance 2.5 81, Topaz 6 x 3 = 18, ByteDance 6 jobs = 5.26). Balance 428.10.

## Status
2026-11-20: parked by the director ("dont upscale to 1080p yet. we ll do that later"). No upscale of the film until asked.

2026-11-20 (later): done for the whole film at the director's request: route C, cut v030 (1080p master). See cut/v030-notes.md.
