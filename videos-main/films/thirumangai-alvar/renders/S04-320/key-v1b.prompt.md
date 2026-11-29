# S04-320 key-v1b: hand fix pasted back (no new generation)

Made 2026-11-23 by the showrunner's QA pass, for the director's note on S04-320 (review app event 20261122-222201-2344,
"his right hand, has left hand fingers, correct it"). key-v1.png (approved 2026-11-22, event 20261122-221741-4292)
is untouched; this file is a NEW version. Nothing was generated for this step: it is a mechanical paste of an
existing Codex edit.

## Sources
- Base frame: `renders/S04-320/key-v1.png` (1672 x 941).
- Crop box: `renders/S04-320/_handfix/box.txt` = (800, 380, 1220, 660) in key-v1 pixels (420 x 280).
  `_handfix/crop-v1.png` (1536 x 1024) is exactly that box upscaled with Lanczos (checked: mean abs diff 0.0).
- Hand edit: `renders/S04-320/_handfix/crop-edit-v1.png` (1536 x 1024), a Codex image edit of crop-v1.png made with
  the prompt in `_handfix/crop-edit-v1.prompt.md` (= `prompts/S04-320-handfix-v1.md`): redraw only the hand as a
  RIGHT hand, palm down, thumb on the upper (far) side.

## What was done (script: below, run with python3 + Pillow + numpy)
1. Checked the edit before pasting: five digits (thumb on the far/upper side, then index, middle, ring, little
   finger on the near side), back of the hand toward camera, palm down: reads as a RIGHT hand for an arm coming
   from his right shoulder. The background wood in the edit is pixel-aligned with the crop (best shift 0,0 by
   search over +-12 px at crop scale).
2. Resized crop-edit-v1.png to the box size, 420 x 280, with Lanczos.
3. Colour match: the edit came back slightly warmer (R +8, B -5 on the wood). Per channel, a least-squares
   gain + offset mapping edit -> key-v1 was fitted on the wood OUTSIDE the mask (mask < 0.01) and applied to the
   whole edit: R x0.9983 -8.84, G x1.0781 -2.56, B x0.8583 +8.44.
4. Mask: an ellipse in box coordinates, centre (205, 155), semi-axes 175 x 112 px, tilted -25 deg (rising to the
   right along the hand), feathered with a Gaussian blur (sigma 8 px), then multiplied by a 12 px cosine taper to 0
   at the box border, so nothing changes at or outside the box edge. The ellipse was chosen so every pixel the
   edit changed (smoothed |diff| > 18 after a mean colour offset) has mask >= 0.95: the old fingers and thumb are
   fully replaced and no ghost of the old hand remains. Saved as `_handfix/paste-mask-v1.png` (full-frame).
5. Blend: out = key-v1 * (1 - mask) + colour-matched edit * mask, inside the box only; pasted into a copy of
   key-v1.png and saved as key-v1b.png (the script refuses to overwrite an existing file).
   Changed pixels are confined to x 825-1186, y 394-657 (inside the box).

## Checks at 100 % and 220 %
- No seam at the ellipse feather or the box border; wood grain continuous; skin tone of the new hand matches the
  forearm and the rest of the frame after the colour match.
- The fingers read as a RIGHT hand (thumb on the far side), five digits, natural knuckles and nails; the wrist
  joins the original forearm without a double contour.
- Note: the edited hand is drawn with a little more vein and tendon detail than the rest of the frame (Style C
  is simpler); acceptable at the shot's size, flag only if the director finds it too detailed.
- The S04-030 rhyme frame (same framing) is unaffected; this shot's composition, chests, seal and lamp unchanged.

## Script (as run)
```python
#!/usr/bin/env python3
"""Paste the Codex hand edit (S04-320 _handfix/crop-edit-v1.png) back into key-v1.png -> key-v1b.png.
Usage: paste_hand.py [--dry OUTDIR]   (without --dry writes renders/S04-320/key-v1b.png, refusing to overwrite)"""
import sys, os, ast
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = '/Users/srikanthsamudrala/Documents/Projects/video-ai/films/thirumangai-alvar/renders/S04-320/'
SRC, EDIT, BOXF = R + 'key-v1.png', R + '_handfix/crop-edit-v1.png', R + '_handfix/box.txt'
OUT, MASK_OUT = R + 'key-v1b.png', R + '_handfix/paste-mask-v1.png'

# ellipse over the hand, in BOX coordinates (box is 420 x 280); rotated to follow the hand diagonal
CX, CY, A, B, ANG = 205.0, 155.0, 175.0, 112.0, -25.0   # box coords: centre, semi-axes, tilt in degrees (negative = rises to the right); chosen so every pixel the edit changed (smoothed |diff| > 18) gets mask >= 0.95
FEATHER = 8.0                                          # gaussian sigma in px (key-v1 scale)
BORDER = 12                                            # cosine taper to 0 at the box edge (no seam at the box border)

def ellipse_mask(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    t = np.deg2rad(ANG)
    dx, dy = xx - CX, yy - CY
    u = dx * np.cos(t) + dy * np.sin(t)
    v = -dx * np.sin(t) + dy * np.cos(t)
    inside = (u / A) ** 2 + (v / B) ** 2 <= 1.0
    m = Image.fromarray((inside * 255).astype('uint8'))
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(FEATHER)), float) / 255.0
    def ramp(n):
        r = np.ones(n); k = np.arange(BORDER)
        r[:BORDER] = 0.5 - 0.5 * np.cos(np.pi * k / BORDER); r[n - BORDER:] = r[:BORDER][::-1]
        return r
    return m * ramp(h)[:, None] * ramp(w)[None, :]

def main():
    dry = '--dry' in sys.argv
    outdir = sys.argv[sys.argv.index('--dry') + 1] if dry else None
    box = ast.literal_eval(open(BOXF).read().strip())            # (800, 380, 1220, 660)
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    key = Image.open(SRC).convert('RGB')
    orig = np.asarray(key.crop(box), float)
    edit = np.asarray(Image.open(EDIT).convert('RGB').resize((w, h), Image.LANCZOS), float)
    m = ellipse_mask(w, h)
    # colour match: per-channel least-squares gain+offset fitted on the wood OUTSIDE the mask (m < 0.01)
    bg = m < 0.01
    matched = np.empty_like(edit)
    fits = []
    for c in range(3):
        g, o = np.polyfit(edit[..., c][bg], orig[..., c][bg], 1)
        matched[..., c] = edit[..., c] * g + o
        fits.append((round(float(g), 4), round(float(o), 2)))
    matched = np.clip(matched, 0, 255)
    out_crop = orig * (1 - m[..., None]) + matched * m[..., None]
    res = key.copy()
    res.paste(Image.fromarray(np.round(out_crop).astype('uint8')), (x0, y0))
    print('box', box, 'colour fits (gain, offset) R,G,B:', fits)
    print('mask: max at box border', float(max(m[0].max(), m[-1].max(), m[:, 0].max(), m[:, -1].max())))
    if dry:
        res.save(os.path.join(outdir, 'key-v1b-dry.png')); return
    for p in (OUT, MASK_OUT):
        if os.path.exists(p):
            sys.exit('REFUSING to overwrite ' + p)
    res.save(OUT)
    full = np.zeros((key.height, key.width)); full[y0:y1, x0:x1] = m
    Image.fromarray(np.round(full * 255).astype('uint8')).save(MASK_OUT)
    print('wrote', OUT, MASK_OUT)

if __name__ == '__main__':
    main()
```
