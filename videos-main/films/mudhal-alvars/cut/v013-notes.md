# Cut v013: notes (2026-11-18)
Director (cut v012, 1:03-1:05): "too bright, there is no light yet."
- 1:03-1:07 is S03-050 (Bhoothathalvar sits down facing Poigai). The take began warm-lit (light from its start keyframe) and faded to the dark storm look only in its last second: inner-picture luma 44 vs 25-34 for the dark-storm shots around it; the only warm (R > B) dark-storm shot before the presence.
- Free fix: every raw frame graded to the colour of the take's own last 9 frames (new tools/regrade_take.py, per-channel mean/std transfer smoothed over 6 frames, painted paper edge masked out), then look B (--twos --boil 1 --texture 0.22 --offset 1 --grade storm-colour) -> renders/S03-050/S03-050-take-02-dark-post-v4.mp4. Luma 44 -> 25 for the whole shot, red 63 -> 26; no fade inside the shot. Before/after: dailies/s03050-dark-compare.png.
- Nothing else changed: same 64 shots, 6,422 frames = 4:27.58, bed-v010, verses drift 0 / 0 / -0.2 frames, -17.5 LUFS / -1.2 dBTP.
- S03-050 stays motion_ok on the director's earlier approval; the new grade is selected and awaits the director's look.
