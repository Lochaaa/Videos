# S07-270 key-v1b: the Lord's LEFT foot redrawn with the toes in the right order (crop edit pasted back)

Made 2026-11-23 for the director's note on the §7 cut S07-v001 ("v7 feedback"): "correct left foot of perumal at 2:36"
(2:36 = S07-270, cut 154.54-158.54 s, ~1.5 s into the take). key-v1.png (approved 2026-11-22, event
20261122-223820-e25e) is untouched; this file is a NEW version and is NOT approved yet. Method copied from
renders/S04-320/key-v1b.prompt.md and renders/S05-100/key-v1b.prompt.md. Free (Codex); no Higgsfield.

## Diagnosis
His LEFT foot is the one at frame right (He faces us), the foot that has stepped onto the stone; the storyboard also
calls it "the left foot". It points to frame right, so its front-most toe must be the big toe. In key-v1.png the toes
run the wrong way: the biggest toe (broadest nail) sits at the back of the row next to the instep and the toes get
smaller toward the front tip, so the little toe leads, as if the toes were mirrored. The frame-left foot (His right,
on the lotus) is correct: its big toe leads. The Wan take copies the keyframe's foot unchanged in every frame (the
take only drifts 2-7 px with a slow camera creep and a 1.5 % vertical squash), so the fault is in the keyframe, not
in the motion.

## Sources
- Base frame: renders/S07-270/key-v1.png (1672 x 941).
- Crop box: _footfix/box.txt = (920, 570, 1430, 910) in key-v1 pixels (510 x 340, 3:2).
  _footfix/crop-v1.png (1536 x 1024) is that box upscaled with Lanczos.
- Toe edit: _footfix/crop-edit-v1.png (1536 x 1024), a Codex image edit of crop-v1.png (crop attached as image 1, no
  other refs; the crop shows only the foot, anklet and floor) with the prompt _footfix/crop-edit-v1.prompt.md
  (= prompts/S07-270-footfix-v1.md).

## Commands (from the repo root, then from renders/S07-270/_footfix/)
    tools/codex-image.sh films/thirumangai-alvar/prompts/S07-270-footfix-v1.md \
        films/thirumangai-alvar/renders/S07-270/_footfix/crop-edit-v1.png \
        films/thirumangai-alvar/renders/S07-270/_footfix/crop-v1.png </dev/null
    python3 paste_fix.py <cfg with dummy polys> --analyse <dir>     # alignment + diff heat map
    python3 paste_fix.py cfg.json --dry <dir>                      # preview
    python3 paste_fix.py cfg.json                                  # writes key-v1b.png + paste-mask-v1.png (refuses to overwrite)
paste_fix.py is the S05-100 script verbatim (copied out of renders/S05-100/key-v1b.prompt.md); config in cfg.json.

## What was done
1. Checked the edit before pasting: exactly five toes; the BIG TOE leads at the front tip (largest, broadest nail),
   then the second, third, fourth and little toe, each smaller and set further back toward the heel. It reads as a
   correct LEFT foot seen from the front and inner side. Anklet, heel, instep light shape and floor unchanged in the
   edit; background pixel-aligned (alignment search best shift 0, 0).
2. Resized the edit to the box (510 x 340), Lanczos.
3. Colour match: per channel least-squares gain + offset fitted OUTSIDE the mask and applied to the whole edit:
   R x1.0111 -9.37, G x1.0327 -5.05, B x0.9662 -1.14.
4. Mask: one polygon in box coordinates around the toe row, the toe bases and the front of the instep light shape
   (where the edit changed), Gaussian feather 5 px, 12 px cosine taper to 0 at the box border.
   Saved full-frame as _footfix/paste-mask-v1.png.
5. Blend inside the box only; saved as key-v1b.png.

## Checks (100 %, 200-250 % zoom; diff map _footfix/diff-vs-key-v1.png)
- Changed pixels vs key-v1: x 1052-1391, y 712-895 (44,234 px); > 8 levels x 1060-1383, y 721-886. Max change outside
  the box: 0. Pixels the edit changed (smoothed diff > 18): 10,813, of which 28 have mask < 0.95 and 3 < 0.5: no
  ghost of the old toes.
- No seam at the feather or the box edge; the foot's ink contour, sole line and the instep's golden light shape run
  through continuously; same dark-blue skin.
- Note: the new toes carry slightly more crease detail at the joints than the rest of the frame (Style C is
  simpler); not distracting at 100 %, flag only if the director finds it too detailed.

## Use
If the director approves key-v1b.png, a NEW take from it would draw the foot right from the start (paid: the
director runs it). A free stopgap that needs no new take is S07-270-take-01-fix.mp4 / -fix-post.mp4 (see
S07-270-take-01-fix.prompt.md): the corrected toes tracked into the existing take.

## SUPERSEDED 2026-11-23
Director note on take-01-fix-post: "these are two right foots. need a left foot". The v1b toe row (big toe at the far tip, toes fanned) matches the right foot on the lotus. Replaced by key-v1c.png (LEFT foot seen from its inner side); see key-v1c.prompt.md.
