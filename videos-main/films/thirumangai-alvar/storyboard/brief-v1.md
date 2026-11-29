# Storyboard brief v1 (showrunner, 2026-11-22)

The director: "lets work on the script and start thinking about shots. think like a top notch cinematographer to design
shots that are aesthetic and communicate the emotion well." This round is the **shot list only** (text, free): no
keyframes, no prompts, nothing paid.

## Read first (all of them)
- `films/thirumangai-alvar/cinematography-v1.md`: THE visual approach (arc, motifs, camera grammar, respect rules,
  pasuram staging, colour script, and the exact shot format in section 8). Every shot must serve it.
- `films/thirumangai-alvar/script-final-v1-te.md`: the final Telugu narration (ignore the stray last line
  "తిరుక్కోవలూర్"). Read your sections closely, sentence by sentence.
- `films/thirumangai-alvar/gita.md` (respect rules + every director decision, incl. the Vedupari reveal: Garuda carries
  the Lord and Lakshmi IN FLIGHT and the disguised relatives are revealed as nityasuris; Vayalali at full-moon night;
  women's marks; the companions become his sishyas after the Vedupari).
- `films/thirumangai-alvar/breakdown-v2.md` (who and where, per section).
- Characters available (library ids; check each gita for its looks and status): see `films/thirumangai-alvar/cast.yaml`.
  Thirumangai Alvar looks: C newborn, D youth, A Kaliyan the chieftain-warrior, A2 Kaliyan the Vaishnava chieftain (after
  Pancha Samskaram, until the Vedupari), B the saint (after the mantra). The companions: look A (before the Vedupari),
  look S (sishyas, after). Kumudavalli: block A (locked), APSARA, GIRL. Thayar: A base, B Vanjulavalli, C Ennai Petra.
- Locations: `films/thirumangai-alvar/locations/<id>/gita.md` (each has lighting states; use them). Montage plates:
  `locations/montage/`.
- For screen craft reference, look at how `films/mudhal-alvars/shots.yaml` writes `action` (start / end pose, one
  clear motion, screen direction) and at a few of its keyframes in `films/mudhal-alvars/renders/`.

## Your job
Write `films/thirumangai-alvar/storyboard/shots-<your part>.yaml`: a YAML list of shots in the format of
cinematography-v1.md section 8, for your sections only, in order. Then `storyboard/<your part>-notes.md` (under 400
words): the sequence-by-sequence idea (how each scene's shots build the emotion), the motifs you planted, the shots you
are least sure of, and any narration sentence that is hard to picture (and how you solved it).

Rules:
- Every narration sentence of your sections appears in exactly one shot's `narration` (verbatim Telugu), in order;
  a long sentence may span 2-3 shots (repeat it with "(cont.)"). Some shots have no narration (breathing beats, music,
  sound): at most one in five.
- Durations: about 0.75 s per Telugu word of the narration a shot covers; pasurams about 40 s each in 3-6 shots.
- Average shot about 5 s (Act II and §5 faster, Act IV slower). Target counts: §1 ~22, §2 ~35, §3 ~15, §4 ~48,
  §5 ~28, §6 ~30, §7 ~60, §8 ~32, §9 ~12. Fewer, better shots beat more shots.
- Use only existing character and location ids; if a shot truly needs something we have not built, mark it
  `needs: <what>` and list it in your notes.
- Think like a great DP: motivated light, strong silhouettes, depth (foreground / middle / background), negative space for
  loneliness, symmetry for the divine, close-ups for decisions, wides for consequence. Vary sizes (never three mediums
  in a row). Respect the 180-degree line within a scene. Plant and pay off the motifs.
- Remember the generator: one action per shot, at most two people in a close shot, no fight choreography, simple
  camera moves only, faces readable.
- Do not edit any other file. Do not touch the review inbox.

Report back under 200 words: shot count per section, total duration, files written.
