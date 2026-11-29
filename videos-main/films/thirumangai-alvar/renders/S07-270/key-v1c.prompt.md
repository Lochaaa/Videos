# S07-270 key-v1c: the stepping foot redrawn as a LEFT foot seen from its INNER side (crop edit pasted back)

Made 2026-11-23 for the director's note on S07-270-take-01-fix-post.mp4 (review app): "these are two right foots.
need a left foot". Supersedes key-v1b.png (v1b put the toes in a fanned row, big toe at the far tip: the same layout
as the right foot on the lotus, so both read as right feet). key-v1.png (approved) and key-v1b.png are untouched;
this is a NEW version, NOT approved yet. Same method as key-v1b (S04-320 / S05-100). Free (Codex); no Higgsfield.

## Geometry (coordinator's brief)
The Lord faces/walks toward frame right; the camera sees His RIGHT side. His right foot (on the lotus, frame left)
shows its outer side: toes fanned, little toe nearest us, big toe at the far front tip. His LEFT foot (the stepping
foot, frame right) is the far foot and turns its INNER (medial) side to the camera: big toe on the near side
(closest, lowest, largest, leading), the four smaller toes behind it toward the far side, partly hidden, and the
arch of the inner sole visible.

## Sources
- Base frame: key-v1.png (1672 x 941). Crop box: _footfix/box.txt = (920, 570, 1430, 910) (same as v1).
- Input crop: _footfix/crop-v1.png (that box from key-v1, Lanczos to 1536 x 1024; reused).
- Edit: _footfix/crop-edit-v2.png, Codex image edit with _footfix/crop-edit-v2.prompt.md (= prompts/S07-270-footfix-v2.md).

## Commands
    (repo root) tools/codex-image.sh films/thirumangai-alvar/prompts/S07-270-footfix-v2.md \
        films/thirumangai-alvar/renders/S07-270/_footfix/crop-edit-v2.png \
        films/thirumangai-alvar/renders/S07-270/_footfix/crop-v1.png </dev/null
    (_footfix/) python3 paste_fix.py <cfg with dummy polys, edit = crop-edit-v2.png> --analyse <dir>
    (_footfix/) python3 paste_fix.py cfg-v2.json --dry <dir>
    (_footfix/) python3 paste_fix.py cfg-v2.json        # writes key-v1c.png + _footfix/paste-mask-v2.png (refuses to overwrite)

## What was done
1. Edit checked: the big toe is on the near side, the largest and lowest, forming the front tip with a broad nail
   seen from the side; the second to little toes peek out above and behind it, smaller toward the far side; the inner
   sole now arches up between the ball and the heel with floor shadow under the arch. Anklet, heel and floor kept;
   background pixel-aligned (best shift 0, 0).
2. The edit changed more than the toes (toe row, the whole sole line and arch shadow, the edges of the instep light
   shape; the heel rim slightly), so the mask covers the foot below the anklet from heel to toe tip (polygon in
   cfg-v2.json, feather 5, 12 px border taper). The anklet is kept from key-v1 on purpose (the edit re-rendered its
   lower bead edges slightly; those 124 px are left as in key-v1).
3. Colour match fitted outside the mask: R x0.9703 +4.24, G x1.0384 -1.92, B x0.9718 +0.19.

## Checks
- Changed px vs key-v1: x 938-1407, y 639-890 (84,890 px); > 8 levels x 945-1397, y 643-882; max change outside the
  box 0. Edit-changed px with mask < 0.95: 247 (anklet bead edges and the top of the light shape at the anklet).
- Join under the anklet: no step in the light shape or the ink contour (checked at 200 %).
- Side by side with the lotus foot (_footfix/qa-keys-v1-v1b-v1c.png): the stepping foot now reads as a LEFT foot
  from its inner side next to a RIGHT foot from its outer side.
- The edited foot's skin wash is a little smoother than the rest of the frame; not visible at 100 % after the post look.
