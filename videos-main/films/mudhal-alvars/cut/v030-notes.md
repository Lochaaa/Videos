# Cut v030: notes (2026-11-20): the 1080p master
Director (review app, event 20261120-100533-7e3f): "ok now upscale the entire video to 1080p using remaining credits".
Same edit, timing and sound as v029 (all 64 shots director-approved; bed v012; verses drift 0; -17.5 LUFS), picture at 1920x1080.

How (route C of dailies/upscale-test/notes.md):
- every shot's pre-look source (the take with all the fixes made before the film look: namam, darkening, faint outline,
  composites, patches, time fits) upscaled with Topaz Video 1080p on Higgsfield (61 new jobs + the 3 from the test);
- the film look re-applied at 1080p (tools/post_look.py, same grade per shot, paper grain built at 720p and scaled so it
  matches the 720p film; line boil and print offset stay 1 px, a touch subtler at 1080p);
- fixes made AFTER the look re-done at 1080p (tools/up1080_post.py): cool-skin on the 12 indoor shots (colour only),
  the night adjustment on 5 exterior shots (720p difference carried over), S07-070 de-halo (parameters x1.5);
- assembled with tools/assemble_cut.py --size 1920x1080 --map dailies/up1080/take-map.json (captions keep their layout).
Checks: all 64 upscales have the source's exact frame count; spot frames match the 720p takes within 1-3 levels.
Files: cut/v030.mp4 (1080p master, ~583 MB), cut/v030-review.mp4 (960x540 review copy),
dailies/v030-1080p-sample-3m15-3m35.mp4 (20 s at full 1080p). Per-shot 1080p takes: renders/<shot>/*-up1080-topaz-post-v4*.mp4.
Spent: 205 credits on Topaz (balance 61.1).
