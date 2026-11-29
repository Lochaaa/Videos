# Image model evaluations

Same prompt, same style reference, one take per model. Record every comparison here.

## 2026-11-17 — Mudhal Alvars v3 (white dhoti), Style A

Sheet: `films/mudhal-alvars/dailies/model-compare-v3.png`

| | Codex built-in image_gen | MiniMax H3 Image (Higgsfield, 2k) |
|---|---|---|
| Forehead Y-tiruman | Correct on all 3 | **Wrong on all 3**: horizontal white bars (Shaiva-like) fused with a Y |
| Body U marks | Correct | Correct (with red centre line) |
| White dhoti, coloured angavastram | Correct | Correct |
| Match to style ref | Close: dense ornament, gold speckle, paper grain, warm palette | Partial: flat clean vector, sparse foliage, little texture |
| Faces | Indian folk-storybook, consistent across the 3 | More generic Western cartoon (Peyalvar especially) |
| Resolution | 1024×1536 | 1664×2496 |
| Speed | ~3–5 min each | ~30 s for all 3 |
| Cost | Free (ChatGPT plan) | 3 credits each |

Verdict: **Codex leads for the exploration and design stage** of this film, because sacred markers must be right and it matches the reference better. MiniMax's flatter look might animate more cleanly; retest it with the mark explicitly drawn in a reference image before ruling it out.

### Round 2: three more models (same prompts, same style ref)

Sheet: `films/mudhal-alvars/dailies/model-compare-v3-all.png` (5 models × 3 characters)

| Model | Y-tiruman | Other iconography | Style match | Faces / design fidelity | Res | Credits | Elements support |
|---|---|---|---|---|---|---|---|
| **GPT Image 2.6** (Higgsfield, quality high, 2k) | Correct ×3 | Correct; tulasi mala | **Best**: dense ornament, autumn leaves, teal night, paper grain, very close to the ref | Matches gitas (silver topknot, low bun, joy, rapture) | 1360×2048 | 2.75 | Yes |
| **Nano Banana Pro** (2k) | Correct ×3, crispest | Bead strands tied around the bun (could read as rudraksha) | Flatter, cleaner modern picture-book; decorative frame of foliage | Some drift: Bhoothathalvar's bun on top and calmer joy; Peyalvar in a dance pose | 1696×2528 | 2 | Yes |
| Codex image_gen | Correct ×3 | Correct | Very close to GPT Image 2.6 (same family) | Matches gitas | 1024×1536 | free | No (local) |
| MiniMax H3 Image | **Wrong** (horizontal bars + Y) | OK | Flat, sparse | Generic Western cartoon | 1664×2496 | 3 | No |
| FLUX 3 Image | **Wrong** (horizontal stripes on forehead **and body**) | Gold bangles, earrings, necklaces (violates the ascetic rule) | Muted gouache | OK | 1664×2512 | 3 | No |

Note: Higgsfield reports `nano_banana_pro` jobs internally as model `nano_banana_2`.

**Verdict:**
- Exploration: **Codex** (free; same look as GPT Image 2.6, so designs carry over).
- Keyframes and production: **GPT Image 2.6 on Higgsfield** (best style match, correct marks, Elements for consistency, 2k).
- Alternative look: **Nano Banana Pro** if the director wants flatter, more graphic, more animation-friendly shapes.
- Dropped for this film: MiniMax H3 and FLUX 3. Both draw Shaiva-style horizontal marks.

Total spend for both rounds: 32.25 credits.

## 2026-11-17: Style A vs Style B (Thenkalai v5 cast rules, Codex)

| | Style A (folk storybook) | Style B (temple-festival painting) |
|---|---|---|
| Lineup | `characters/_lineups/cast-lineup-v5-stylea-codex.png` | `characters/_lineups/cast-lineup-v5-styleb-codex.png` |
| Scene test | n/a | `renders/style-tests/vestibule-lamp-v5-styleb-codex.png` |
| Thenkalai marks | Y forehead ✓, filled rectangles ✓; some side marks miss the red line | Same; one take put 4 belly marks on Peyalvar |
| Character fidelity | Good; Bhoothathalvar stocky (right) | Bhoothathalvar drifts into a bodybuilder; Peyalvar gets earrings |
| Mood | Calm, decorative, storybook | Cinematic, lamp-lit, emotional; best for the night vestibule |
| Animation risk | Low: flat shapes animate cleanly | Higher: painterly texture and semi-real faces flicker and drift |

Style B on Higgsfield: 3 of the 4 refs were rejected by moderation (false positive), so only the Perumal–Andal painting works there; Codex can use all four.

## 2026-11-17: Video model test (S05-030, Style B, same start and end keyframes, same prompt)

Comparison: `films/mudhal-alvars/renders/motion-tests/S05-030-compare-3models.mp4` (raw and post-look for each model)

| Model | Settings | Credits | Output | Motion (mean / max jump / jitter) | Notes |
|---|---|---|---|---|---|
| Kling 3.0 | pro, 5 s, sound off | 8.75 | 1912×1080 | 0.48 / 1.67 / 0.12 | Rock-stable identities; almost static, ignored the push-in; glow builds well. Best for calm holds. |
| MiniMax H3 | 2K, 5 s | 10 | 2560×1440 | 0.85 / 4.74 / 0.65 | Stable, highest resolution, small head turns; one jumpy moment. |
| Seedance 2.0 | 720p std, 5 s, no audio | 22.5 (1080p = 60) | 1280×720 | 2.71 / 5.12 / 1.06 | Most alive: real push-in, expressions evolve to wonder, glow blooms; identities held. Most expensive, lowest resolution. |

All three kept faces, marks and costumes stable from start to end frame, with no figure in the centre. Post look (`tools/post_look.py --twos --texture 0.22 --grade presence --offset 1`) adds on-twos stepping, painted grain and a warm grade.

## 2026-11-17: Graphic keyframes test (S05-030, Seedance 2.0 720p, 22.5 credits)

Comparison: `films/mudhal-alvars/renders/motion-tests/S05-030-compare-graphic.mp4`
- The B-graphic keyframes (ink outlines, flat planes, halftone) held their graphic style through the whole animation; the locked camera was respected; identities and marks held.
- Motion: mean 1.25 (vs 2.71 painterly), calmer and more deliberate; the max jump of 11.96 is the intended lightning flash.
- Post: `--twos --boil 2 --texture 0.25 --grade presence --offset 1`.

## 2026-11-17: Style C exploration (stills, Codex)

Contact sheet: `films/mudhal-alvars/dailies/style-c-v1-contact.png`. Recipes in `style/style-c.md`.

## 2026-11-17: Style C v1 motion test (S05-030, Seedance 2.0 720p std 5 s, 22.5 credits)

Keyframes: `renders/style-c/style-c1-presence-start-codex.png` (relit dark) → `style-c1-presence-end-codex.png`. Prompt: `prompts/S05-030-motion-stylec-v1.md`.
Comparison (painterly B / B-graphic / Style C raw / Style C post): `films/mudhal-alvars/renders/motion-tests/S05-030-compare-styles.mp4`
- Style held through the clip: ink line, watercolour washes and torn paper edges stayed put; identities and all marks held; locked camera respected; lightning flicker at the door as asked.
- The best moment is the background: the indigo wash blooms into saffron like wet paint spreading, which is the look we want.
- Motion: mean 1.36 (B-graphic 1.25, painterly B 2.71), calm and deliberate.
- **Defect:** for 0.3–1.0 s the light first appears INSIDE Bhoothathalvar's chest mark (the red line glows like a lamp) before spreading. Seen from this camera, the circle's empty centre overlaps his chest, so the model put "light from the centre" on his body. Not acceptable: the presence must arise in the empty space, never from an Alvar. Fix: prompt the light as a soft gold glow in the AIR in front of and between them (never on any body or mark), and/or stage the camera higher so the centre of the circle is visible floor and air.
- Post: `--twos --boil 2 --texture 0.25 --grade presence --offset 1`.

## 2026-11-17: Style C v2 motion test (glow fix; Seedance 2.0 720p std 5 s, 22.5 credits)

Keyframes: `renders/style-c/style-c1-presence-start-v2-codex.png` → `style-c1-presence-end-v2-codex.png` (high angle from the rafters, so the empty centre of the circle is visible floor and air). Prompt: `prompts/S05-030-motion-stylec-v2.md`.
Comparison: `films/mudhal-alvars/renders/motion-tests/S05-030-compare-styles-v2.mp4`
- Fixed: a tiny spark appears at 0.8 s over the empty floor in the middle of the circle, rises and swells into the radiance; it never starts on a body or mark. Walls bloom indigo → gold; lightning flicker kept.
- Motion: mean 1.14 / max 4.49, the calmest take so far; locked camera held.
- Watch: from this angle the finished radiance overlaps Bhoothathalvar's dhoti in screen space (it reads as in front of him). Lesson for the storyboard: for any shot where light or the Lord appears in the circle's centre, stage the camera so the centre is clear of bodies (high angle, or a gap between two saints).
- Post: `--twos --boil 2 --texture 0.18 --grade presence --offset 1` (texture lowered from 0.25 to soften the filter-like grain).
