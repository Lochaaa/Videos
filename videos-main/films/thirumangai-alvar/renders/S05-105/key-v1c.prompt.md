# S05-105 key-v1c: the ringed SECOND toe redrawn as a natural toe (crop edit pasted onto key-v1b)

Made 2026-11-23 for the director's note on S05-105 key-v1b (review app, 2026-11-23): "mostly good. second finger on leg
looks unnatural, if we can correct it, gold." Concrete change: redraw only the second toe (the one with the silver
ring, under his teeth) as a natural second toe, with normal length and thickness next to the big toe and the third toe,
joints and nail in the right place, the ring round its base with his teeth resting on it. Five toes; nothing else changes.
key-v1.png and key-v1b.png are untouched; this file is a NEW version. Same method as key-v1b.prompt.md. Free (Codex);
no Higgsfield, no spend.

## Sources
- Base frame: renders/S05-105/key-v1b.png (1672 x 941).
- Crop box: _fix/toe2-box.txt = (830, 665, 1100, 845) in key pixels (270 x 180); _fix/toe2-crop-v1.png (1536 x 1024)
  is that box of key-v1b upscaled with Lanczos.
- Edit: _fix/toe2-crop-edit-v1.png, prompt _fix/toe2-crop-edit-v1.prompt.md (= prompts/S05-105-toe2fix-v1.md).
  Refs: image 1 the crop, image 2 renders/S05-090/key-v1.png (the same foot, natural second toe with the ring at its
  base), image 3 (last) style/refs/tiruman-thenkalai-diagram.png, because the crop shows his mouth (stated: governs mark
  shape/placement only, no marks to change here). First try was usable, so there was no redo.

## What was done (script _fix/paste_fix.py, config _fix/cfg-v1c.json, both as run)
1. Checked the edit: the second toe is now about as thick as the third toe and a little longer than it. It slopes down
   to the left like the other toes, from the ball of the foot under the ring to a rounded tip on the ground beside the
   big toe, with one soft joint crease and a small nail at the tip. The ring is round its base under his teeth, with
   the torch glint. Five toes. Pixel-aligned with the crop (best shift 0,0).
2. Colour match fitted outside the mask: R x0.8767 +6.23, G x0.9093 +5.43, B x0.8514 +10.39.
3. Mask: one polygon over the ring and the second toe from the teeth contact to the toe tip, with the edges of the big
   toe and the third toe it touches; Gaussian feather sigma 4 px, cosine taper 10 px to 0 at the box border. Saved
   full-frame as _fix/toe2-paste-mask-v1.png.
4. Blend out = key-v1b * (1 - mask) + colour-matched edit * mask, inside the box only; saved as key-v1c.png.

## Checks (100 %, 200-500 % zoom; diff map _fix/diff-v1c-vs-key-v1b.png; before/after _fix/qa-v1c-toe2-before-after.png)
- Changed pixels vs key-v1b: any change x 876-1028, y 686-842 (16,999 px, 1.08 % of the frame); > 8 levels
  x 882-1023, y 691-839. Max change outside the box: 0. The teeth, lips, big-toe nail (max 13 at its right edge),
  fourth and little toes, namam: unchanged (0), apart from the ring's contact point at x 919-934, y 707-719.
- Against key-v1 (both rounds of fixes together): any change x 803-1089, y 580-851; > 8 levels x 806-1084, y 583-844.
- No seam at the feather or the box edge; the third toe and the top of the foot continue cleanly.
- Honest notes: (a) the thin back edge of the ring, seen behind the toe in key-v1b, is gone. The ring now shows its
  front band and its top passing under his teeth, and it still reads as a ring. (b) The new toe is smoother in fine
  texture than its neighbours (high-pass std 9.5 vs 14.2 for the big toe and 16.4 for the third toe). At 200 % it looks
  a little cleaner; at 100 % and after the post-look paper texture it should not show.
