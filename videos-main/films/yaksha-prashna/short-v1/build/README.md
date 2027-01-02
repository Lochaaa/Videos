# Yaksha Prashna short v1 (DRAFT, awaiting the director's approval)
1080x1920, 24 fps, 66.5 s. Original paintings made locally with Z-Image-Turbo (Apache 2.0), then moved in 2.5D.
Order: `vo.py` narration, `enc.py` + `fast.py` paintings (used: 04b, 05b, 14b in place of 04, 05, 14), `post.py` upscale and depth,
`snd.py` score and caption timing, `go.sh` render. `film.py` and `snd.py` reuse the engine in
`../../../mudhal-alvars/marketing/teaser-v1/build/` (expected at `../f/`). Media and models are not stored in git.

## Blender version
- `blender_build_short_v2.py` builds the whole short as a Blender scene (paintings, depth, mist, rays, specks, ripples, flash, captions, sound). It supersedes `blender_build_short.py`, which is kept for reference.
- `blender_render_headless.py` renders it without a window, using Cycles on the CPU. Its paths point at the original working folder; change them before use.
- Status: draft, awaiting the director's approval.
