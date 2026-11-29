# Cut v002: notes (showrunner, 2026-11-18)

Built by `tools/assemble_cut.py mudhal-alvars v002`. **6146 frames = 4:16.083, durations unchanged from v001.** No credits spent: every change is a free fix of an approved take, or an edit/sound/caption change. The director approved these free fixes after the blind critic's report on v001 (`dailies/critic-v001.md`).

## What changed since v001

**Picture: free fixes.** Each one is a new file; `motion.select` points at it and `motion.approved` stays the director's take.

| Shot | Critic's note on v001 | Fix | New file |
|---|---|---|---|
| S01-010 | Lightning bolt frozen ~2.5 s at the open | Raw frames 0-53 all hold the bolt. Now (in frame pairs, because the post look runs on twos): strike, dip to dark, re-strike, flash decays into the dark storm. The dark storm is stretched 1.56x with frame blending to keep 6 s. | `S01-010-take-01-patched4-post-v3.mp4` |
| S01-030, S02-030 | Hut glows sunset-orange at night, right after "every lamp had gone out" | Warm pixels darkened by about a third, partly desaturated and cooled toward storm light. Sky, rain, foliage and the paper border are untouched; the frame stays in colour. | `*-take-01-post-v3-night.mp4` |
| S03-010, S04-010 | Hut wall glows orange | Same night fix, **only in boxes the character never enters** (the door, the wall right of it, the thatch and low wall). Skin and angavastram are untouched. **Partial:** the wall directly behind each Alvar keeps its colour. | `S03-010-take-02-post-v3-night.mp4`, `S04-010-take-01-post-v3-night.mp4` |
| S05-022 | One blown-out white frame on Poigai's face | Raw frames 28-39 carried a white lightning flash while the eyes open. Replaced by the dark frames either side: eyes half open, a 4-frame blend, then eyes wide. The shot stays dark. | `S05-022-take-01-patched-post-v3.mp4` |
| S08-030 | Muddy, greenish double-exposure dissolve into the Lord | Rebuilt from the raw, so the paper texture is no longer doubled. The cut now dips through warm gold light that peaks mid-transition and hides the overlap. The timing is the same as before. The complete form is spread over the rest of the shot instead of freezing for its last 0.7 s. | `S08-030-take-01-patched2-post-v3.mp4` |

**Finish (whole film).**
- Before the captions, the picture gets a light deband (`gradfun=1.2:16`) and fine temporal grain (`noise=c0s=3:c0f=t+u`). This works against the posterised darks the critic saw at 00:34-01:03.
- The master is encoded at CRF 15 (v001: 16).
- Check with the shadows stretched (`scratchpad fix2/ba-posterised-darks.png`): the blocky flat patches in the dark walls become fine grain. The very darkest areas, such as the dark doorway at S03-030, still show soft blobs, because these are in the source takes.
- The review copy is bitrate-capped and smooths most of the grain away.

**Sound.**
- Each verse's room-tone tail now fades out over 1.2 s, ending around -66 dBFS before silence, instead of cutting hard to digital silence. These are the tails at 02:27, 02:58 and 03:49.
- Every fade starts after the last sung phrase:
  - V1: fade at 20.99 s, last phrase ends at 19.93 s.
  - V2: fade at 19.71 s, last phrase ends at 18.65 s.
  - V3: fade at 25.94 s, last phrase ends at 22.0 s.
- Verse placement is unchanged and sample-exact (measured offset error 0 samples on V1-V3, in both the master and the review copy).
- Loudness is -15.9 LUFS, true peak -2.7 dBTP.

**Captions.**
- The narration lines that restated the verse are gone: S06-070, S07-060 and S08-120 (director, script v5). The closing line at S09-010 stays.
- The V3 subtitle reads "I have seen Lakshmi;" (director: never "the Lady").
- There are 33 cues (v001 had 38).

**Tool change.** `tools/assemble_cut.py` now:
- uses `motion.select` when it is set, and otherwise `motion.approved`;
- adds the tail fade (TAIL_FADE_S);
- adds the FINISH deband and grain;
- encodes the master at CRF 15.

## Verified
- 6146 frames in both `v002.mp4` and `v002-review.mp4`. Each shot's frame count was checked in the dry pass.
- Every cut frame matches its intended source frame: the median PSNR is 52.3 dB against the source, and no shot's first or last frame matches a neighbouring source frame better. S09-040 is lower only because of the title-card placeholder.
- Audio: 12,292,000 samples (6146 x 2000), as expected.

## Unchanged and still flagged
- S04-030: the last frame is held 2 frames.
- S07-070: the last frame is held 1 frame. (Both are as in v001.)
- Still missing, as in v001: narration and dialogue voices, music, effects, the designed title card and the final subtitle style.
