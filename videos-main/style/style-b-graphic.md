# Style B-graphic: hand-crafted graphic painting (EXPERIMENT)

Status: **experiment** (2026-11-17). Goal: the hand-made, graphic feel of a stylised animated feature (the director's reference is the opening of a well-known stylised animated film), applied to Style B's warm, devotional palette. Never name or copy any film; describe techniques only.

Anti-"AI slop" intent: no waxy or over-detailed skin, no glossy everything-glows lighting, no airbrushed gradients, no floaty smoothness. Everything should look drawn and painted by hand, frame by frame.

## Style block (paste verbatim)

> Hand-crafted graphic painting for a stylised 2D animated feature. Characters are drawn with confident, slightly uneven hand-inked dark outlines of varying weight; their forms are built from a few bold, simplified planes of flat colour with hard-edged cel shadows and one rim-light shape, with no airbrushed gradients, no waxy or glossy skin and no fine pore-level detail. Faces keep simple, readable shapes. Backgrounds are looser: gouache and watercolour washes that bleed and soften toward the edges of the frame, with visible paper grain, dry-brush strokes and a few graphic accents. Shadows carry a subtle printed halftone dot texture. Light is graphic, not photographic: hard-edged shapes of warm gold and cold blue, a limited palette of deep indigo, maroon, ochre, saffron and gold, with a faint print-misregistration colour offset only on the brightest light edges. Everything looks hand-made and slightly imperfect. Not photoreal, not 3D, not glossy, not airbrushed, not anime.

## Motion recipe (post, `tools/post_look.py`)

- On twos (12 drawings/s), with selected holds.
- Line and texture boil: a tiny hand-drawn wobble that changes every 2 frames (`--boil`).
- Paper grain overlay, grade per scene, print offset only on light accents.
- Prefer a locked camera; any camera move simple and deliberate.
