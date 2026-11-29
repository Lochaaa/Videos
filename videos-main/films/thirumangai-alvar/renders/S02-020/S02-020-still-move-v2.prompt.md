# S02-020 still-move-v2 (no generation, no cost)
Same post camera move as the director-approved S02-020-still-move-v1.mp4 (slow lateral drift past the lilies, the
planned truck right), rendered longer so the move itself covers the shot's slot in the section cut (S02-v002 held its
last frame 0.71 s while the narration ran on: director note 2026-11-23, "the last frame freezes while the narration is ongoing").

Command: tools/still_move.py renders/S02-020/key-v1.png renders/S02-020/S02-020-still-move-v2.mp4 --move drift --amount 0.10 --dur 4.8333
(film look applied by still_move.py: tools/post_look.py --twos --boil 1 --texture 0.22 --offset 1)
Move and amount measured on v1 (first/last frame match against the keyframe: drift 0.10, error at the grain level);
only the duration changed: 4.08 s -> 4.83 s (slot 4.79 s), so the drift is about 1.2x slower.
Picked up automatically by tools/section_cut.py (a longer still move of the same shot replaces a short one; reported).
shots.yaml still names v1 as approved (not edited by this change).
