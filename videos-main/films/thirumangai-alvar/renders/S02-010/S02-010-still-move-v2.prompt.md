# S02-010 still-move-v2 (no generation, no cost)
Same post camera move as the director-approved S02-010-still-move-v1.mp4 (slow push-in over the moonlit tank and temple),
rendered longer so the move itself covers the shot's slot in the section cut (S02-v002 held its last frame 2.50 s while
the narration ran on: director note 2026-11-23, "the last frame freezes while the narration is ongoing").

Command: tools/still_move.py renders/S02-010/key-v1.png renders/S02-010/S02-010-still-move-v2.mp4 --move push --amount 0.08 --dur 8.0
(film look applied by still_move.py: tools/post_look.py --twos --boil 1 --texture 0.22 --offset 1)
Move and amount measured on v1 (first/last frame match against the keyframe: push 0.08, error at the grain level);
only the duration changed: 5.42 s -> 8.0 s (slot 7.92 s), so the push is about 1.5x slower.
Picked up automatically by tools/section_cut.py (a longer still move of the same shot replaces a short one; reported).
shots.yaml still names v1 as approved (not edited by this change).
