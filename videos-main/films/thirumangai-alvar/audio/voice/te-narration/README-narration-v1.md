# te-narration: the director's full-film Telugu narration (v1)

- `incoming/tirumangai-alwar-narration-v1.mp3`: the director's TTS narration of `script-final-v1-te.md`, 20:11
  (1211.24 s), mono 44.1 kHz. Received 2026-11-22 ("the script will be narrated. I have the MP3 file also ready for the
  entire film"). Section titles are not spoken; each section break is a ~2.0-2.4 s pause; each of the 5 pasurams is a
  ~3.8-4.5 s placeholder pause (the sung pasurams go there later).
- `narration-timing-v1.json`: start/end of every narration sentence (273 sentences, ids N<section>-<nnn>), from
  ffmpeg silencedetect (-35 dB, 0.25 s) and a DP alignment of sentence boundaries to pauses using Telugu letter counts
  (`tools/align_narration_pauses.py`). Check: all 8 section breaks and all 5 pasuram placeholders land on the 13 long
  pauses (2.0-4.5 s). Expect +/-0.5 s per sentence; refine by ear in the Sound tab.
- Section spans (s): 1: 0-107.6 | 2: 109.8-272.8 | 3: 274.9-354.4 | 4: 356.5-565.0 | 5: 567.2-680.8 |
  6: 683.2-808.0 | 7: 810.3-1000.0 | 8: 1002.3-1149.6 | 9: 1151.8-1211.2.

**v2 timing (2026-11-22, use this):** `narration-timing-v2.json`. The v1 DP matched boundaries only to expected times, so
a few short sentences slid by one pause (e.g. N01-017 got zero length). v2 adds a duration-consistency term (each
sentence's span vs its letter count) and pause windows of +/-25 s: only 1 of 273 sentences is now outside 0.55-1.8x its
expected length (N09-007, a slokam line), and all 13 section/pasuram anchors still sit on the long pauses.

**Narration v2 (2026-11-24, use this; shots.yaml header points to it):** `incoming/tirumangai-alwar-narration-v2.wav`
(48 kHz) = v1 with the director's six pronunciation recordings (`pronunciation/incoming/`, sha1 in `SHA1SUMS`) spliced
in, 12 splices in 11 sentences: కుముదవల్లి నాచ్చియార్ (N01-026, N02-038, N03-016, N09-004, N09-008), పంచ సంస్కారాలు
పొంది (N03-002), కుముద పుష్పం (N02-008, N02-019), కార్తి- (N01-005), అప్సరస (N02-005), మత్ నిమిత్తం … కల్పతే (N08-024,
two pieces around v1's own pause). Nothing is stretched: later audio moves by each splice's length change (total
+1.265 s). Timing: `narration-timing-v4.json` (v3 shifted; starts inside a splice = the new speech onset). Every
splice point, gain, EQ and QA value: `pronunciation/splices-v2.json`; old-vs-new clips: `pronunciation/ab/<id>-AB.wav`.
Not changed: N03-011 (bare నాచియార్) and N02-004 (అప్సరసలు), see splices-v2.json. v1 and timing v3 are kept.

**Narration v3 (2026-11-24, use this; shots.yaml header points to it):** `incoming/tirumangai-alwar-narration-v3.wav`
+ `narration-timing-v5.json` (v2/v4 kept). Same splices as v2 except: N03-002 reverted to v1 by the director (the
`pancha sam.mp3` recording is kept but unused); N01-005 uses the director's second recording `Karthika Part 02
SnipSound.mp3` for the whole word కార్తీక (joined to v1 at the /m/ of మాసంలో); every word gap that v2 had shortened by
10 ms or more is restored to v1's length with v1's own pause/closure audio (N02-019 కుముద|పుష్పం +90 ms; +10..35 ms
at N02-008, N02-019, N02-038, N08-024, N09-004, N09-008, N01-005). Total +1.163 s vs v1. Record and gap table:
`pronunciation/splices-v3.json`; A/B (v1 vs v3): `pronunciation/ab/<id>-AB-v2.wav`.

**Narration v4 (2026-11-24, use this; shots.yaml header points to it):** `incoming/tirumangai-alwar-narration-v4.wav`
+ `narration-timing-v6.json` (v1-v3 audio and timing v3-v5 kept). Director's final notes: కుముదవల్లి నాచ్చియార్ (N01-026,
N02-038, N03-016, N09-004, N09-008) from `Kumudavalli Part 02 SnipSound.mp3`; N01-005 కార్తి- from `Karthika Part 02
SnipSound.mp3` with v1's own -క and its boundary into మాసంలో; N02-008 and N03-002 reverted (v1, bit-identical);
N02-005, N02-019, N08-024 as in v3. Gaps before/after each new phrase equal v1's by construction (project speech rule).
Total +0.482 s vs v1. Record: `pronunciation/splices-v4.json`; A/B (v1 vs v4): `pronunciation/ab/<id>-AB-v3.wav`.
