# Location brief v2 (temples): Thirumangai Alvar (showrunner, 2026-11-22)

The director reviewed the temple plates and wrote two notes:
- Event 20261122-143429-f78a: "gopuram is wrong. not traditional south india temple gopurams and temple styles. this
  applies for all temple shots. research and update".
- Event 20261122-144216-88f0: "some things will be absent as they are not built yet. but construction style should not
  be different. but we will try to match how temples would have looked back then."

Every temple location gets a **v2 exploration** (free Codex stills). Nothing is approved by us.

## Read first
- `research/location-brief-v1.md`: same method, prompt format and files. Read its warnings too: never attach the
  ashrama plate, and put signatures in AVOID.
- `locations/_location-rules.md` **draft v2**: the new LOCATION RULES block with the Dravidian temple sentences and the
  gopuram scale in the status note. Paste it verbatim.
- `research/temple-architecture-v1.md`:
  - §1 is the vocabulary;
  - §1.9 is the checklist for every temple prompt;
  - §2.2 is the rule;
  - §3 has YOUR temple's present-day look and the "how to draw it in our film" note.
- Its refs are in `research/refs/locations/<id>/` and `_period-anchors/`. LOOK at them; never attach them to a generator.
- `gita.md` of the film (respect rules: no Shaiva markers in frame; no deity images in empty sets).

## For each location
1. **gita.md:**
   - Rewrite the canonical block's temple sentences in the §1 vocabulary. Name the gopuram storey count per the scale:
     2 for village temples, 3 for important ones, 3 at most for royal ones, with 2-storey inner gopurams.
   - Name the vimana's real shape from §3: its storeys, the cupola shape (square, octagonal, round or apsidal) and one
     finial.
   - The vimana must be at least as tall as the gopuram and visible above the walls (except Srirangam's low Ranga
     vimana).
   - Keep everything else in the block, and keep the lighting states.
   - Status becomes `exploration v2 (temple rule v2)`, with one line on what changed and why, citing the two events.
2. **Prompts:** `explorations/<id>-<state>-v2.md`, made the same way as v1: STYLE + LOCATION RULES (v2) + LOCATION + SCENE
   + COMPOSITION + REFERENCE IMAGES (image 1 = the Style C anchor) + AVOID.
   - **Do not attach the v1 plate.** It carries the wrong architecture.
   - **AVOID** must include: a plain doorway or gap in a wall without a tower, onion or bulbous domes, round arches, North
     Indian curved spires, stupas, pagoda or Chinese roofs, Mughal shapes, towering 7-11 storey gopurams, bright
     repainted multicolour stucco, signatures.
   - One view per state you made in v1, usually the establishing view.
3. **Queue:** `locations/_explore-queue-temples-<batch>-v2.txt`, then run `tools/run_jobs.sh <queue> 2`. Never overwrite.
4. **Check every result** (Read the PNG) against §1.9:
   - a real gopuram: granite base, receding storeys lined with miniature pavilions, wagon-roof crown with a row of
     finials;
   - a real vimana with one cupola;
   - no domes or arches;
   - no people, deities or text.

   If one is clearly wrong, rerun it once as `-v2b`.

## Batches
- **temples-a:**
  - `srirangam`: states "before" and "after" only. Read the director's note in its gita: the outer wall stands well back
    from the river, and the Ranga vimana keeps its iconic form, lime plaster allowed. The one-tall-gopuram state is
    retired.
  - `thiruvali-thirunagari`, `thirukkannamangai`, `thiruvindalur`, `thiruninravur`, `thirukkadalmallai` (the Shore
    Temple as built, no town gopuram), `kanchipuram`.
- **temples-b:**
  - `uthamar-koil`, `thirukkurungudi`, `sweta-pushkarini`, `captivity-temple`, `thirukkuraiyalur` (only if its plate
    shows a temple).
  - Montage plates with temples, as `locations/montage/explorations/montage-<id>-v2.png`: `tondai-nadu`, `chola-nadu`,
    `nadu-nadu`, `pandya-nadu`, `tirumala`, `ahobilam`. `malai-nadu` stays Kerala-style, with sloping roofs; redo it only
    if its v1 is wrong for Kerala.
  - `sirkazhi` is approved: do NOT redo it. Only report whether its temple buildings break the v2 rule.

## Do not
- Touch the review inbox, characters, approved locations other than reporting, or the rules file.

## Report back (under 250 words)
Ids done, image paths, any -v2b rerun and why, anything still wrong or unsure.
