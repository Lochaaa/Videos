# Cut v012: notes (2026-11-18)
Look B: half the line boil (director: "Lets go with B", after feedback that the wavy post effect was too distracting; comparison dailies/boil-compare-v1.mp4).
- All 64 shots re-posted from their pre-look sources with `post_look.py --twos --boil 1 --texture 0.22 --offset 1` (was --boil 2) by tools/repost_film.py; grade per shot measured against the old post (27 storm-colour, 16 presence, 16 darshan, 5 none); night fixes carried over as a smoothed per-frame difference, the S07-070 halo fix re-run. Colour means match the old post within 0.51 on every shot; frame counts identical. Map: dailies/repost-v4-map.json.
- Same timing, sound (bed-v010) and subtitles as v011. 6,422 frames = 4:27.58; verses drift 0 / 0 / -0.2 frames; -17.5 LUFS, -1.2 dBTP.
- CLAUDE.md motion recipe now --boil 1.
