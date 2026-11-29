# Cut v031-te4: Telugu narration, new closing (2026-11-21)
Director (terminal): "add this audio at 3:29-3:30" (TTS file (6), 27.3 s). No credits spent; nothing sped up.
Picture = cut v031, 5,780 frames = 4:00.83, unchanged. Everything before 3:29 identical to v031-te3.

- File (6) begins with the same sentence as file 4's closing piece (file 4 32.56-38.43): subsequence DTW (MFCC) both ways,
  cost 2.5 vs ~3.5 for unrelated speech and 0.3 for an identical-audio control (a new TTS take of the same text). So file (6)
  is the longer closing and REPLACES that piece (which was at 3:40.3-3:46.2); it is not added on top of it.
- File (6) speech 3:29.5-3:56.7 (S08-110 "The Lord blesses, in silence" .. the dawn/title shot). V3 singing ends 3:27.5.
  The title caption (3:54.8) appears 1.9 s before the narration ends; the fade-out starts at 3:59.3.
- Mix: whole cut -14.7 LUFS / -0.4 dBTP; file (6) section -14.1, V3 -15.0 LUFS.

## v031-te4-clean (2026-11-21)
Director: "can we build a cut without subtitles or telugu script on video". Same picture, same mix (bed-v031-te4.wav,
verses v3, master +1 dB, fade 1.5 s) as v031-te4; built with the new `tools/assemble_cut.py --no-captions`: no captions,
subtitles or title text burned in (empty .srt/.ass). 5,780 frames; -14.7 LUFS / -0.4 dBTP. Frames at 0:47, 2:06, 3:57
checked: no text. The Telugu subtitles stay available as a sidecar: audio/voice/te-narration/renders/subs-v031-te4.srt.

## 1080p versions (2026-11-21)
Director: "is te4 1080p?" (it was 720p). Built free from the 1080p takes (dailies/up1080/take-map.json, all 64 shots) with
the same mix: `--size 1920x1080 --map films/mudhal-alvars/dailies/up1080/take-map.json` (the --map path is relative to the
repo root). v031-te4-1080 (Telugu subtitles, 25 cues) and v031-te4-clean-1080 (no text): 5,780 frames each, 1920x1080,
537 MB, -14.7 LUFS / -0.4 dBTP. Frame 2:06 checked in both.
