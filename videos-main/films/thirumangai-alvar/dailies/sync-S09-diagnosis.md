# §9 narration sync: diagnosis and fix (2026-11-23)

Director's note on `cut/S09-v001-review.mp4` (verbatim): "v9 pause in narration at 00:41, remove it. narration lags
because of it. image starts at 00:47 but narration starts at 00:48-49. sync the video to sound properly"

Fixed in **`cut/S09-v002.mp4`** (review copy `cut/S09-v002-review.mp4`, EDL `cut/S09-v002-edl.json`). The picture is
the same as v001: same shots, same slots, same 84.42 s. Only where the narration plays has changed. The narration
audio was not cut, sped up, stretched or edited.

## 1. What went wrong

The recording is fine, and the 0:41 pause is not in it. The cause is the sentence timing file
(`narration-timing-v2.json`). It put five §9 sentences on the wrong part of the recording, from the end of N09-005
onwards.

v2 was made by matching script sentences to the recording's pauses. It assumed every script sentence is spoken. The
mangala slokam (N09-010, "శ్రీమదాలి శ్రీనగరీనాథాయ …") is **not** in the recording. In its place the recording has
**7.24 s of digital silence (1201.06-1208.30)**, the same way it leaves gaps for the five pasurams. With one sentence
too many for the speech before that gap, each boundary from N09-005's end onwards moved back one pause:

| id | text (start) | v2 start-end | true start-end (measured) | how the true position was found |
|---|---|---|---|---|
| N09-005 | ఆ దివ్య మంగళ విగ్రహం … మామునులు కీర్తించారు | 1178.56-**1185.83** | 1178.56-**1187.89** | v2 ended the sentence at a 0.39 s breath after "అని". Its last words "మణవాళ మామునులు కీర్తించారు" run to 1187.89 |
| N09-006 | ఒకప్పుడు నీలుడు | **1186.22**-1187.89 | **1189.11**-1190.42 | "ఒకప్పుడు" matches N02-011's at 1189.11 (score 0.85, next best 0.70). "నీలుడు" matches N01-011/N04-017/N04-021 at 1189.8 (0.87-0.88) |
| N09-007 | చివరకు, ఆళ్వార్లలో … దివ్యసూరి | **1189.11**-1190.42 | **1190.95**-1194.21 | "చివరకు" matches N09-002's at 1190.93 (0.78, next best 0.70). v2 gave it 1.31 s for 17 syllables (13 syll/s; the film's median is 6.3) |
| N09-008 | ఆ పరివర్తన వెనుక, కుముదవల్లి … | **1190.95**-1194.21 | **1195.30**-1198.71 | "ఆ ప…" matches N01-015/N02-025 at 1195.30 (0.92-0.93). "కుముదవల్లి" matches N03-016/N09-004 at 1197.04 (0.89-0.90) |
| N09-009 | భగవంతుని అపార కృప | **1195.29**-1196.64 | **1199.36**-1201.06 | "భగవంతుని" matches N02-016 at 1199.36 (0.88, next best 0.79) |
| N09-010 | mangala slokam | 1197.05-1201.06 ("spoken") | **not spoken**: 1201.06-1208.30 is digital silence (peak -67 dBFS) | v2 gave it the second half of N09-008 plus N09-009 |

The "true start" column is where the speech actually begins, measured with the same -35 dB threshold as
silencedetect. How each word was located: I took a word from a place where its timing is known, such as the start of
another sentence (the recording is TTS, so the same word sounds almost the same each time). I then searched for that
word in 1184-1202 s by comparing log-mel spectrograms. As a control, every search word also found its known
occurrence: "కుముదవల్లి" at 338.94 and 1172.16, "నీలుడు" at 421.44 and 434.31, "భగవంతుని" at 1153.76.

With the corrected timing, every §9 sentence speaks at 0.85-1.12 times the film's median rate. With v2 the range was
0.67-2.07 times.

The timing file's start times for §9 were already exact. Each sat on a real speech onset, but the onset of the wrong
words. The per-shot `audio_in` values are not involved: §9 has none, and the cut tool ignores them in timed mode.

## 2. What the director heard in v001

Times below were measured in `S09-v001.mp4`'s own audio by finding each phrase of the recording there; every match
scored 0.99-1.00.

| cut time | picture | narration heard |
|---|---|---|
| 32.79 | S09-060 (bronze face) | N09-005 starts: correct |
| 36.42 | S09-060 | "ఒకసారి చూసినవారి…" (second phrase of N09-005; one unbroken sentence, the same in v002) |
| 39.71-40.06 | S09-070 (devotees, from 39.00) | "అని" |
| **40.06-43.50** | S09-070 | **3.44 s of silence: the "pause at 0:41"**. v2 made N09-005 7.66 s long (speech plus pause), but its two shots last 10.71 s, so the cut played silence for the rest |
| 43.50 | S09-080 (Neelan) | "మణవాళ మామునులు కీర్తించారు": the **end of N09-005**, on the wrong image |
| 45.14-48.42 | S09-080 | 3.27 s of silence |
| **48.42** | S09-090 (the saint) | "**ఒకప్పుడు నీలుడు**" (N09-006): this is what the director heard at "0:48-49". It belongs to S09-080, which starts at 43.50, so it is **4.92 s late** |
| 54.21 | S09-100 (Kumudavalli) | N09-007 "చివరకు, ఆళ్వార్లలో…", **5.79 s late** (its shot S09-090 starts at 48.42) |
| 58.51 | S09-110 (moon) | N09-008 first half, **4.30 s late** (its shot S09-100 starts at 54.21) |
| 64.30 | S09-120 (sanctum) | "కుముదవల్లి నాచియార్ ప్రేరణ. భగవంతుని అపార కృప.": N09-009 is **8.10 s late**, and no slokam plays |
| 75.50 | S09-130 | N09-011: correct (it comes after the long silence, which still anchored it) |

## 3. Does the same bug affect §1-§8?

**The wrong-speech problem is in §9 only.** The recording has 14 long pauses (over 1.8 s): 8 section breaks, 5
pasurams and the slokam. v2 expected 13 of them; the slokam's was the only unexpected one. I re-aligned the whole film
a second, independent way (each sentence's length in syllables against its speech time, with the long pauses as fixed
points). It agrees with v2 for every sentence in §1-§8. The only differences were two in §4, about 0.3-0.6 s each;
both were the same pause, and the onset measurement below settles them.

**There is a related error in §2, §4 and §7: a line's start is set before its voice actually begins.** Some pauses in
the recording end in about 0.6 s of digital silence. The silence detector splits such a pause in two, and v2 took the
end of the first half as the sentence start. When that sentence opens a shot's line, the voice starts about 0.6 s after
the cut. I measured this in the existing cuts' audio:

| cut | shot (line) | sentence | voice starts after the shot's first frame |
|---|---|---|---|
| S02-v004 (and v002, v003) | S02-110 (S02-120 continues it) | N02-012 | **+0.62 s** |
| S04-v002 (and v001) | S04-030 | N04-004 | **+0.63 s** |
| S04-v002 (and v001) | S04-480 | N04-055 | **+0.63 s** |
| S07-v001 | S07-050 | N07-004 | **+0.62 s** |
| S07-v001 | S07-080 | N07-007 | **+0.62 s** |
| S07-v001 | S07-270 (S07-280 continues it) | N07-022 | **+0.64 s** |

Five more sentences start early but sit in the middle of a line, so they do not affect any cut: N02-040 +0.09,
N04-002 +0.13, N04-037 +0.12, N04-054 +0.32, N07-032 +0.09.

No line in §1, §3, §5, §6 or §8 is affected. **I have not rebuilt any of these cuts.** Rebuilding S02, S04 and S07 with
the new timing will fix them. Each fixed line drops about 0.6 s of silence at its start, and the line before it keeps
a slightly longer natural pause (still capped at 1.0 s).

## 4. What changed

- **`audio/voice/te-narration/narration-timing-v3.json`** (new; v2 is untouched). 17 of 261 sentences changed: the
  §9 re-alignment above, plus the 11 starts moved to their measured speech onset. Every other value is v2's, and each
  changed sentence has a `fix` field saying what changed and why. N09-010 is now
  `placeholder` (1201.30-1208.30, silent).
  - It was generated by `tools/narration_onsets.py write thirumangai-alvar audio/voice/te-narration/narration-timing-v3.json --timing audio/voice/te-narration/narration-timing-v2.json --overrides films/thirumangai-alvar/audio/voice/te-narration/narration-timing-v3-overrides.json --tol 0.06`.
  - The overrides file holds the §9 re-alignment, with the evidence for each entry.
- **`shots.yaml` header**: `narration_timing` now points to v3. Nothing else in shots.yaml changed. The backup is at
  `/private/tmp/claude-503/-Users-srikanthsamudrala-Documents-Projects-video-ai/fe3a61ff-e33a-4474-86e4-fe36696b1113/scratchpad/sync-s09/shots.yaml.bak-20261123-before-timing-v3`.
- **`tools/narration_onsets.py`** (new) has two commands:
  - `check <film>` lists every sentence whose start is not its speech onset, and the shots that start a line on it. It
    finds 11 for v2 and 0 for v3.
  - `write` makes a new timing version from overrides plus measured onsets.
- **`tools/section_cut.py`**: the cuts it builds are unchanged; it now only reports more. It warns when a line's voice
  starts more than 0.06 s after the line's start in the timing file, and names placeholder (silent) lines. After
  rendering, it measures each line's voice onset in the output audio and records `onset_out`, `sync_err` and
  `gaps_out` (silences over 1.2 s inside the line) in the EDL, and prints the table.
- **No silence was removed from the narration.** The 3.44 s pause at 0:41 came from the cut, not the recording. With
  the correct timing, N09-005 plays through unbroken. The narrator's own 0.39 s breath after "అని" (40.06-40.46) is in
  the recording and stays.

## 5. S09-v002: measured

These figures come from the audio of `S09-v002.mp4`, and are identical in `-review.mp4`. "Voice starts" is where each
sentence's first 0.6 s from the recording is found in the cut (every match scored 0.99-1.00), and agrees with
section_cut's own onset measurement to within 0.01 s.

| shot | first frame | sentence | voice starts | offset |
|---|---|---|---|---|
| S09-010 | 0.00 | N09-001 | 0.00 | +0.00 |
| S09-020 | 7.17 | N09-002 | 7.17 | +0.00 |
| S09-030 | 13.58 | (no narration: a pause in the picture, as planned) | - | - |
| S09-040 | 19.58 | N09-003 | 19.58 | +0.00 |
| S09-050 | 26.38 | N09-004 | 26.38 | +0.00 |
| S09-060 | 32.79 | N09-005 | 32.79 | +0.00 |
| S09-070 | 39.00 | N09-005 (continues) | - | - |
| S09-080 | 43.50 | N09-006 ఒకప్పుడు నీలుడు | 43.50 | +0.00 |
| S09-090 | 48.42 | N09-007 చివరకు, ఆళ్వార్లలో… | 48.42 | +0.00 |
| S09-100 | 54.21 | N09-008 ఆ పరివర్తన వెనుక… | 54.21 | +0.00 |
| S09-110 | 58.50 | N09-009 భగవంతుని అపార కృప | 58.50 | +0.00 |
| S09-120 | 64.29 | N09-010 slokam: **not in the recording, so silent** | - | - |
| S09-130 | 75.50 | N09-011 | 75.50 | +0.00 |

**No silence over 1.2 s inside any line.** The longest pauses inside a line are 0.51-0.52 s, at commas in N09-005.
Around 0:41 there are now only the narrator's own pauses: 39.21-39.72 (the comma after "వదలదు,"), then 40.06-40.46.

Silences between lines (silencedetect -35 dB):

| between | silence | why |
|---|---|---|
| N09-002 → N09-003 | 7.28 s | S09-030, the planned paramapadam beat |
| N09-003 → N09-004 | 1.34 s | the narrator's pause is 1.27 s |
| N09-004 → N09-005 | 1.48 s | the narrator's pause is 1.46 s |
| N09-005 → N09-006 | 1.40 s | the narrator's pause is 1.22 s |
| after N09-006 | 3.71 s | S09-080 holds (3.9 s + 1.0 s planned pause) |
| after N09-007 | 2.54 s | S09-090 holds (3.8 s + 2.0 s planned pause) |
| N09-008 → N09-009 | 0.92 s | |
| N09-009 → N09-011 | 15.34 s | S09-110's hold plus the whole of S09-120, which is silent because the slokam is not recorded |

## 6. For the director

1. **The mangala slokam (N09-010) is not in the narration recording.** The recording leaves a 7.24 s gap for it, like
   the pasurams. In v001 the slokam shot (S09-120) wrongly carried "కుముదవల్లి నాచియార్ ప్రేరణ. భగవంతుని అపార కృప.".
   In v002 it is silent for 11.2 s, until the slokam is recorded or sung. Decision needed: sing/record it, or speak it.
2. Optional tightening, which would change the picture (`duration_s` / `breath_s`; not done):
   - S09-080 holds 3.6 s after "ఒకప్పుడు నీలుడు".
   - S09-090 holds 2.5 s after its line.
   - S09-110 holds 4.1 s after its line.
3. N09-005 is a single sentence across S09-060 and S09-070. Its second phrase "ఒకసారి చూసినవారి…" starts at 36.42, on
   S09-060. S09-070's image comes at 39.00, under "…వదలదు, అని". To start that phrase on S09-070's first frame,
   S09-060 would have to be about 3.6 s long instead of 6.2 s: a picture change on a motion_ok shot (not done).
   Splitting the sentence instead would put a 2.6 s pause inside it.
