> **APPROVED** by the director, 2026-11-17: circle positions (Poigai inner-door side, Bhoothathalvar back by the niche, Peyalvar front-door side, the Lord in the centre); Poigai sleeps on his left side; running time 4:12, no trim.

# Storyboard v2: The Lamp at Thirukovalur

Status: **draft for director review** (storyboard-dp, 2026-11-17).
- Source: `script.md` APPROVED v4, the director's staging notes of 2026-11-17, and the final verse recordings.
- Shot data: `shots.yaml`. This page is generated from it.
- v1 is kept unchanged in `dailies/storyboard-v1.md`.
- No keyframes or prompts yet; `style: null` on every shot.

## What changed from v1

- **Standing (S04-050 to S09):** the three no longer stand in a line. They huddle in a small **circle** in the middle of the passage, facing one another, and the presence is in the **centre** of the circle.
  - Restaged angles: the master at head height, in-circle singles (C), over-the-shoulder shots across the circle (O), and one top-down (T).
- **Sleeping (S02-060/070):**
  - Poigai lies on his left side facing camera, with his left arm folded under his head as a pillow.
  - His head is still toward the inner door.
- **Sitting (S03-050/060, S04-040):**
  - The two sit facing each other along the passage, knees almost touching, seen in a profile two-shot.
  - S03-060 now has them talking softly.
- **Lamp (S06):**
  - The niche lamp kindles by itself, with no flint, and nobody handles it. The v1 shots of taking and returning the lamp are gone.
  - It is a match cut from the cosmic sun-flame (S06-030) to the tiny real flame (S06-040).
- **Perumal (S08-S09):**
  - The radiance in the centre swells and takes form (S08-030). The Lord stands in the very centre of the circle and gives darshan to all three.
  - Peyalvar reacts first (S08-020) and sings V3.
  - The close-ups keep the order of V3's phrases: the Lady, His face, the discus, the conch.
  - The "inner-door end" darshan and the axial point-of-view setup are removed.
- **Verse timing:** Scenes 6–8 are now timed to the final recordings. There are no placeholders left.
- **Arm tiruman** (cast rules v10): the marks sit on the outer side of the upper arm. The framing notes are updated (see Risks).

## Summary

- **60 shots, 252.2 s (4:12) at 24 fps** (about 6,053 frames).
  - Fixed timing: Scenes 1–5 and 9, 33 shots, 139 s.
  - Scenes 6–8: 27 shots, 113.2 s.
    - Verse spans: 18 shots, 70.2 s.
    - Narration and reaction shots before or after the spans: 9 shots, 43 s.
- **Over target by about 12 s.** Possible trims, all for the director:
  - Silence in the recordings: V3 ends with 5.1 s of silence, and V1 and V2 each end with 2.3 s.
  - The 15 s run-up before V3 in Scene 8.
  - Narration lengths, which are estimates (about 3 words/s) until the narration is recorded.

| Scene | Shots | Duration |
|---|---|---|
| 1 The storm | 4 | 20 s |
| 2 The first arrives | 7 | 25 s |
| 3 The second arrives | 6 | 26 s |
| 4 The third arrives | 6 | 25 s |
| 5 The fourth | 6 | 25 s |
| 6 The lamp of the world (V1) | 8 | 32.2 s (V1 22.2 + 10) |
| 7 The lamp of love (V2) | 7 | 30.9 s (V2 20.9 + 10) |
| 8 The vision (V3) | 12 | 50.1 s (15 + V3 27.1 + 8) |
| 9 The first pasurams | 4 | 18 s |

**Shots per location:**
- idaikazhi: 46 shots.
  - dark-storm 16, presence 4, one-lamp 10, darshan 13.
  - Transitions 3: dark-storm to presence, presence to one-lamp, one-lamp to darshan.
- ashrama-exterior: 7 shots (night-storm 5, dawn-after-storm 2).
- thirukovalur-storm: 4 shots (night-storm).
- vision-cosmic-lamp: 2 shots (cosmic).
- vision-heart-lamp: 1 shot. This is a **proposed id with no gita yet**.

**Shots per character:**

| Character | Shots | Screen time |
|---|---|---|
| poigai-alvar | 27 | 113.0 s |
| bhoothathalvar | 21 | 92.1 s |
| peyalvar | 20 | 88.3 s |
| perumal | 9 | 40.4 s; from S08-030 only |

Shots where a character appears only as a soft foreground shoulder are counted.

**Characters per shot:**

| Characters in frame | Shots |
|---|---|
| 0 | 14 |
| 1 | 28 |
| 2 | 7 |
| 3 | 9 |
| 4 | 2 |

**Lip-sync shots: 13.**
- Dialogue, 7: S03-010, S03-040, S04-010, S04-020, S04-030, S05-040, S05-050.
- Sung verse, 6: S06-010, S06-050, S07-010, S07-040, S08-050, S08-100.

## Verse timing

How the timing works:
- Each recording plays without a break across its verse shots, and those shots add up exactly to the recording.
- Shot durations are given to 0.1 s. The editor conforms each cut to the nearest frame.
- Cuts sit in the sung pauses, found with ffmpeg silencedetect at -35 dB.
- L1–L4 are the four lines of the Tamil text in `script.md`.
- Where a sung phrase straddles two lines (the thanichol, or *thigazhum* in V3), the line split is **inferred from the pauses, not checked by ear**.

| Verse | Recording | Length | Sung phrases (s) | Shots |
|---|---|---|---|---|
| V1 (Poigai) | `audio/recordings/v1-take1.m4a` | 22.2 s (measured 22.187) | 0.93–3.33, 3.68–6.36, 6.76–9.83, 10.35–16.44, 16.82–19.93; then 2.3 s of silence | S06-010 to S06-060 |
| V2 (Bhoothathalvar) | `audio/recordings/V2-take1.m4a` | 20.9 s (measured 20.907) | 1.13–3.19, 3.56–5.87, 6.36–8.98, 9.62–13.52, 14.03–15.39, 15.86–18.65; then 2.3 s of silence | S07-010 to S07-050 |
| V3 (Peyalvar) | `audio/recordings/V3-take1.m4a` | 27.1 s (measured 27.136) | 1.35–3.13, 3.58–5.72, 6.26–10.03, 10.70–14.39, 14.85–17.80, 18.29–21.99; then 5.1 s of silence | S08-050 to S08-110 |

V1 also has a short click at 0.0–0.37 s, which should be cleaned up. The per-shot line coverage, with in and out points, is in the Sound column of the scene tables below.

How the shots use the silences:
- **V1:** the tail silence plays over the others watching the flame steady (S06-060).
- **V2:** the tail plays over the heart-glow joining the niche lamp (S07-050).
- **V3:** the long tail holds Peyalvar lowering his arm into anjali (end of S08-100), then the Lord's silent blessing (S08-110).
- Each recording's head silence is the singer's breath before the first word: he closes his eyes, joins his hands or raises his arm in it.

## Shots with all four characters in frame (2)

| Shot | Length | Framing | In frame |
|---|---|---|---|
| **S08-040** "All three see Him" | 4 s, static, wide | Past Peyalvar's left shoulder (soft, lower right corner) | Perumal full figure, frontal, centre of the circle; Bhoothathalvar frame left; Poigai frame right |
| **S09-010** "All three bow" | 5 s, static, wide | Past Poigai's left shoulder (soft, lower right corner) | Perumal frontal, blessing; Peyalvar frame left; Bhoothathalvar frame right |

In both shots one Alvar is only a soft foreground shoulder, so three faces have to hold up: the Lord's and two Alvars'.

Fallbacks:
- S08-040: replace it with in-circle singles of Bhoothathalvar and Poigai looking up.
- S09-010: drop it and cut from S08-120 to S09-020.

**Perumal with one other character:** S08-030, the reveal past Peyalvar's shoulder. Peyalvar's shoulder and hair only; it is also a start-and-end keyframe shot.

**Perumal alone, frontal:**
- The close-ups S08-060 to S08-090.
- The silent blessing S08-110.
- S08-120, face and chest with Periya Piratti, under the narration.

## Blocking and camera (full detail in the comment block at the top of `shots.yaml`)

- **The circle.** Positions in the master:
  - **Bhoothathalvar** at the back, against the niche wall, facing camera. The niche lamp is just to frame right of his head.
  - **Peyalvar** on the front-door side (frame left), turned three-quarter toward the centre.
  - **Poigai** on the inner-door side (frame right), turned three-quarter toward the centre.
  - **The centre:** the presence (S05–S07), then the Lord (from S08-030).
- **Camera setups:**

| Setup | What it is | Use |
|---|---|---|
| M | Master, side-on, head height for the circle | Before S08 only |
| P | Profile two-shot at seated height | Scenes 3–4 |
| S | Side singles | Scenes 3–4 |
| D | Door diagonal | S03-030 |
| C | In-circle: the camera at the centre, looking out at one Alvar | Before S08 it stands where the presence is; after S08-030 it is the Lord's eyeline |
| O-pey / O-poi | Over Peyalvar's or Poigai's shoulder, across the circle | Dialogue and the Lord's frontal shots |
| T | Top-down | S05-020 only |
| X | Exterior door | Arrivals |

- **Perumal's framing:**
  - **Never in M or T.** In M He would stand in front of Bhoothathalvar; in T He would be seen from above.
  - Never seen from behind.
  - Always frontal, so Periya Piratti on His right chest (viewer's left) reads.
  - He faces whichever devotee we are looking past. That is how the cut shows "darshan to all three".
- **Screen direction:**
  - Exterior travel is always left to right, and every arrival enters from frame left.
  - In M and in both over-the-shoulder setups, Peyalvar stays left of Poigai.
- **Before S08-030** there is only pressure and a formless radiance at the centre (S05-010 to S08-020).

## Set references and camera angles still needed

1. **Circle-staging layout diagram (top-down).** A plan with the three named positions and the centre, attached to every circle keyframe. The two panels of `locations/idaikazhi/floorplan.png` currently disagree:
   - The master-view panel (and the drawing script's comment) shows two Alvars near the camera at the sides and one behind in the middle. This storyboard follows it.
   - The plan panel shows the mirror: two along the niche wall and one on the camera side, with his back to the master camera.
   - Needs a director decision, then a redraw by the owner of the floor plan.
2. **Top-down view of the set** through the roof (setup T, S05-020).
3. **In-circle views** (setup C) from the centre of the passage toward:
   - (a) the niche wall with the niche, for Bhoothathalvar;
   - (b) the front-door corner, for Peyalvar;
   - (c) the inner-door corner, for Poigai.
   - (b) and (c) show part of the **camera-side wall, which has never been rendered**. It needs a look: plain ochre with the lime-washed band and no niche.
4. **Over-the-shoulder diagonals** across the circle, from the front-door side (O-pey) and the inner-door side (O-poi).
5. **Seated-height master** (setup P) for the profile two-shot. Probably a lowered version of the existing master.
6. **Lighting:**
   - A **darshan** state rendered from the centre of the circle (the idaikazhi location gita says "from the centre of the three").
   - A **two-lamps** state is still missing (S07-050 to S07-070 use one-lamp, brighter).
7. **`vision-heart-lamp` location gita** (S07-030), still missing.
8. **No longer needed from v1:** the end-on view of the inner-door wall (the old axial setup). The door diagonal (D) is now used only for S03-030.

## Risks

1. **Four-character shots: S08-040 and S09-010.** These are the highest risk. See the fallbacks above.
2. **Three-character shots (9):** S04-050, S04-060, S05-010, S05-020, S05-030, S05-060, S06-070, S07-070, S08-010.
   - A circle is harder to hold than a line: overlap, who faces where, and the left/right order. Every one of these needs the circle layout diagram attached.
   - S04-060 and S05-010 are lit only by lightning.
3. **Two-character shots (7):** S03-050, S03-060, S04-040 (profile, seated); S05-040, S05-050 (over-the-shoulder dialogue); S06-060; S08-030 (with Perumal).
4. **Formless presence.** From S05-030 to S08-020 the centre glows with no figure. Image models tend to put a figure or silhouette into a glowing centre, so every prompt needs an explicit AVOID list. In the in-circle shots the camera itself stands at the centre.
5. **Moments where the tiruman is hidden or at risk.** The arm marks now sit on the outer side of the upper arm (cast rules v10).
   - S02-010/020: the angavastram is worn as a hood. It must sit back off the forehead.
   - S02-060/070: lying on his left side.
     - The left arm mark is under his head.
     - The right arm mark (outer side) faces up toward camera.
     - The belly marks are foreshortened, and the namam is seen sideways.
   - **Profile shots of the seated pair** (S03-050/060, S04-040 start):
     - The namam is seen edge-on and the knees hide the belly marks.
     - The near arm mark faces camera and reads well.
     - The side singles (S03-040, S04-020, S04-030) turn three-quarter toward camera to carry the face and namam.
   - **Frontal in-circle singles (C):** the arm marks are seen edge-on at the sides of the frame. The face, neck and chest marks carry these shots.
   - **Top-down S05-020:** no faces or namams, only hair, shoulders and the tops of the arm marks.
   - **Soft foreground shoulders** (S05-040, S05-050, S08-030, S08-040, S09-010):
     - The near arm's outer-side mark can fall in frame, so it must be correct even when soft.
     - Peyalvar's loose hair covers his back-of-neck mark.
     - Poigai's topknot leaves his visible.
   - **Every anjali shot:** keep the hands just below the chest mark.
   - **S08-050/100:** Peyalvar's raised left arm turns its outer-side mark toward the Lord and away from camera.
6. **Perumal detail:**
   - S08-030 (a start keyframe of pure radiance and an end keyframe with every attribute) and S08-040 (full figure inside a four-shot) are the hardest Perumal frames.
   - The close-ups S08-060 to S08-090 and S08-120 check one attribute each:
     - Thayar on the viewer's left
     - the Srivatsa
     - the Kaustubha as a lotus-red ruby
     - the chakra on the index finger only
     - the conch
7. **Perumal's scale.** He stands in a 1.8 m x 1 m passage among three standing men, under a low ceiling. The prompts let the rafters above Him dissolve into light.
8. **Darkness (16 dark-storm interior shots):** keyframes should freeze a lightning-lit moment so faces and namams can be judged.
9. **Lip sync on chant:** six verse shots need sync_so on adhyapakam singing, which may track worse than speech. The rest of each verse plays over vision shots, inserts, cutaways and Perumal close-ups.
10. **Verse line boundaries are inferred from the pauses.** Listen once before the shot lengths are locked. A shot edge that lands mid-word should move to the nearest pause.
11. **Timing:** Scene 8 runs 50.1 s, and the film runs 4:12 against a target of about 4:00 (see Summary for possible trims).

## Choices for the director to confirm

1. **Circle positions.**
   - Bhoothathalvar at the back (frontal to the master), Peyalvar on the front-door side, Poigai on the inner-door side.
   - This follows the master-view panel of the floor plan, not the plan panel, which shows the mirror arrangement.
2. **How Perumal is framed.**
   - Never in the master or the top-down.
   - Always frontal, past an Alvar's shoulder or in a clean shot.
   - He faces whichever devotee we look past: Peyalvar in S08-030/040, Poigai in S09-010.
   - Bhoothathalvar's darshan is shown through his face in those two four-shots.
3. **Only two four-character shots** (S08-040, S09-010), both static and 4–5 s, each with a fallback.
4. **V3's 5.1 s silent tail** is kept and staged as Peyalvar lowering his arm, then the Lord's silent blessing (S08-110). Trimming it would bring the film closer to 4:00.
5. **Sleeping on his left side facing camera,** so the face, chest and right arm mark read; this puts the left arm under his head.
6. **One top-down shot (S05-020)** for "pressed outward / no one has entered".


## Scene 1: The storm

4 shots, 20 s. Sound bed: rain, wind, rolling thunder; music: low drone.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S01-010 | 6 s | EWS, 18mm, slow crane down over the forest canopy toward the gopuram | **Storm over Thirukovalur: the single gopuram above the forest.** Start: black storm clouds over a dense, ancient forest canopy. A lightning flash reveals the single tall gopuram rising above the trees, its stepped tiers lit cold blue-white, while sheets of rain sweep across. End: the gopuram centred, trees thrashing, rain. No people.<br>*thirukovalur-storm / night-storm; no characters* | **narrator**: "It was a dark and stormy night in Thirukovalur." |
| S01-020 | 5 s | WS, 24mm, slow pan right | **Rain lashes the tiny temple town.** Slanting sheets of rain over coconut and palmyra palms and a handful of small thatched huts near the temple; branches whip in the wind. The pan carries us screen right, toward the forest where the ashrama stands. No people.<br>*thirukovalur-storm / night-storm; no characters* | rain, wind |
| S01-030 | 5 s | WS, 35mm, slow push-in toward the front door | **The ashrama stands alone in its clearing, without a lamp.** The humble mud-and-thatch hut alone in its forest clearing; rain pours off the thatch eaves; the tulasi madam stands in the swept yard. A lightning flash shows the shut front door: no lamp burns anywhere. No people.<br>*ashrama-exterior / night-storm; no characters* | **narrator**: "In the ashrama of Mrugandu Maharishi, every lamp had gone out." |
| S01-040 | 4 s | CU, 85mm, static (from M, on the niche) | **Inside, the niche lamp has gone out.** The small unlit clay lamp in the arched wall niche, barely visible in the dark. A last thin thread of smoke curls up from its blackened wick; a sliver of blue lightning from the front-door gaps (frame left) catches the clay rim and the smoke. Narration continues from S01-030.<br>*idaikazhi / dark-storm; no characters* | (narration continues); a hiss of wind at the door |

## Scene 2: The first arrives

7 shots, 25 s. Sound bed: rain, footsteps in mud, the door creak; inside, rain muffled.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S02-010 | 4 s | WS, 24mm, slow truck right alongside him | **Poigai Alvar walks alone through the storm.** On the narrow muddy forest path, Poigai walks screen left to right through driving rain, calm and upright, the lotus-pink angavastram drawn over his topknot like a hood but pushed back off his forehead so the namam stays clear. Steady, unhurried steps.<br>*thirukovalur-storm / night-storm; poigai-alvar* | **narrator**: "First came Poigai Alvar, looking for shelter from the storm." |
| S02-020 | 3 s | MCU, 50mm, static | **Lightning shows him the way.** Start: walking, head slightly bowed against the rain. A lightning flash lights his calm face cold blue-white (forehead namam and neck marks clear); he lifts his eyes and looks screen right. End: gaze held screen right, rain streaming down his face.<br>*thirukovalur-storm / night-storm; poigai-alvar* | thunder crack |
| S02-030 | 3 s | WS POV, 35mm, static, through dark tree trunks | **His POV: a lone hut in the clearing.** Through rain and black trunks, a lightning flash reveals the lone thatched hut in its clearing, right of centre. Darkness returns. No people.<br>*ashrama-exterior / night-storm; no characters* | thunder |
| S02-040 | 4 s | WS, 24mm, static with a slight follow pan right | **He crosses the clearing to the door.** Poigai crosses the swept yard screen left to right with steady, unhurried steps, past the tulasi madam, toward the low front door under the dripping eaves at frame right. End: he stoops under the eaves at the door.<br>*ashrama-exterior / night-storm; poigai-alvar* | rain off the thatch |
| S02-050 | 4 s | WS, 24mm, static (M) | **He steps into the dark idaikazhi.** Start: the front door at frame left opens a crack of cold blue storm light and Poigai ducks in under the low lintel. He closes the door behind him and shakes the rain from the pink angavastram. End: standing at the front-door end, the cloth in both hands, a blue sliver across his face and chest.<br>*idaikazhi / dark-storm; poigai-alvar* | **narrator**: "In the dark hut he found the idaikazhi and lay down to sleep." |
| S02-060 | 4 s | WS, 24mm, static (M lowered to about 60 cm) | **Room for one to lie: he lies down, his arm for a pillow.** Start: kneeling, he spreads the angavastram on the beaten-earth floor. He lies down along the passage on his LEFT side, facing camera, his left arm folded under his head as a pillow, his right arm resting along his side; head at the inner-door end (frame right), feet toward the front door. End: lying still, his body filling the passage from door to door, face and chest toward camera.<br>*idaikazhi / dark-storm; poigai-alvar* | (narration continues); rain muffled |
| S02-070 | 3 s | CU, 50mm, static, floor level | **He sleeps.** His head resting on his folded left arm, face toward camera; a thin sliver of blue lightning across his serene face (namam and neck marks readable in it); his half-closed eyes close fully, a faint smile.<br>*idaikazhi / dark-storm; poigai-alvar* | **narrator**: "There was room enough for one to lie." |

## Scene 3: The second arrives

6 shots, 26 s. Sound bed: two knocks, the door, rain loud outside.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S03-010 | 4 s | MS, 35mm, static (X) | **Bhoothathalvar knocks: 'Is there room for one more?'.** Bhoothathalvar, soaked to the skin, his saffron angavastram dark with rain, stands under the dripping eaves at frame left-centre facing screen right toward the shut door (frame right edge). He knocks twice on the heavy door frame; a lightning flash lights his broad, smiling face as he asks.<br>*ashrama-exterior / night-storm; bhoothathalvar* | **bhoothathalvar** (on screen, lip sync): "Is there room for one more?" |
| S03-020 | 4 s | WS, 24mm, static (P, seated height) | **Poigai wakes and sits up.** Start: Poigai lying on his left side, arm under his head, head at frame right. At the knock his eyes open; in one smooth, unhurried movement he sits up in the inner-door half of the passage, drawing the pink angavastram onto his left shoulder, and turns toward the front door. End: seated in profile facing screen left, knees drawn up.<br>*idaikazhi / dark-storm; poigai-alvar* | second knock; cloth rustle |
| S03-030 | 3 s | MS, 35mm, static (D) | **Bhoothathalvar ducks in.** The front door (frame left, background) swings open on blue storm light; Bhoothathalvar ducks in under the low lintel, stooping beneath the rafters, and comes toward camera moving screen right, smiling, water dripping from his beard. Poigai is off frame right.<br>*idaikazhi / dark-storm; bhoothathalvar* | **poigai-alvar** (off screen): "Come, come in." |
| S03-040 | 7 s | MCU, 50mm, static (S, seated eye level) | **'One to sleep, two to sit, three to stand'.** Seated in the inner-door half, Poigai looks up screen left at the stooping newcomer, his face turned three-quarter toward camera, a faint gentle smile; with an open palm he gestures to the floor in front of him. A lightning sliver keys his face from frame left.<br>*idaikazhi / dark-storm; poigai-alvar* | **poigai-alvar** (on screen, lip sync): "This place is only enough for one to sleep, two to sit, and three to stand. Let us sit." |
| S03-050 | 4 s | MWS profile two-shot, 35mm, static (P) | **The two sit facing each other.** Bhoothathalvar lowers himself to sit in the front-door half, facing Poigai. End: the two sit facing each other along the passage, Bhoothathalvar at frame left facing right, Poigai at frame right facing left, knees drawn up and almost touching in the middle, the passage full; the unlit niche in the wall behind them, above and between their heads. Rain loud outside.<br>*idaikazhi / dark-storm; bhoothathalvar, poigai-alvar* | rain loud outside |
| S03-060 | 4 s | MCU profile two-shot, 50mm, static (P) | **They talk softly in the dark.** Leaning in a little toward each other, the two talk softly and smile: two strangers, one devotion. There are no scripted words and their mouths move gently, so no lip sync is needed. A lightning flicker edges both profiles.<br>*idaikazhi / dark-storm; bhoothathalvar, poigai-alvar* | their soft, indistinct talk under the rain (no lip sync) |

## Scene 4: The third arrives

6 shots, 25 s. Sound bed: wind gust at the door, rain, thunder.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S04-010 | 4 s | MS, 35mm, static (X, same frame as S03-010) | **Peyalvar at the door: 'Shelter, for one more?'.** Peyalvar steps into frame from the left under the dripping eaves and stops at the shut door (frame right), facing screen right: long wavy hair wild and dripping, crimson angavastram whipping in the wind, wide eyes bright. A lightning flash lights his face as he calls out.<br>*ashrama-exterior / night-storm; peyalvar* | **peyalvar** (on screen, lip sync): "Shelter, for one more?" |
| S04-020 | 5 s | MCU, 50mm, static (S, seated eye level) | **Bhoothathalvar smiles at Poigai and welcomes him.** Start: seated in profile facing screen right, Bhoothathalvar smiles broadly at Poigai (off frame right). He turns his head toward the front door (screen left), his face three-quarter to camera, and calls out warmly. End: looking screen left, smiling.<br>*idaikazhi / dark-storm; bhoothathalvar* | **bhoothathalvar** (on screen, lip sync): "Come in. Two may sit... and three may stand." |
| S04-030 | 3 s | MCU, 50mm, static (S, seated eye level) | **'Then let us stand.'.** Seated facing screen left, his face three-quarter to camera, Poigai smiles faintly and speaks, his weight already shifting to rise.<br>*idaikazhi / dark-storm; poigai-alvar* | **poigai-alvar** (on screen, lip sync): "Then let us stand." |
| S04-040 | 4 s | WS, 24mm, static (P rising to M height) | **The two rise to make room.** Start: the profile two-shot, seated facing each other. They rise together, heads just under the rafters. Poigai steps toward the inner-door side (frame right) and Bhoothathalvar back against the niche wall in the middle, leaving room by the front door (frame left). End: two standing, turned toward the middle of the passage.<br>*idaikazhi / dark-storm; bhoothathalvar, poigai-alvar* | cloth, breath |
| S04-050 | 5 s | WS, 24mm, static (M at head height) | **Peyalvar ducks in; the three draw into a small circle.** The front door at frame left opens on blue storm light; Peyalvar ducks in and the door closes behind him. The three draw together into a small, tight circle in the middle of the passage, facing one another. End (the circle): Peyalvar at frame left and Poigai at frame right, each turned three-quarter toward the centre; Bhoothathalvar at the back against the niche wall, facing camera; shoulders almost touching, heads just under the rafters, the centre of the ring empty and dark.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | door, wind gust, door shut |
| S04-060 | 4 s | MS three-shot (chest up), 35mm, static (M at head height) | **The three stood, in a space made for one.** The three stand huddled in their small circle, faces lit only by flickers of lightning from frame left; they look at one another across the ring with quiet smiles.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "And so the three stood, in a space made for one." |

## Scene 5: The fourth (felt, not seen)

6 shots, 25 s. Sound bed: the storm peaks, then hushes under a warm tone as the centre glows.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S05-010 | 4 s | WS, 24mm, static (M at head height) | **Something presses them outward.** The storm rages; lightning flickers through the front-door gaps. Slowly the three are pressed outward, as if someone has stepped into the very middle of their circle: Peyalvar's shoulder meets the front door, Poigai's the inner door, Bhoothathalvar's back the niche wall. They exchange puzzled looks across the ring. The centre stays empty: no figure, no shape.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | storm peaks |
| S05-020 | 4 s | Top-down, 24mm, static (T) | **From above: the empty centre.** Straight down through the roof: the three heads and shoulders (Poigai's topknot, Bhoothathalvar's bun, Peyalvar's wild loose hair) around the centre of the tiny passage. Start: shoulders almost touching. The ring is slowly forced wider until their backs meet the walls and doors. End: the centre is an empty patch of dark floor. No one has entered.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | storm muffled from above; a low pressure tone |
| S05-030 | 4 s | MS three-shot (chest up), 35mm, very slow push-in (M at head height) | **A warmth radiates from the centre of their circle.** Start: dark, cold blue. A soft, formless golden warmth begins to radiate from the very centre of the circle, at chest height, with no visible source: no figure, no silhouette, no face, no hands. It lights the three faces warmly from inside the ring while blue lightning still rims them from frame left. End: faces gently gold, wondering.<br>*idaikazhi / dark-storm -> presence; peyalvar, bhoothathalvar, poigai-alvar* | storm hushes; warm tone rises |
| S05-040 | 4 s | MCU over-the-shoulder, 50mm, static (O, tight: past Poigai's shoulder across the centre) | **'There is a fourth among us...'.** Past Poigai's soft pink shoulder (frame right foreground), Peyalvar across the ring faces screen right, his face lit gold from the centre below; his wide eyes drop to the centre, then lift to Poigai as he whispers. Bhoothathalvar kept out of frame.<br>*idaikazhi / presence; peyalvar, poigai-alvar* | **peyalvar** (on screen, lip sync): "(whispering) There is a fourth among us..." |
| S05-050 | 4 s | MCU over-the-shoulder, 50mm, static (O, tight: past Peyalvar's shoulder across the centre) | **'Who else could fill a space with such nearness?'.** Past Peyalvar's soft crimson shoulder and loose hair (frame left foreground), Poigai across the ring faces screen left, the golden warmth on his face from the centre below; his eyes soften with dawning certainty as he answers softly. Bhoothathalvar kept out of frame.<br>*idaikazhi / presence; poigai-alvar, peyalvar* | **poigai-alvar** (on screen, lip sync): "(softly) Who else could fill a space with such nearness?" |
| S05-060 | 5 s | MS three-shot (waist up), 35mm, very slow push-in (M at head height) | **They know who it is.** Around the formless glow in the centre, the three join their hands in anjali one after another (Poigai, then Bhoothathalvar, then Peyalvar), hands just below the chest marks, eyes shining with recognition. The centre stays light only: no figure.<br>*idaikazhi / presence; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "In the darkness, they felt a fourth presence among them, and a warmth that radiated from their midst. And they knew who it was." |

## Scene 6: The lamp of the world (V1)

8 shots, 32.2 s; V1 span S06-010 to S06-060 = 22.2 s, then 10 s of narration. Sound bed: V1 recording (v1-take1.m4a) in full, English subtitles; storm far away.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S06-010 | 3.5 s | MCU, 50mm, static (C on Poigai) | **Poigai closes his eyes and begins V1.** From the centre of the ring: Poigai, hands in anjali, faces the warmth (just off lens). In the brief silence at the head of the recording he closes his eyes, a faint smile, and begins to recite. No figure anywhere in frame.<br>*idaikazhi / presence; poigai-alvar* | **V1 head silence + L1 first half** [0–3.5 s] (poigai-alvar, on screen, lip sync): *vaiyam thagaLiyA* + subtitle |
| S06-020 | 3.1 s | EWS, 24mm, slow push-in | **Vision: the earth becomes the lamp-bowl, the ocean its ghee.** In deep indigo space the earth shapes itself into a vast round clay lamp-bowl, its rim formed of mountains and coastlines; the oceans pour into it as shimmering golden ghee. No people, no deity figure.<br>*vision-cosmic-lamp / cosmic; no characters* | **V1 L1 second half** [3.5–6.6 s] (poigai-alvar, V.O.): *vArkadalE neyyAga* + subtitle |
| S06-030 | 3.5 s | WS, 35mm, slow push-in toward the sun-flame | **Vision: the blazing sun becomes the flame.** The blazing sun settles at the lamp-bowl's spout and becomes its flame; its light radiates across the cosmos over soft star fields and nebula haze. End: the frame closes on the flame (match cut to S06-040). No people, no deity figure.<br>*vision-cosmic-lamp / cosmic; no characters* | **V1 L2 (with the thanichol seyya)** [6.6–10.1 s] (poigai-alvar, V.O.): *veyya kadhirOn viLakkAga - seyya* + subtitle |
| S06-040 | 3 s | CU insert, 85mm, static (from M, on the niche) | **The niche lamp kindles by itself.** Match cut from the sun-flame: the small clay lamp in the arched niche, its wick dry. As the verse rises, a tiny amber flame catches on the wick by itself, drawing on the golden radiance among them (glowing in from frame left), and steadies. No flint, no hand, no figure. The saints' shoulders are kept out of frame.<br>*idaikazhi / presence -> one-lamp; no characters* | **V1 L3 first half** [10.1–13.1 s] (poigai-alvar, V.O.): *sudarAzhiyAn adikkE* + subtitle<br>a tiny flame catching |
| S06-050 | 3.5 s | MCU, 50mm, static (C on Poigai) | **The garland of words laid at the Lord's feet.** Eyes closed, amber light from the niche lamp now on his face (frame left), Poigai reciting; his joined hands open a little and lower toward the centre of the ring, as if laying a garland at unseen feet. No feet or figure shown.<br>*idaikazhi / one-lamp; poigai-alvar* | **V1 L3 second half** [13.1–16.6 s] (poigai-alvar, on screen, lip sync): *sUttinEn solmAlai* + subtitle |
| S06-060 | 5.6 s | MS two-shot, 35mm, static (M at head height, framed on the left two-thirds; Poigai off frame right) | **The others watch the flame steady.** Peyalvar (frame left, three-quarter toward the centre) and Bhoothathalvar (back of the ring, frontal, the lit niche just to frame right of his head) watch the new flame, their faces warm amber. Through the last line and the silence after it, the flame steadies; Bhoothathalvar's eyes moisten, Peyalvar's are wide.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar* | **V1 L4 + tail silence (2.3 s)** [16.6–22.2 s] (poigai-alvar, V.O.): *idarAzhi nIngugavE enRu* + subtitle |
| S06-070 | 6 s | WS, 24mm, very slow push-in (M at head height) | **A real, warm light glows between the three.** The niche lamp and the warmth in the centre of the ring together fill the passage with warm amber light; shadows retreat into the corners and rafters; the three stand close in their circle, faces glowing.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "With the world as the bowl, the ocean as the ghee, and the sun as the flame, Poigai Alvar lit the first lamp: the first verse of the Mudhal Thiruvandhathi." |
| S06-080 | 4 s | CU insert, 85mm, very slow push-in (from M, on the niche) | **The first lamp burns steady.** The lamp in the niche burns steady and bright, its light warming the arch and the ochre wall around it. The saints are kept out of frame. Narration continues from S06-070.<br>*idaikazhi / one-lamp; no characters* | (narration continues) |

## Scene 7: The lamp of love (V2)

7 shots, 30.9 s; V2 span S07-010 to S07-050 = 20.9 s, then 10 s of narration. Sound bed: V2 recording (V2-take1.m4a) in full, English subtitles; storm almost gone.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S07-010 | 6.1 s | MCU, 50mm, static (C on Bhoothathalvar) | **Bhoothathalvar joins his hands and begins V2.** From the centre of the ring: Bhoothathalvar against the niche wall, the lit niche just to frame right of his head. In the silence at the head of the recording he presses his hands together at his heart in anjali, just below the chest mark, and closes his eyes in bliss with a radiant smile; then he begins to recite.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2 head silence (1.1 s) + L1** [0–6.1 s] (bhoothathalvar, on screen, lip sync): *anbE thagaLiyA ArvamE neyyAga* + subtitle |
| S07-020 | 3.2 s | CU, 85mm, static (C) | **A glow kindles at his heart.** His joined hands at his heart; a soft rose-gold glow kindles behind them and shines through his fingers. The neck marks and the chest mark above his hands stay visible.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2 L2 (without the thanichol)** [6.1–9.3 s] (bhoothathalvar, V.O.): *inburugu sindhai iduthiriyA* + subtitle |
| S07-030 | 4.5 s | CU, 85mm, slow push-in | **Vision: the lamp of love forms and kindles.** Start: in warm darkness a small lamp of light: a bowl of rose-gold light (love), golden ghee welling into it (longing), a soft wick of light melting and glowing (a mind melting in joy). The wick kindles into a bright, steady white-gold flame whose light blooms outward. End: the flame burning. No people, no figure.<br>*vision-heart-lamp / no lighting state yet; no characters* | **V2 L2 thanichol + L3 first part** [9.3–13.8 s] (bhoothathalvar, V.O.): *nanburugi gnAnach chudar viLakkERRinEn* + subtitle |
| S07-040 | 3.2 s | MCU, 50mm, very slow push-in (C on Bhoothathalvar) | **He sings to Narayana.** Eyes closed, a tear of joy on his cheek, a radiant smile, hands still in anjali; the rose-gold glow at his heart, the niche lamp and the warmth of the centre together on his face as he sings.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2 L3 end + L4 first part** [13.8–17 s] (bhoothathalvar, on screen, lip sync): *nAraNaRku / gnAnath thamizh* + subtitle |
| S07-050 | 3.9 s | CU insert, 85mm, static (from M, on the niche) | **The second glow joins the first lamp.** The lit lamp in the niche: a ribbon of rose-gold light flows in from frame left (from Bhoothathalvar's heart) and joins the flame. Through the last words and the silence after them, the flame grows taller, golden and steady. The saints are kept out of frame.<br>*idaikazhi / one-lamp; no characters* | **V2 L4 end + tail silence (2.3 s)** [17–20.9 s] (bhoothathalvar, V.O.): *purindha nAn* + subtitle |
| S07-060 | 4 s | MCU, 50mm, static (C on Peyalvar) | **Peyalvar watches the light grow.** From the centre of the ring: the growing golden light on Peyalvar's lean face; his large eyes shine, fixed on the centre just off lens.<br>*idaikazhi / one-lamp; peyalvar* | **narrator**: "With love as the bowl, longing as the ghee, and a melting heart as the wick, Bhoothathalvar lit the second lamp: the first verse of the Irandam Thiruvandhathi." |
| S07-070 | 6 s | WS, 24mm, static (M at head height) | **The passage glows golden and steady.** The whole tiny passage glows golden and steady around the three in their circle, all in anjali; rafters, ochre walls and the lime-washed band are clearly lit for the first time; the blue slivers around the front door fade. The centre of the ring glows, still formless. Narration continues from S07-060.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar, poigai-alvar* | (narration continues) |

## Scene 8: The vision (V3)

12 shots, 50.1 s; 15 s before the verse, V3 span S08-050 to S08-110 = 27.1 s, then 8 s of narration. Sound bed: V3 recording (V3-take1.m4a) in full, English subtitles; no storm.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S08-010 | 3 s | WS, 24mm, static (M at head height) | **The radiance in the centre swells.** In the light of the two lamps, the radiance in the middle of the ring swells, brighter and brighter, sun-like, flooding the three faces and the walls. It stays pure light: no figure, no shape.<br>*idaikazhi / one-lamp -> darshan; peyalvar, bhoothathalvar, poigai-alvar* | music swells |
| S08-020 | 3 s | CU, 85mm, static (C on Peyalvar) | **Peyalvar's eyes widen first.** From the centre of the ring, the radiance full on his face: Peyalvar's large eyes widen first, in awe, and lift just above the lens, as if something tall is taking form there. Lips parted, breath held.<br>*idaikazhi / darshan; peyalvar* | held breath |
| S08-030 | 5 s | MWS, 35mm, slow push-in (O-pey, tight: past Peyalvar's left shoulder) | **REVEAL: the radiance takes form.** Start: past Peyalvar's soft shoulder and loose hair (lower right foreground), the centre of the ring is a pillar of sun-like radiance; no figure. The radiance takes form. End: Perumal stands among them in the very centre of the circle, frontal to camera, from the knees up, serene and smiling. He has four arms: the chakra balanced on the tip of His raised index finger, the conch, the lower right hand in abhaya, the lower left on His hip. Periya Piratti glows on His right chest (viewer's left) and the Kaustubha at its centre, with a golden prabha behind Him. The low rafters above Him dissolve into light. The other two Alvars are kept out of frame.<br>*idaikazhi / darshan; perumal, peyalvar* | music swell; no voice |
| S08-040 | 4 s | WS, 24mm, static (O-pey, wide: past Peyalvar's left shoulder) | **All three see Him.** **[ALL FOUR]** Past Peyalvar's soft shoulder (lower right corner), the Lord stands full figure on a pink lotus in the centre of the ring, frontal. Bhoothathalvar (frame left, at the niche wall) and Poigai (frame right) flank Him. Both look up at His face, their eyes wide and their hands rising to anjali: all three see Him.<br>*idaikazhi / darshan; peyalvar, bhoothathalvar, poigai-alvar, perumal* | music; no voice |
| S08-050 | 3.4 s | MCU, 50mm, static (C on Peyalvar: the Lord's eyeline) | **Overcome, Peyalvar begins V3.** Looking up just above the lens at the Lord, tears welling, Peyalvar raises his left arm (screen right) toward Him in the head silence, palm open, then begins to sing. The raised arm stays clear of his face.<br>*idaikazhi / darshan; peyalvar* | **V3 head silence (1.3 s) + L1 first word** [0–3.4 s] (peyalvar, on screen, lip sync): *thirukkaNdEn* + subtitle |
| S08-060 | 3.6 s | CU, 85mm, static (clean frontal, on the O-pey axis) | **'I have seen the Lady': Periya Piratti on His chest.** Perumal's chest, frontal: on His right chest (viewer's left) the small dark Srivatsa mark and, just below it, Periya Piratti as a small glowing golden seated goddess on a lotus. The lotus-red Kaustubha glows at the centre on its golden chain, among the tulasi vanamala and golden necklaces. A slow breath of light.<br>*idaikazhi / darshan; perumal* | **V3 L1 rest** [3.4–7 s] (peyalvar, V.O.): *pon mEni kaNdEn thigazhum* + subtitle |
| S08-070 | 3.4 s | CU, 85mm, static (clean frontal, on the O-pey axis, slightly low) | **'The beauty that shines like the sun': His face.** Perumal's face, frontal, in the golden prabha: long lotus eyes full of compassion looking down at His devotees, a gentle smile, the white Thenkalai namam with its red centre line, the tall golden kireetam; sun-like radiance blooms softly around Him.<br>*idaikazhi / darshan; perumal* | **V3 L2 first part** [7–10.4 s] (peyalvar, V.O.): *arukkan aNi niRamum kaNdEn* + subtitle |
| S08-080 | 4.2 s | CU, 85mm, static (clean frontal) | **'The golden discus': Sudarshana on His fingertip.** His upper right hand raised: the golden Sudarshana chakra, wreathed in small flames, balanced on the tip of His index finger alone, the other fingers softly curled; the discus turns slowly.<br>*idaikazhi / darshan; perumal* | **V3 L2 thanichol + L3 first half** [10.4–14.6 s] (peyalvar, V.O.): *serukkiLarum ponnAzhi kaNdEn* + subtitle |
| S08-090 | 3.4 s | CU, 85mm, static (clean frontal) | **'The spiral conch in His hand'.** His upper left hand holding the white right-turning Panchajanya conch, glowing softly in the radiance.<br>*idaikazhi / darshan; perumal* | **V3 L3 second half** [14.6–18 s] (peyalvar, V.O.): *puri sangam kaikkaNdEn* + subtitle |
| S08-100 | 5.3 s | MCU, 50mm, very slow push-in (C on Peyalvar: the Lord's eyeline) | **'...in my ocean-hued Lord, today'.** Start: Peyalvar, tears streaming, face shining gold, left arm still raised toward the Lord, sings the last line in rapture, eyes just above the lens. End: in the silence after the last word he lowers the hand to join the other in anjali, hands below the chest mark.<br>*idaikazhi / darshan; peyalvar* | **V3 L4 + first 1.3 s of tail silence** [18–23.3 s] (peyalvar, on screen, lip sync): *ennAzhi vaNNan pAl inRu* + subtitle |
| S08-110 | 3.8 s | MS (knees up), 35mm, static (clean frontal, slightly low) | **The Lord blesses, in silence.** In the silence after the verse, Perumal, frontal on His lotus in the radiance at the centre of the ring, serene, raises His lower right hand in abhaya, blessing; the vanamala and golden-yellow pitambara gleam. The Alvars are kept out of frame.<br>*idaikazhi / darshan; perumal* | **V3 tail silence (rest of the recording)** [23.3–27.1 s] (peyalvar, V.O.): (silence) |
| S08-120 | 8 s | MCU (face to chest), 50mm, very slow push-in (clean frontal) | **The Lord with His divine consort.** Perumal frontal from the crown to mid-chest: His compassionate face and, on His right chest (viewer's left), Periya Piratti glowing below the Srivatsa, the Kaustubha at the centre; the radiance breathes softly around them. The Alvars are kept out of frame.<br>*idaikazhi / darshan; perumal* | **narrator**: "In that light, Peyalvar saw the Lord with His divine consort, and sang: I have seen the Lady; I have seen the golden form." |

## Scene 9: The first pasurams

4 shots, 18 s. Sound bed: birdsong at dawn, dripping eaves; music resolves.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S09-010 | 5 s | WS, 24mm, static (O-poi, wide: past Poigai's left shoulder) | **All three bow before the Lord.** **[ALL FOUR]** Past Poigai's soft pink-draped shoulder and topknot (lower right corner), the Lord stands frontal on a pink lotus in the centre of the ring, His lower right hand raised in blessing over them. Peyalvar (frame left) and Bhoothathalvar (frame right, at the niche wall) bow in anjali, and Poigai bows in the foreground; all are in His golden light.<br>*idaikazhi / darshan; peyalvar, bhoothathalvar, poigai-alvar, perumal* | **narrator**: "In that narrow passage, all three Alvars saw the Lord, and sang the first pasurams of the Nalayira Divya Prabandham." |
| S09-020 | 3 s | CU insert, 85mm, very slow push-in (from M, on the niche) | **The two lamps burn on.** The lamp in the niche burns tall and steady in the golden radiance; the light blooms until the frame turns white-gold (transition to S09-030). The saints and the Lord are kept out of frame. Narration continues from S09-010.<br>*idaikazhi / darshan; no characters* | (narration continues) |
| S09-030 | 6 s | WS, 24mm, slow pull-back from the threshold across the yard | **Out through the doorway into dawn.** Start: close on the shut front door, thin slivers of golden light glowing around its edges from within. The camera pulls back slowly past the wet thinnai and the tulasi madam: the storm has ended, puddles mirror a soft pink-gold dawn sky, steam rises from the thatch. End: the whole humble hut in its clearing. No people visible.<br>*ashrama-exterior / dawn-after-storm; no characters* | (narration ends); dawn birds, dripping eaves |
| S09-040 | 4 s | EWS, 18mm, slow crane up | **Dawn over the ashrama; title.** The camera rises over the clearing: first sun rays slant through the giant trees onto the lone hut; mist and steam drift. Title card fades in over the image: 'The Lamp at Thirukovalur'. No people.<br>*ashrama-exterior / dawn-after-storm; no characters* | TITLE: The Lamp at Thirukovalur; music resolves |
