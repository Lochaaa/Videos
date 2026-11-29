# S06-330 key-v1d: Thirukkannapuram archa pasted into the sanctum doorway of key-v1c (crop edit, no full regeneration)

Made 2026-11-23 for the director's note on the §6 cut S06-v001: "2:46, generate a arch murthi (faithful) image of
thirukannapuram perumal and use it. same archa murthi should be in shot at 2:58" (2:58 = S06-330). key-v1c.png
(approved 2026-11-23, event 20261123-104227-33c9) is untouched; this file is a NEW version made by the crop-edit-and-paste
method of S04-320 key-v1b. Iconography: `renders/S06-320/archa-spec.md`; the same images as `renders/S06-320/key-v2.png`.

## Sources
- Base frame: `renders/S06-330/key-v1c.png` (1672 x 941).
- Crop box: `_archafix/box.txt` = (596, 0, 1076, 320) in key-v1c pixels (480 x 320: the doorway, its jambs, a strip of
  wall each side, the threshold and the tips of the joined hands). `_archafix/crop-v1.png` (1536 x 1024) is exactly that
  box upscaled x3.2 with Lanczos (round-trip mean abs diff 0.69).
- Reference for the images: `_archafix/ref-key-v2-door.png` = `renders/S06-320/key-v2.png` cropped to (640, 100, 1030, 530)
  and upscaled x2 (Lanczos), so Codex sees only the doorway with the archa, not the plate and bundles.
- Edit: `_archafix/crop-edit-v1.png` (1536 x 1024), a Codex image edit of crop-v1.png with the prompt in
  `_archafix/crop-edit-v1.prompt.md` (= `prompts/S06-330-archa-crop-edit-v1.md`; verbatim Style C v1 block included),
  refs: crop-v1.png, ref-key-v2-door.png, `style/refs/tiruman-namam-face.png` (last; the Lord's mark shape only).
  The crop shows no face or torso of the Alvar (only the tips of his hands), so the tiruman diagram was not needed.

## What was done (script: `_archafix/paste_archa.py`, python3 + Pillow + numpy)
1. Checked the edit before pasting: pixel-aligned with the crop (best shift 0,0 by search over +-8 px on the walls,
   jambs and floor outside the doorway); outside the sanctum the edit differs from the crop only by re-render noise
   (mean abs diff 6/255 on jambs, walls and threshold). The three images stand inside the opening, feet on the sanctum
   floor, crown finial below the torn paper edge.
2. Resized crop-edit-v1.png to the box size (480 x 320), Lanczos.
3. Colour match: per channel least-squares gain + offset fitted on the pixels OUTSIDE the mask and applied to the edit:
   R x0.9373 +7.65, G x1.0184 +0.36, B x1.0036 +3.04 (background residual after the match 5.3/255).
4. Mask: rectangle over the sanctum opening only, box coords x 112-368, y 4-219 (inside the two dark-stone jambs, down to
   the middle of the lit threshold step), Gaussian feather sigma 3 px, hard-clipped to the rectangle grown by 7 px, cosine
   taper to 0 at the box's left/right/bottom borders; the painting's torn paper edge is excluded (original bright
   unsaturated pixels in the top 40 rows, dilated 5 px and softened 1.5 px), so the deckle edge stays the original.
   Saved full-frame as `_archafix/paste-mask-v1.png`.
5. Blend inside the box only: out = key-v1c * (1 - mask) + colour-matched edit * mask; pasted into a copy of key-v1c
   and saved as key-v1d.png (the script refuses to overwrite).

## Proof that nothing else changed
- Diff key-v1d vs key-v1c: changed pixels confined to the bbox **x 702-970, y 0-224** (58,030 of 1,573,352 px; 40,189
  changed by more than 8/255, bbox x 706-964, y 3-219). Rows 0-8 change by at most 40/255 at a few deckle-outline pixels.
- Everything at y >= 225 is bit-identical: the Alvar's body, his back marks (x 780-940, y 380-560: max diff 0), his
  joined hands (x 800-870, y 240-320: max diff 0), the veshti, the floor, the brazier, the flower plate, the lamps, the
  pillars and the walls. key-v1c.png itself was never written (mtime 2026-11-23 10:29).

## Checks at 100 % and 300 %
- Same images as S06-320 key-v2: the Lord standing, four arms, the discus on its edge at the fingertips of His upper
  right hand (viewer's left), the conch in His upper left, the gold palm open at His waist (lower right), the lower left
  on His hip, tall cylindrical gold crown, makara kundalas, pendant, Thenkalai namam, white veshti, red-orange
  angavastram, tulasi/jasmine/rose garlands; Sridevi (viewer's left) and Bhudevi (viewer's right) in red sarees.
- No seam at the jambs, the threshold or the paper edge; the sanctum's back wall glow of key-v1c is replaced by the lit
  images (the light now falls on them). Still temple images; no text.
- Continuity note (not changed, director to decide): the frame still holds the samashrayanam brazier of the
  Thirunaraiyur set (left of the Alvar), now in front of Thirukkannapuram's Lord.
