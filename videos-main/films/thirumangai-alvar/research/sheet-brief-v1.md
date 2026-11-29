# Model-sheet brief v1: Thirumangai Alvar films (showrunner, 2026-11-22)

The director reviewed the character cards in the app on 2026-11-22 (batch b-20261122-143030-b15b plus three single
events). Approved designs now get **Style C model sheets** (free Codex stills). A few designs get one more **exploration**
round instead. Nothing here is `sheet_ok` or `locked`: the director approves the sheets later in the app.

## Read first
- `CLAUDE.md` (verbatim blocks, never overwrite, prompts next to images, lean-body guard).
- `.claude/skills/lock-character/SKILL.md` steps 2-3 (we do 2 and 3 only; no Higgsfield element, nothing paid).
- `films/thirumangai-alvar/gita.md` (respect rules and director decisions), `style/style-c.md`.
- **Worked example, already running (copy its pattern):** `library/characters/_sheet-build-tm-b1.py` built the sheets
  for chola-commander, thaladhuvan and kapila-disciples (see their updated `gita.md` status lines too). Kumudavalli's
  approved sheets show the target: `library/characters/kumudavalli-nachiyar/sheet/style-c/*-c1-codex.prompt.md`.
  Deities: `library/characters/perumal/sheet/style-c/perumal-{turnaround,expressions}-c1-codex.png` (the locked Perumal
  sheets) and their prompts.

## For every APPROVED character
1. **gita.md:** set status to `**sheet_in_progress**`, quote the director's event id and card, and record the approved
   image path. Make the canonical block match the approved image exactly: look at the PNG and fix any colour, hair,
   ornament, prop or placement words that differ. Never change a block the director has LOCKED. For an a/b pick, the
   chosen block becomes the canonical `block A` heading. Re-head the other one `## Retired block Ab: ... (not chosen
   2026-11-22; do not use)`. Then `build_prompt.py ::A` can never pick it (it matches `block A\b`). Write the director's
   answers into the "Director decisions" list and strike the settled open questions.
2. **approved.json** (like `kumudavalli-nachiyar/approved.json`): character, status `sheet_in_progress`, approved date,
   design_version, approved_by (event id + quote), identity_refs.c = [approved exploration path, relative to the
   character folder].
3. **Sheets**, written to `library/characters/<id>/sheet/style-c/`, tag `c1`, `-codex` suffix:

   | Kind | Sheets | Format |
   |---|---|---|
   | RECURRING character | `<id>[-<look>]-turnaround-c1-codex.png` and `-expressions-c1-codex.png`; add `-hands-props-c1` only where noted | Turnaround: front, three-quarter, side, back; one row; same scale; horizontal 3:2. Expressions: six head-and-shoulders portraits, 3x2, chosen for the character's story moments (dignified, never comic) |
   | ONE-SCENE character | turnaround only | |
   | GROUP | one `<id>-lineup-turnaround-c1-codex.png` | Horizontal 3:2. Top row: each type in front view. Bottom row: the same types in back view, in the same order and at the same scale |

   - **Prompt:** STYLE + CHARACTER via `tools/build_prompt.py --style style/style-c.md --char <gita>::<label>` (verbatim).
   - **SCENE:** "MODEL SHEET ... on plain warm cream watercolour paper with soft torn painted edges and no scenery".
   - **REFERENCE IMAGES:**
     - image 1 = the DIRECTOR-APPROVED exploration (for a lineup, name the figure to draw: left, middle or right);
     - image 2 = `films/mudhal-alvars/renders/style-c/style-c-c2-scene-codex.png` (STYLE ANCHOR: technique only);
     - the tiruman diagram `style/refs/tiruman-thenkalai-diagram.png` LAST, only when a man's Thenkalai tiruman shows.
   - **AVOID:** include the lean-body guard (no defined pectorals or abs), no text, labels or signatures, and the
     character's own Never list.
   - **Queue:** `library/characters/_sheet-queue-tm-<batch>-c1.txt` (lines: `<prompt.md> <out.png> <refs...>`), then
     `tools/run_jobs.sh <queue> 2`. Never overwrite: a redo is `-c1b`.
4. **Check each result** (Read the PNG):
   - same face, costume and colours as the approved image;
   - right number of views;
   - hands with five fingers, two different legs and feet (left and right);
   - marks exactly as briefed;
   - no text.

   If a sheet is clearly wrong, write `-c1b` with a corrected prompt and run it once. Record the sheet paths in
   approved.json `sheets.c`.

## Women's forehead mark (director note 20261122-143030-8682 on the old Vaishnava woman: "needs thiruman")
Until the director answers card q-20261121-215741-036, every SRIVAISHNAVA WOMAN (old Vaishnava woman, the physician's
wife, Neelan's mother, the women among the devotees) wears Kumudavalli Nachiyar's mark, in these words: "On her forehead a
single thin, vertical red-orange srichurnam line between her brows and, just below it, a very small, short horizontal line
of white thiruman (white clay); no other marks." Put the sentence in her block (replacing "bare forehead" words) and in
the sheet SCENE. Do NOT attach the men's tiruman diagram for women. Divine women (Thayar, the bride) and apsaras keep what
their approved image shows.

## Exploration redos (not sheets)
These go to `explorations/<id>-explore-v<N>.png`. Use image 2 = the previous exploration with "ONE CHANGE" wording, as in
`chola-commander-explore-v1b.prompt.md`. Run each once. Raise nothing; report back.

## Do not
- Touch the review inbox (the showrunner raises and closes the cards).
- Touch another batch's characters, or any LOCKED block. The two exceptions, in batch "heroes":
  - adding Kumudavalli's two approved looks as new blocks;
  - promoting Thirumangai's looks C and D.
- Spend credits (Codex only).

## Report back (under 300 words)
- Each id: gita changes in one line, sheet paths, and any `-c1b` redo with the reason.
- Anything that failed or that you could not decide.
