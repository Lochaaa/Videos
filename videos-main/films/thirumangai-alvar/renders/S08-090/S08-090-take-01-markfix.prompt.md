# S08-090 take-01-markfix: the sculptor's forehead tripundra painted out (no new generation)

Director note 2026-11-23: "section 8 remove forehead marks on sculptor at 0:44 for continuity".
The Wan take paints a Shaivite tripundra (three white bands, a red dot, a short white stem under the bottom band) on
the sculptor's forehead from frame 15 (0.5 s) to the end; frames 0-14 and the approved key-v1b.png have no mark.
His head drifts, and from ~frame 110 it turns toward camera (a 3D pose change an affine warp cannot follow).

Source: S08-090-take-01.mp4 (raw Wan, 1918x1080, 30 fps, 210 frames; see S08-090-take-01.prompt.md). Not overwritten;
S08-090-take-01-post.mp4 also untouched.

Commands (from renders/S08-090/):
    python3 _markfix/markfix_forehead.py S08-090-take-01.mp4 /dev/null --preview 15,40,80,110,130,150,180,209 <dir>   # before|after crops
    python3 _markfix/markfix_forehead.py S08-090-take-01.mp4 S08-090-take-01-markfix.mp4 </dev/null > _markfix/markfix_forehead.log 2>&1
    python3 ../../../../tools/post_look.py S08-090-take-01-markfix.mp4 S08-090-take-01-markfix-post.mp4 \
        --twos --boil 1 --texture 0.22 --offset 1 </dev/null
Pass 1 writes S08-090-take-01-markfix.mp4.weights.json (per frame: ECC cc, affine M, residual, smoothed residual,
red-dot position, method weight).

Method (_markfix/markfix_forehead.py + _markfix/tripundra_fill.py; started from the coordinator's paste_forehead.py):
- Detection, every frame (tripundra_fill.detect): anchored on the red dot (bright-red blob 40-260 px, tracked);
  the top/middle band halves are pale components just above/beside it, the bottom band + stem is the first pale
  component straight under the dot. Mask = those, closed into one solid region and grown 3 px over the bands'
  shaded edges; every other pale component (eyebrows, hair) is PROTECTED: never painted, never used as fill source.
  Dot found in all 195 marked frames (15-209), none missing.
- A, paste from frame 0 (frames 15 to ~100): affine ECC of each frame to frame 0 (box ALIGN, mark region excluded
  from the template), frame 0's clean wrinkled forehead warped in and colour-matched per channel on a skin ring
  around the mark; mask = coordinator's oval + detected region, minus the protected eyebrows (brow acting stays live).
  Keeps the forehead wrinkles of frames 0-14, so nothing pops when the mark would appear at frame 15.
- B, in-place fill (the head turn and after): Navier-Stokes inpaint of the detected region from the surrounding
  skin (protected pixels excluded) + the skin's own texture mirrored from just above.
- Crossfade A -> B by alignment quality: residual of the colour-matched warp on the skin ring (grey levels), 9-frame
  running median; A weight 1 below 13, 0 above 20; made non-increasing and eased (12-frame look-ahead + moving
  average) so it finishes before A misaligns. Result: A full to ~frame 95, crossfade frames ~98-122, B from 125.
  (The coordinator's suggested Codex clean reference for the turned pose was not needed: B handles every pose.)
Output: -markfix.mp4 libx264 crf 12, 30 fps, 210 frames, 7.00 s; -markfix-post.mp4 24 fps, 168 frames, 7.00 s,
1918x1080 (same as the old -post).

QA (sheets in _markfix/):
- Leftover scan, all 210 frames: no white band or red dot left on the forehead. The automatic count of pale/red
  pixels in the dilated mark region (max 39 pale / 10 red px) is all eyebrow edges and turban fabric, checked
  visually at frames 19, 41, 57, 85, 97, 111, 160 (qa-leftover-overlay.png). The red-dot detector re-run on the output
  finds nothing on the forehead (2 hits, frames 97-98, are a turban patch at the top edge).
- qa-before-after.png: old -post vs -markfix-post at 0.3, 1.0, 2.0, 3.5, 4.0, 5.0, 6.0, 6.95 s: clean forehead, no
  smear; eyebrows, turban, hair and the eye/brow acting (incl. the squint at 4 s) intact.
- qa-crossfade-f96-124.png: the A->B handover shows no double image or ghost.
- Eyebrows: interior brow pixels change 4.5 grey levels on average vs 4.2 in untouched areas (re-encode noise only).
- Outside 75 px from the mark: <= 0.04 % px change > 14 levels.
- Flicker: mean colour of the mark region changes 0.52 per frame on average (max 2.6) in the output vs 0.60 for the
  same region in the raw take; no pop at frame 15 or across the crossfade.
- Honest limit: after the head turn (from ~4 s) the forehead where the bands were is a smooth inpaint with fewer
  fine wrinkle lines than the rest of his forehead (the take never drew wrinkles there). It reads as smooth lit skin
  at 100 %, and the post look's texture goes over it; at 200 % it is visibly softer than frames 0-3 s.
