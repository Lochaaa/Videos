# Character design brief v1: Thirumangai Alvar film (showrunner, 2026-11-21)

Director: "Look at reference photos wherever required, but generate the character images for my review." This round is
EXPLORATION only (free Codex stills). Nothing is approved or locked by us; the director reviews in the app.

## Read first
- `CLAUDE.md` (hard rules: verbatim blocks, never overwrite, prompts kept next to images, lean-body guard).
- `films/thirumangai-alvar/research/characters.md` (period, costume, each character; the refs in `research/refs/characters/`
  are for you to LOOK at with the Read tool; NEVER attach them to a generator, never copy them).
- `films/thirumangai-alvar/gita.md` (respect rules + the director's decisions of 2026-11-21) and `breakdown-v1.md`.
- `library/characters/thirumangai-alvar/gita.md`, `library/characters/kumudavalli-nachiyar/gita.md` (stay consistent:
  same Style C, same period, same scale notes), `library/characters/_rules/thirumangai-cast-rules.md` (Thenkalai tiruman).
- `style/style-c.md` (the Style C v1 block) and the prompt template
  `library/characters/thirumangai-alvar/explorations/thirumangai-alvar-A-explore-v5a.md` (STYLE / CHARACTER / SCENE /
  COMPOSITION / REFERENCE IMAGES / AVOID).

## Period and costume rules (from the research; apply to everyone)
- Pallava-period South India (7th-8th c.), plausible and pre-modern. Men: bare chest (lean-body guard: never defined
  pectorals or abs), tucked lower cloth (veshti / kacham), knotted sash; warriors wear the side topknot. Women: a full
  old-Tamil saree with a blouse (modest, never sensual), sculpture-period hair and ornaments. Kings: the short plain
  cylindrical Pallava-portrait crown; no human wears a tall god-crown. No plate or chain armour.
- Sacred thread: Thirumangai Alvar has NONE. Brahmin characters wear it over the LEFT shoulder (studio rule). Everyone else
  (king, ministers, physician, warriors, farmers, companions): no thread in this round; note it as an open question.
- Marks: Srivaishnavas wear the Thenkalai tiruman per the cast rules; when a tiruman shows, attach
  `style/refs/tiruman-thenkalai-diagram.png` as the LAST reference image and say it governs mark shape and placement only.
  Never Vadakalai shapes. No Shaiva markers on any Vaishnava. Thirugnanasambandar is shown as the Shaiva tradition shows
  him (holy ash, rudraksha, golden cymbals), with full respect (director decision).
- Respect: no caricature, no comic villains, no gore. The vihara's people are shown respectfully. Apsaras are graceful and
  fully dressed.

## How to make each character
1. `python3 tools/cast.py new <id> --name "<Name>"` then `python3 tools/cast.py add thirumangai-alvar <id>` (so the review
   app shows it). Ids are kebab-case.
2. Write `library/characters/<id>/gita.md` in the format of kumudavalli-nachiyar's gita: status `exploration v1`, who
   (tradition, script sections), a "Canonical description block A (paste verbatim)" paragraph, props, never, open questions.
   Groups (armies, crowds, disciples, apsaras) get ONE gita with one block per type.
3. Prompt `library/characters/<id>/explorations/<id>-explore-v1.md`: STYLE = the Style C v1 block verbatim; CHARACTER = the
   gita block verbatim (`tools/build_prompt.py --style style/style-c.md --char <gita>::A ...` builds both); SCENE = a plain
   softly washed Style C paper background, no setting; full body head to toe, ~85% of frame height, vertical 2:3 (groups:
   a lineup, horizontal 3:2, each figure full body, a plain background); REFERENCE IMAGES: image 1 is
   `films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png` (STYLE ANCHOR: technique only, never its people); add
   the tiruman diagram last when marks show. AVOID: photorealism, 3D, anime, text, defined abs, modern items, wrong marks.
4. Queue file `library/characters/_explore-queue-<your-batch>-v1.txt`, one line per job:
   `<abs prompt.md> <abs out.png> <abs ref1> [<abs ref2> ...]`, then run `tools/run_jobs.sh <queue> 2` (concurrency 2; it
   is free; the tool keeps the prompt next to each image). Never overwrite: a redo is `-v1b`, `-v2`.
5. Look at every result (Read the PNG). Check: face and age right, costume of the period, marks exactly as briefed, hands,
   modesty, no text. If a result is clearly wrong, write a corrected prompt as `-v1b` and run it once. Do not touch other
   characters' files. Do not use the review inbox; the showrunner raises the review items.
6. Main (recurring) characters: TWO variants (`-explore-v1a`, `-explore-v1b`) that differ in a clear design choice (face,
   build, costume colour); one-scene characters: one image.

## Report back (under 250 words)
ids made, image paths, the design choice behind each a/b pair, anything you could not do, open questions.
