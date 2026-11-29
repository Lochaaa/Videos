# Cut v031-te1: Telugu narration (2026-11-21), first placement for the director's look
Director (review app, voice_render events 20261121-142550-34b0, -143243-f17a, -144116-2002): four TTS files
("Paravastu Swami Text to Speech", files 1-4); file 2 "starts where the first audio ended and extends till just before the
third Alvar shows up"; file 4 has spoken placeholders where pasurams 1, 2, 3 go; "Try not to change the length of the video."
No credits spent. Picture = cut v031 (SWA verses), 5,780 frames = 4:00.83, unchanged.

Placement (track.json; anchored on narration lines with a nudge, editable in the Sound tab; nothing sped up):
| piece | file span (s) | cut time | over |
|---|---|---|---|
| file 1 | 0-38.35 | 0:00.5-0:38.8 | storm, Poigai into the idaikazhi |
| file 2 | 0-31.24 | 0:39.1-1:10.3 | ends before Peyalvar at the door (1:11.0) |
| file 3 | 0-31.56 | 1:11.3-1:42.9 | Peyalvar arrives .. the pressing |
| file 4a | 0-14.72 | 1:44.4-1:59.1 | before V1 (2:00.9) |
| [placeholder 1] | 14.84-16.26 | not used | V1 plays |
| file 4b | 16.40-20.57 | 2:22.0-2:26.2 | between V1 (ends 2:20.2) and V2 (2:30.3) |
| [placeholder 2] | 20.66-22.22 | not used | V2 plays |
| file 4c | 22.34-30.87 | 2:52.0-3:00.5 | between V2 (ends 2:45.9) and V3 (3:10.9); ends before the reveal (3:01.9) |
| [placeholder 3] | 30.92-32.46 | not used | V3 plays |
| file 4d | 32.56-38.43 | 3:40.3-3:46.2 | closing, the old L16 narration slot (all three bow) |
Placeholders found by pause analysis (the only three ~1.5 s phrases in file 4); no transcription model installed.

Captions: English narration captions under the Telugu voice dropped; dialogue, verse meanings and title in Telugu.
Mix: voice -18 LUFS per piece, music ducked under it; sections: narration -13.9..-14.3 LUFS, verses -14.8..-15.1 LUFS;
whole cut -14.9 LUFS / -0.4 dBTP (review -0.7).
Tool change: tools/voice_track.py render now defaults to the newest sound-design-v* and verse-subtitles-v* (it still used
verse-subtitles-v2), keeps dialogue captions when a line only anchors a long narration piece.
