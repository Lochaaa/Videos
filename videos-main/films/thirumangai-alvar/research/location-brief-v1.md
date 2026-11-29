# Location design brief v1: Thirumangai Alvar film (showrunner, 2026-11-22)

Director: "continue locations task" (after the research). This round is EXPLORATION only (free Codex stills); nothing is
approved by us. The director reviews in the app.

## Read first
- `CLAUDE.md` (hard rules: verbatim blocks, never overwrite, prompts kept next to images).
- `films/thirumangai-alvar/research/locations.md` (§0 period frame and anachronism list; your location's section) and its
  refs in `research/refs/locations/<id>/` and `_period-anchors/` (LOOK at them with the Read tool; never attach them to a
  generator, never copy them).
- `films/thirumangai-alvar/locations/_location-rules.md` (the LOCATION RULES block, pasted verbatim in every prompt).
- `films/thirumangai-alvar/gita.md` (respect rules + director decisions) and `script-rough-v1-te.md` (what happens there).
- Format to follow: `films/mudhal-alvars/locations/ashrama-exterior/gita.md` (Canonical description block + Lighting
  states) and a Style C location prompt, e.g. `films/mudhal-alvars/locations/ashrama-exterior/sheet/style-c/
  ashrama-exterior-night-c1-codex.prompt.md` (STYLE, LOCATION RULES, LOCATION, SCENE, COMPOSITION, REFERENCE IMAGES,
  AVOID). `style/style-c.md` holds the Style C v1 block.

## For each location id
1. `films/thirumangai-alvar/locations/<id>/gita.md`: title, status `exploration v1`, used in (script sections), a
   "Canonical description block (paste verbatim)" paragraph (layout, materials, scale, plants, what is always there),
   "Lighting states" (one line each, from the script and research §0.4), notes (period anchors used, anachronisms avoided,
   open questions).
2. Prompts in `locations/<id>/explorations/<id>-<state>-v1.md`: STYLE (verbatim) + LOCATION RULES (verbatim) + LOCATION
   (the gita block verbatim) + SCENE (the lighting state, the view: an establishing view, plus an interior/key view where
   the script plays inside) + COMPOSITION (horizontal 16:9 film frame, no people unless named, no text) + REFERENCE IMAGES
   (image 1 = `films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png`, STYLE ANCHOR, technique only. Do NOT attach
   `ashrama-exterior-dawn-c1-codex.png`: it carries a fake signature that Codex copies into the corner, and it pulls huts
   toward the ashrama design (showrunner 2026-11-22). Add to AVOID: signatures, initials, scribbles in the corners) + AVOID (the anachronisms that threaten THIS place).
3. Queue `films/thirumangai-alvar/locations/_explore-queue-<batch>-v1.txt` (one line per job: `<abs prompt.md> <abs out.png>
   <abs ref1> [<abs ref2>]`) and run `tools/run_jobs.sh <queue> 2`. Never overwrite: redo = `-v1b`, `-v2`.
4. Look at every result (Read the PNG): period-correct (no tall gopuram, no modern things, no wrong plants), no people,
   no text, readable layout. One corrected rerun if clearly wrong.
5. Do not use the review inbox; the showrunner raises the review items. Do not touch characters or other batches' files.

## Report back (under 250 words)
ids made, image paths, which open director questions each image illustrates, anything you could not do.
