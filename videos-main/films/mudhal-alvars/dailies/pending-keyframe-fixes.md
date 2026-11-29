# Pending keyframe work (2026-11-17)

Director is travelling; NO new jobs until the director says "continue". All items below are free Codex runs.

## Done while the director was away
- Dark-room relight of 16 dark-storm interior shots with Alvars finished (all OK): S02-050/060/070 v2, S03-020 v2, S03-030 v4, S03-040 v2, S03-050 v2, S03-060 v4, S04-020 v3, S04-030 v2, S04-040 v2, S04-050 v2, S04-060 v2, S05-010 v2, S05-020 v3, S05-030 v2 (start). The room is near-black and the Alvars are readable in cold door light. Review page rebuilt: `dailies/keyframes-s01s05-review.png`.
- Note: S05-030's END frame (`key-end-v1`, gold presence) was not relit; the gold arrives in that shot, so it still matches.

## Fixes to run after the director returns (Scenes 6-9, found in review of key v1)
- **S06-040** (lamp kindles): the start frame already shows a tiny flame; the shot starts with a dry wick. Plan: keep v1 as the END frame; paint the START by an edit (no flame, no glow on the wick).
- **S08-010** (radiance swells): the light is a ball in front of Bhoothathalvar's chest (light-on-a-body). Plan: restage like S05-030 (high angle from the rafters, light over the empty floor), relit for one-lamp to darshan.
- **S09-040** (dawn title): Codex painted the title text into the image. Plan: clean plate with no text; the title card is added in the edit.
- Watch: Bhoothathalvar tends to tip his head back (S07-010/020/040). The director flagged this in S03-030; ask before changing.

## Open director decisions
1. Approve the Scenes 1-5 keyframes (after the dark relight) and the Scenes 6-9 keyframes, or give notes per shot.
2. S05-030: keep the high-angle camera (the glow-test pair) instead of the storyboard's head-height master?

## Review pages
- `dailies/keyframes-s01s05-review.png` (rebuild after the relight with `tools/keyframe_contact.py mudhal-alvars <out> S01 S02 S03 S04 S05`)
- `dailies/keyframes-s06s09-review.png`

## Director back (2026-11-17, evening)
- New idea, approved shape: three eye ECUs S05-012 (Poigai), S05-014 (Bhoothathalvar), S05-016 (Peyalvar) after S05-010, dark-storm, 1.3 s each. Start v1 + end v1 (by edit) queued: `dailies/run-queue-key-eyes-and-fixes.txt`, then `run-queue-key-end-v1-eyes.txt`.
- Fixes queued in the same run: S08-010 v2 (high-angle restage), S06-040 v2 (unlit START by edit; v1 copied to `S06-040-key-end-v1` as the END), S09-040 v2 (clean plate by edit).
- Builder gained EDIT mode (`--from <tag> --end` / `--edit "change"`) and an ECU rule.
- Results: eyes start/end v1 OK (`dailies/eyes-ecu-v1-review.png`); S05-016 v2 + end-v2 replace v1 (v1 had lightning-bolt shapes in the pupils and frightened round eyes). S09-040 v2 clean. S08-010 v2: light off the chest, low over the floor like S05-030 (camera only slightly high). S06-040 v2 FAILED (the edit copied the style anchor's three saints; the anchor is no longer attached in EDIT mode); v3 OK, an exact unlit/lit pair with key-end-v1 (`dailies/fixes2-review.png`).
- Director notes on the eyes (white patch = the pale light band; keep DARK before the Lord; Peyalvar surprised not frightened) applied. Current pairs, awaiting approval (`dailies/eyes-ecu-v2-dark-review.png`): S05-012 key-v2 / key-end-v2; S05-014 key-v3 (eyes closed; v2 had opened them by mistake) / key-end-v2; S05-016 key-v3 / key-end-v3.
- Approved by the director and set keyframe_ok: S06-040 (v3 start + end-v1), S08-010 v2, S09-040 v2.
- Director asked if the eyes-only ECUs read as the same characters: only partly (beard/clean-shaven cues cropped, Poigai loose hair, over-detailed lashes). Director OK'd a choker CU (hairline to upper lip). New pairs, awaiting approval (`dailies/eyes-cu-choker-review.png`): S05-012 key-v3 / key-end-v4; S05-014 key-v4 / key-end-v4; S05-016 key-v4 / key-end-v5. The end frames are POST-GRADED (tone-matched to their starts, no regeneration): the edits had come out 30-60% brighter.
- Director: S05-030 keeps the high-angle camera (recorded in shots.yaml).
- LIGHT RAMP (director 2026-11-17) done, awaiting approval: strip `dailies/light-ramp-s05-s09.png` (latest start frames, mean luma). Relit by edit: S05-030 end-v2, S05-040 v2, S05-050 v4, S05-060 v3, S06-010 v2, S06-040 v4 + end-v2, S06-050..080 v2, S07-0x0 v2, S08-010 v3, S08-020 v2. Then POST-GRADED (luminance-only gamma, hue kept) because step 3 came out as bright as the darshan: S07-010..070 v3, S08-010 v4, S08-020 v3. Ramp now: dark 22-40 | glow 31-53 | first lamp 26-52 | lamp of love 59-79 | swell 89-110 | darshan 108-130.
- Open: the vision shots S06-020/030 (81/99) and S07-030 (89) are unchanged and bright between dark interiors; ask the director.

## Motion wave 1 (director "ok", 2026-11-17)
- 29 Seedance 2.0 jobs submitted (720p std, silent, 562.5 credits): ids in `dailies/motion-v1-wave1-jobs.json`, prompts `prompts/<shot>-motion-v1.md` (S05-030: `S05-030-motion-stylec-v3.md`), media ids `dailies/motion-v1-wave1-media.json`.
- HELD for director approval of new frames: S03-050 (new start v3: about to sit; v2 = end), S04-050 (new start v3: Peyalvar ducking in; v2 = end), S04-040 (end-v1 too wide/spacious; repaint the end from S04-050 v2 minus Peyalvar).
- Wave 2 frames ready: S07-030 start v2 (unlit; v1 = end), S08-030 start v2 (radiance only; v1 = end), S08-010 end-v1, S08-100 end-v1.
- Wave 1 DONE: 32/32 takes OK (621 credits total), post look applied, reel `dailies/motion-v1-wave1-reel.mp4` (124.8 s), strips `dailies/takes-v1-s01s02.png`, `-s03s04.png`, `-s05.png`.
- Fixed free: S02-070 (Seedance added a LIT niche lamp; painted out per frame with tools/paint_out.py -> take-01-patched-post), S04-030 (Poigai stands and leaves frame at ~3.0 s; trim 0-2.9).
- Retakes proposed (need director yes, 58.5 credits): S02-040 (added a lit lantern on the hut wall; camera pans so no patch), S05-040 (Peyalvar's chest mark glows like a lamp), S05-060 (the glow sits on Bhoothathalvar's joined hands/chest).
- BUG FOUND (2026-11-17): tools/post_look.py's boil step (displace with gray maps) turned every post video GRAYSCALE; the wave-1 reels (and the earlier style-test post videos) were effectively black and white. Fixed (gbrp); all wave-1 takes re-posted as `*-post-v3.mp4` with the director's grade D (`storm-colour`) on dark shots, `presence` on lit ones.
- Retakes: S02-040 take-02 good (no lantern). S05-040 take-02 + tame_glow (chest no longer a lamp). S05-060: glow baked into the keyframe; stand-in take-01 + tame_glow; keyframe v4 repainted (no hot spot) for a proposed retake (22.5).

## Motion wave 2 (director "Approved and yes", 2026-11-17)
- 31 Seedance 2.0 jobs submitted (652.5 credits): `dailies/motion-v1-wave2-jobs.json`. Prompts `prompts/<shot>-motion-v1.md` (several patched before sending: light-hold rule, Perumal gestures, gaze toward the Lord, no title text).
- Scenes 6-9 face repaints approved (simple smile / level heads), recorded in shots.yaml.
- Wave-1 face/mark retakes all back; S05-060 pair retake running.
- Wave 2 DONE: 31/31 takes OK, post-v3 (presence / darshan / none for visions and dawn), reel `dailies/motion-v1-wave2-reel.mp4` (131.5 s). Strips `dailies/takes-w2-s06.png`, `-s07.png`, `-s08s09.png`.
- S08-030: Lord partially formed for ~1 s; fixed free by an edit dissolve (take-01-patched-post-v3).
- Retakes proposed (45 credits, need director yes): S07-060 (glowing aura spreads from Peyalvar's chest over his head), S07-070 (halo glow blooms behind Bhoothathalvar's head). Prompts ready: prompts/S07-060-motion-v2.md, S07-070-motion-v2.md.

## Cut v001 (2026-11-17)
- Director approved all motion ("all cuts look good"): 63/63 motion_ok, selected takes recorded in shots.yaml.
- cut/v001.mp4 assembled by editor-sound (6146 frames = sum of shot frames; verses placed sample-accurate; temp captions; verse subtitles from script.md). tools/assemble_cut.py, tools/clean_verse.py.
- Blind critic: 5/10 overall, report dailies/critic-v001.md (shot ids mapped). Verified the S04-060 flicker.
- Dailies page: https://claude.ai/artifact/ETJJQDoaLsneh6RgbW6SdL (tools/build_dailies.py + dailies_template.html; republish the same file path dailies/site/index.html). Director notes save to db collection `reviews` (doc per shot id + `cut-v001`).
- Open: verse-subtitle wording confirmation; subtitle placement over Perumal; three verse cuts mid-phrase; voices (paid test); music/SFX; critic fixes (S04-060 flicker, S08-030 dissolve, hut-exterior glow, audio tails).

## Notes on cut v001/v002 (director, 2026-11-18): candidates awaiting approval
- Approved retakes (critic): S04-060 -> key-v6 (tone-matched v5), S05-010 -> key-v4 (from v3), S05-040 -> key-v4 (from v3).
- S04-050 (director: "transforms", lips together): start key-v7 (from v6), end key-end-v5 (from end-v4, same wide framing as the start).
- S03-060: keyframe unchanged; motion retake with turn-taking.
- S05-020: remove (recommended) or replace; waiting on the director.
- S01-040: fixed free (take-01-patched-post-v3), in the next cut.
- Review sheet: dailies/notes-v002-keyframes-review.png. Quote: 94.5 credits (S04-050 5 s 22.5; S04-060, S05-010, S05-040, S03-060 4 s 18 each).

## Cut v003 (2026-11-18)
- Five retakes sent (94.5 credits; balance 1,131.66): S03-060 t03, S04-050 t03, S04-060 t03, S05-010 t02, S05-040 t03 (patched). Selected for v003; status keyframe_ok until the director approves the motion.
- S05-020 omitted (director: "your call"). S01-040 lamp fix in.
- cut/v003.mp4: 6050 frames (4:12.08), 62 shots; verses placed as before, 4 s earlier.
- Blind critic v003: 5/10 (dailies/critic-v003.md). New verified issue: S08-020 niche lamp unlit + different bowl.
- Dailies republished (same URL), version 3: per-cut data in dailies/dailies-v003.json; deltas vs v001.
- Director deferred ("later"): hut layout S08-030/080/100 (72), shawl S03-030/S04-020 (40.5), hold trims.

## PAUSED 2026-11-18 (director left for the office: "complete all the pending Higgsfield calls, then we continue")
- Higgsfield: nothing pending. Last spend: S08-120 take-03 (36). Balance ~968.86.
- Cut v006 sent (Perumal retakes S08-090/110/120 take-02, S08-100 arm marks + lamp fixed). Awaiting director: motion approval of S08-090, S08-110 (take-02) and S08-120 (take-03-retimed, eyes open).
- NEW VERSES (director's take2 recordings, audio/recordings/v*-take2.m4a) — verse job STOPPED mid-way at the director's request. Done so far:
  - stems: audio/stems/v{1,2,3}-clean-t2.wav (+json); subtitles: audio/verse-subtitles-v2.yaml
  - shots.yaml: Scenes 6–8 verse shots RE-TIMED to take2 (duration_s + audio_in/out; scene headers updated). => shots.yaml no longer matches the old stems; DO NOT assemble with the old stems.
  - NOT done: tools (assemble_cut.py --verse-subs / slow-fit, mix_sound.py --verse-subs), tonic re-check vs 142.0 Hz, bed re-render for the new EDL, script.md running-time note, cut v007.
- Resume: finish those steps, assemble v007 (new verses + S08-120 take-03-retimed), verify, send.

## Cut v008 (2026-11-18) — RESUMED and finished after the pause
- Director: "If there are no reshoots required, then I am aligned. Let's go for it." -> take2 verses stitched in; no reshoots, no credits.
- cut/v008.mp4: 6350 frames (4:24.58). v007 exists but peaked 0.0 dBTP (lamp sound on V1's loudest syllable); v008 ducks it. Watch v008.
- Take2 verses are higher: V1 Sa 170.0 Hz (+311 c), V2/V3 Sa ~181.85 Hz (+437/+419 c). Two drones (170 / 181.85, switch at Scene 7); presence music x1.2319, darshan music x1.3102 (pitch shift, tempo kept) — listen; regenerate in key if they sound unnatural (~11-22 credits).
- Slowed >15%: S06-030 1.175x, S07-030 1.165x, S07-040 1.155x, S08-060 1.31x, S08-070 1.24x. V2 S07-040/050 cut still mid-phrase (no pause in take2).
- Awaiting director: motion approval S08-090, S08-110 (take-02), S08-120 (take-03-retimed).

## Cut v011 (2026-11-18): item 5 done
- Spent: Seedance 2.5 test on S04-050 (70; notes dailies/s25-compare-notes.md) + item 5 (96.5). 
- Awaiting director motion approval: S08-060, S08-075, S08-090, S08-115, S08-110 (take-02), S08-120 (take-03, eyes open, now 5 s).

## 2026-11-18: all Scene 8 approved ("All S-08 shots are good"); cut v012 (look B, boil 1) is current. All 64 shots motion_ok.

## 2026-11-18: S03-050 too bright (director, v012 1:03-1:05)
Graded to the take's own dark ending (tools/regrade_take.py) -> S03-050-take-02-dark-post-v4.mp4; cut v013. Awaiting the director's look. If S03-050 is ever reshot, its start keyframe (key-v4, warm-lit) needs darkening first.

## 2026-11-18: cut v014 (director notes on v013)
- "darken it": S04-050, S04-060, S05-010 graded to the hut dark-storm level (regrade_take.py --match-post) -> *-dark-post-v4.
- Namam red line stops above the white base: S05-024 (Bhoothathalvar, 1:42), Perumal S08-070/080/110/120 (fix_namam_red.py). S08-030 left (too small; partial fix would flicker).
- Keyframe follow-up for any future reshoot: S03-050 start key warm-lit; S05-024 and Perumal keys have the red line through the base (fix the keys before reshooting).

## 2026-11-18: cut v016
- S02-020 restaged toward the hut (take-05), S03-020 cloth stays on the floor (take-02). Both await motion approval (status keyframe_ok).
- Continuity note, not acted on: S02-010 has the pink cloth over his head like a hood; S02-020 has it on the shoulder (as the earlier approved frames did).

## 2026-11-18: cut v017 (for outside viewing)
- S03-020 kept at take-01 (director). Retry later with key-v6 / key-end-v5 (thread left shoulder) if wanted; film-wide poonal audit stopped at the director's request (not seen elsewhere).
