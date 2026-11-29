# S05-105 key-v1b: ring moved to the SECOND toe + namam stem shortened (two crop edits pasted back)

Made 2026-11-23 for the director's two fixes on S05-105 key-v1 (liked 2026-11-23): (1) the silver ring was on the BIG
toe and belongs on the SECOND toe, as in renders/S05-090/key-v1.png; (2) the forehead namam's stem ran down almost to the
nose tip; per the tiruman diagram and the approved sheets (library/characters/thirumangai-alvar/sheet/style-c/) it stops
short, on the upper nose. key-v1.png is untouched; this file is a NEW version. Method of renders/S04-320/key-v1b.prompt.md
and renders/S05-100/key-v1b.prompt.md, with two boxes applied in order. Free (Codex); no Higgsfield, no spend.

## Sources
- Base frame: renders/S05-105/key-v1.png (1672 x 941).
- Toe box: _fix/toe-box.txt = (800, 660, 1190, 920) in key-v1 pixels (390 x 260); _fix/toe-crop-v1.png (1536 x 1024) is
  that box upscaled with Lanczos.
  - Toe edit v1: _fix/toe-crop-edit-v1.png, prompt _fix/toe-crop-edit-v1.prompt.md (= prompts/S05-105-toefix-v1.md).
    REJECTED: Codex added a new big toe at the front and kept all four ground toes, so the foot had SIX toes.
  - Toe edit v2 (the one redo): _fix/toe-crop-edit-v2.png, prompt _fix/toe-crop-edit-v2.prompt.md
    (= prompts/S05-105-toefix-v2.md), which names each existing toe and forbids adding one. USED.
  - Refs for both: image 1 the crop, image 2 renders/S05-090/key-v1.png (the same foot, ring on the second toe),
    image 3 (last) style/refs/tiruman-thenkalai-diagram.png, since the crop shows his mouth and chin (stated: governs
    mark shape/placement only, no marks to change in this crop).
- Namam box: _fix/namam-box.txt = (850, 480, 1150, 680) (300 x 200); _fix/namam-crop-v1.png (1536 x 1024).
  - Namam edit v1: _fix/namam-crop-edit-v1.png, prompt _fix/namam-crop-edit-v1.prompt.md
    (= prompts/S05-105-namamfix-v1.md); refs: image 1 the crop, image 2 (last) the tiruman diagram (stated: governs the
    shape and placement of the forehead mark only). USED, first try.

## What was done (python3 + Pillow + numpy; script _fix/paste_fix.py, config _fix/cfg.json, both as run)
1. Checked each edit before pasting. Toe v2: exactly five toes: the bare BIG toe (largest, broad nail) resting on the
   ground at the front under his chin; the slim SECOND toe with the plain silver ring round its base, the ring at his
   lips with the torch glint; then the third, fourth and little toe (these three sit where the old ground toes were).
   Namam v1: same squared U, flat base, sharp corners and red centre line; the stem now ends with a flat end on the
   upper nose; below it the nose is skin with the ink profile line and the torch-gold rim down to the tip.
   Both edits are pixel-aligned with their crops (best shift 0,0 by search over +-12 px at crop scale).
2. Each edit resized to its box with Lanczos; per-channel least-squares gain + offset fitted OUTSIDE the mask
   (mask < 0.01) and applied to the whole edit:
   toe  R x0.9134 +5.68, G x0.9796 +1.04, B x0.8656 +10.89;
   namam R x0.9322 +6.26, G x0.9620 +5.83, B x0.9139 +6.60.
3. Masks (polygons in box coordinates, see cfg.json), Gaussian feather, times a cosine taper to 0 at the box border:
   - toe: mouth + ring + big toe + second toe, with the transition in low-difference areas (moustache above, third
     toe and instep to the right, dust below); feather sigma 5 px, taper 12 px. Saved full-frame as
     _fix/toe-paste-mask-v2.png.
   - namam: the stem from just below the U base (where the old and new stems' edges agree within 1-2 px) down to the
     nose tip; feather sigma 3 px, taper 8 px. The U, its base, the red line, brow and eye are outside the mask.
     Saved full-frame as _fix/namam-paste-mask-v1.png.
4. Blend out = base * (1 - mask) + colour-matched edit * mask inside each box, toe first, then namam; saved as
   key-v1b.png (the script refuses to overwrite).

## Checks (100 %, 200-400 % zoom; diff map _fix/diff-vs-key-v1.png, before/after crops _fix/qa-toes-before-after.png,
## _fix/qa-namam-before-after.png)
- Changed pixels vs key-v1: any change x 803-1089, y 580-851 (44,596 px, 2.83 % of the frame); > 8 levels
  x 806-1084, y 583-844. Namam part (y < 660): x 967-1036, y 580-659. Max change outside the two boxes: 0.
  Eye and brow, the U arms and red line, both hands, the heel and silk hem: 0 change.
- Namam stem: the white now ends at y 613 (was 659, near the nose tip); U base at about y 565, so the stem is about
  half its old length and sits on the upper nose, as in the diagram and the A2 sheets. No seam at the feather.
- Foot: five toes, big toe bare, ring on the second toe at his lips. No seam at the feather or box edge; the dust and
  the instep contour continue cleanly.
- Honest notes: (a) the mouth is redrawn inside the toe mask because the ring moved about 28 px right (silver centroid (924, 716) -> (952, 720)); the ring is
  also seen more edge-on, so it reads smaller (bright silver area 170 px vs 389) but keeps its glint. The lower lip is
  a little fuller and redder and the upper front teeth show as a row resting on the ring. It reads as a soft hold, not a
  bite, but it is the most visible change beyond the two asked fixes. (b) The ring now sits round the BASE of the second
  toe (as in S05-090) and that toe points down to the ground, instead of the old ring near the tip of a toe lifted to his
  mouth. (c) The new big toe is a little smoother in fine texture than the old toes (high-pass std 12.5 vs 17.5; the
  untouched instep is 8.9); not visible at 100 %, and the post-look adds paper texture over the whole frame.

## Config (as run, _fix/cfg.json)
```json
{
 "key": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-105/key-v1.png",
 "out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-105/key-v1b.png",
 "diff_out": "/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S05-105/_fix/diff-vs-key-v1.png",
 "fixes": [
  {"name": "toe", "box_file": ".../_fix/toe-box.txt", "edit": ".../_fix/toe-crop-edit-v2.png", "mask_out": ".../_fix/toe-paste-mask-v2.png",
   "polys": [[[30,8],[120,8],[200,10],[272,16],[280,40],[270,60],[242,72],[200,80],[196,110],[190,135],[172,165],[140,180],[60,182],[18,174],[8,150],[8,95],[14,80],[24,55]]],
   "feather": 5, "border": 12},
  {"name": "namam", "box_file": ".../_fix/namam-box.txt", "edit": ".../_fix/namam-crop-edit-v1.png", "mask_out": ".../_fix/namam-paste-mask-v1.png",
   "polys": [[[140,108],[176,108],[181,125],[180,150],[174,175],[168,197],[120,197],[123,170],[127,145],[133,122]]],
   "feather": 3, "border": 8}
 ]
}
```
(".../" = renders/S05-105; the full paths are in _fix/cfg.json.) Run: `python3 _fix/paste_fix.py _fix/cfg.json`.
