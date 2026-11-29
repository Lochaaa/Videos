# Storyboard v1: The Lamp at Thirukovalur

Status: **draft for director review** (storyboard-dp, 2026-11-17). Source: `script.md` APPROVED v3. Shot data: `shots.yaml` (this page is generated from it). No keyframes or prompts yet; `style: null` on every shot.

## Summary

- **59 shots, 245 s (4:05) at 24 fps** (5,880 frames).
  - Fixed timing: Scenes 1–5 and 9, 33 shots, 139 s.
  - Verse scenes 6–8, 26 shots, **106 s of placeholders**, marked `TBD-audio (placeholder N)`. They are re-timed to the singer's recordings. (For reference only: the existing `audio/recordings/v1-take1.m4a` runs 22.2 s. The V1 window S06-030 to S06-070 is 20 s.)
- Narration plays **after** each verse, never over the singing. Each verse shot names the phrase it is meant to carry, so the editor can re-cut to the recording.

| Scene | Shots | Duration |
|---|---|---|
| 1 The storm | 4 | 20 s |
| 2 The first arrives | 7 | 25 s |
| 3 The second arrives | 6 | 26 s |
| 4 The third arrives | 6 | 25 s |
| 5 The fourth | 6 | 25 s |
| 6 The lamp of the world (V1) | 9 | TBD (35 s) |
| 7 The lamp of love (V2) | 8 | TBD (35 s) |
| 8 The vision (V3) | 9 | TBD (36 s) |
| 9 The first pasurams | 4 | 18 s |

**Shots per location:**
- idaikazhi: 44 shots.
  - dark-storm 16, presence 4, one-lamp 11, darshan 10.
  - Transitions 3: dark-storm to presence, presence to one-lamp, one-lamp to darshan.
- ashrama-exterior: 7 shots (night-storm 5, dawn-after-storm 2).
- thirukovalur-storm: 4 shots (night-storm).
- vision-cosmic-lamp: 2 shots (cosmic).
- vision-heart-lamp: 2 shots. This is a **proposed id with no gita yet**.

**Shots per character:**

| Character | Shots | Screen time |
|---|---|---|
| poigai-alvar | 27 | 111 s |
| bhoothathalvar | 19 | 82 s |
| peyalvar | 16 | 69 s |
| perumal | 7 | 28 s; Scene 8 and S09-020 only |

Hand-only inserts are counted as appearances.

**Characters per shot:**

| Characters in frame | Shots |
|---|---|
| 0 | 13 |
| 1 | 33 |
| 2 | 4 |
| 3 | 8 |
| 4 | 1 |

**Lip-sync shots: 13.**
- Dialogue, 7: S03-010, S03-040, S04-010, S04-020, S04-030, S05-040, S05-050.
- Sung verse, 6: S06-030, S06-060, S07-010, S07-050, S08-030, S08-080.

## Blocking and camera (see the comment block at the top of `shots.yaml`)

- **Standing order, frame left to right (front door to inner door): Peyalvar | Bhoothathalvar | Poigai.** This is the order they arrived in. Peyalvar is nearest the front door, so in Scene 8 he looks "past the others" to the darshan end at frame right. Poigai stands beside the niche lamp.
- **Lying:** Poigai lies with his head at the inner-door end and his feet toward the front door, never toward the Lord's end.
- **Seated:** Bhoothathalvar and Poigai sit side by side with their backs to the niche wall, facing camera, knees drawn up and touching.
- **Camera setups:**
  - M (master).
  - D (diagonal from the inner-door end, for entrances and the final bow).
  - S (singles).
  - A (axial POV toward the inner door). Used **only** for Perumal, who is always frontal so Periya Piratti on his right chest (viewer's left) is never turned away.
  - X (exterior door).
- **Screen direction:**
  - Exterior travel is always left to right.
  - Every arrival enters from frame left.
  - Single shots keep the master's eyelines: toward the door is screen left, toward the darshan end is screen right.
- **Perumal before Scene 8:** only a formless golden warmth in the middle of the passage, in front of Bhoothathalvar at chest height. Never a figure, silhouette, face, hand or halo shape.
- **Scene 8 cutaways:** after the reveal, the close-ups of Perumal follow V3 phrase by phrase:
  - *thiru* (the Lady on His chest)
  - *pon mEni* (the golden form)
  - *arukkan aNi niRam* (His face)
  - *ponnAzhi* (the discus)
  - *puri sangam* (the conch)

## Risks

1. **S09-020 is the only four-character shot** (three Alvars plus Perumal in full) and the hardest frame in the film. It runs 4 s, static and wide. Fallback: drop it and cut S09-010 to S08-090.
2. **Three-character shots (8):** S04-050, S04-060, S05-010, S05-030, S05-060, S06-080, S07-080, S09-010.
   - All are static or near-static.
   - All use the one fixed standing order.
   - S04-050 also includes an entrance.
   - S04-060 and S05-010 are lit only by lightning, which makes them the hardest of these for consistency.
3. **Two-character shots (4):** S03-050, S03-060, S04-040, S06-070.
4. **Darkness (16 dark-storm interior shots):** keyframes should freeze a lightning-lit moment so faces and namams can be judged; the video can then go darker. Watch for models brightening the set, or losing the faces altogether.
5. **The presence must stay formless** (S05-030 to S06-020). Image models tend to add a glowing figure or silhouette, so every prompt needs an explicit AVOID list.
6. **Moments where the tiruman is hidden or at risk:**
   - S02-010/020: the angavastram is worn as a hood. It must sit back off the forehead.
   - S02-060/070: lying on his back. The back marks are hidden (acceptable) and the belly marks are foreshortened.
   - S03-050/060, S04-020/030: seated with knees drawn up, so the belly marks (8–10) are hidden.
   - Every anjali shot (S05-060, S07-010/020/050, S08-080, S09-010/020): the hands can cover the chest mark (4). Keep the hands just below it, as in the scale test.
   - S06-010: only a slight turn to the niche. A fuller turn shows the back-of-neck mark (11), which must then be correct.
   - S08-030/080: Peyalvar's raised left arm rotates the left upper-arm mark (3).
7. **Perumal detail:**
   - S08-020 (full figure, every attribute at once) is the hardest Perumal frame.
   - The close-ups S08-040 to S08-070 check one attribute each:
     - Thayar on the viewer's left
     - the Srivatsa
     - the Kaustubha as a lotus-red ruby
     - the chakra on the index finger only
     - the conch
8. **S08-020 needs both a start and an end keyframe:** it opens on empty radiance and ends on the revealed Lord. It needs a model that accepts start and end frames.
9. **Missing assets:**
   - The `vision-heart-lamp` location has no gita (S07-030/040).
   - The idaikazhi has no "two-lamps" lighting state; S07-060 to S07-080 use one-lamp, brighter.
   - There is no set reference yet for the end-on view of the inner-door wall (setup A) or the diagonal view (setup D).
10. **Lip sync on chant:** sync_so may handle adhyapakam singing worse than speech. To limit the exposure, about two thirds of every verse plays over vision shots, reactions or inserts.
11. **Low ceiling:** in standing shots, Peyalvar (the tallest) must not clip or touch the rafters.
12. **Timing:** Scene 3 runs 1 s over its script slot, and the film runs 4:05 overall.

## Staging choices for the director to confirm

1. **Standing order Peyalvar | Bhoothathalvar | Poigai** (frame left to right). This reverses the order in the earlier scale and consistency tests, which had Poigai at frame left.
2. **Lying and sitting:**
   - Poigai lies with his head toward the inner door (his feet never point at the darshan end).
   - The two sit side by side facing camera, knees touching. This follows the script's "side by side", and reads "knee to knee" as knees touching side by side rather than sitting face to face.
3. **The lamp lights itself.**
   - The presence's warmth gathers into the wick, with no flint (S06-020), following "he lit a lamp through a verse".
   - Poigai puts the lit lamp back in the niche (S06-090), so all hands are free for anjali.
   - Bhoothathalvar's heart-glow then flows into that same lamp (S07-060).
4. **Perumal:**
   - He is seen only in frontal POV frames from Peyalvar's place.
   - The verse drives a phrase-by-phrase sequence of close-ups.
   - The four-character tableau is a single 4 s shot (S09-020), with a fallback.
5. **Scene 7 vision and Scene 9 ending:**
   - Scene 7's heart-lamp vision is two abstract inserts, which need a new `vision-heart-lamp` location.
   - Scene 9's "pull back out through the doorway" is a cut to the exterior: the shut door's edges glow gold at dawn, matching the blue lightning slivers around the same door in Scene 2. This replaces one continuous move through the door.


## Scene 1: The storm

4 shots, fixed, 20 s. Sound bed: rain, wind, rolling thunder; music: low drone.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S01-010 | 6 s | EWS, 18mm, slow crane down over the forest canopy toward the gopuram | **Storm over Thirukovalur: the single gopuram above the forest.** Start: black storm clouds over a dense, ancient forest canopy. A lightning flash reveals the single tall gopuram rising above the trees, its stepped tiers lit cold blue-white, while sheets of rain sweep across. End: the gopuram centred, trees thrashing, rain. No people.<br>*thirukovalur-storm / night-storm; no characters* | **narrator**: "It was a dark and stormy night in Thirukovalur." |
| S01-020 | 5 s | WS, 24mm, slow pan right | **Rain lashes the tiny temple town.** Slanting sheets of rain over coconut and palmyra palms and a handful of small thatched huts near the temple; branches whip in the wind. The pan carries us screen right, toward the forest where the ashrama stands. No people.<br>*thirukovalur-storm / night-storm; no characters* | rain, wind |
| S01-030 | 5 s | WS, 35mm, slow push-in toward the front door | **The ashrama stands alone in its clearing, without a lamp.** The humble mud-and-thatch hut alone in its forest clearing; rain pours off the thatch eaves; the tulasi madam stands in the swept yard. A lightning flash shows the shut front door: no lamp burns anywhere. No people.<br>*ashrama-exterior / night-storm; no characters* | **narrator**: "In the ashrama of Mrugandu Maharishi, every lamp had gone out." |
| S01-040 | 4 s | CU, 85mm, static (setup S, on the niche) | **Inside, the niche lamp has gone out.** The small unlit clay lamp in the arched wall niche, barely visible in the dark. A last thin thread of smoke curls up from its blackened wick; a sliver of blue lightning from the front-door gaps (frame left) catches the clay rim and the smoke. Narration continues from S01-030.<br>*idaikazhi / dark-storm; no characters* | (narration continues); a hiss of wind at the door |

## Scene 2: The first arrives

7 shots, fixed, 25 s. Sound bed: rain, footsteps in mud, the door creak; inside, rain muffled.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S02-010 | 4 s | WS, 24mm, slow truck right alongside him | **Poigai Alvar walks alone through the storm.** On the narrow muddy forest path, Poigai walks screen left to right through driving rain, calm and upright, the lotus-pink angavastram drawn over his topknot like a hood but pushed back off his forehead so the namam stays clear. Steady, unhurried steps.<br>*thirukovalur-storm / night-storm; poigai-alvar* | **narrator**: "First came Poigai Alvar, looking for shelter from the storm." |
| S02-020 | 3 s | MCU, 50mm, static | **Lightning shows him the way.** Start: walking, head slightly bowed against the rain. A lightning flash lights his calm face cold blue-white (forehead namam and neck marks clear); he lifts his eyes and looks screen right. End: gaze held screen right, rain streaming down his face.<br>*thirukovalur-storm / night-storm; poigai-alvar* | thunder crack |
| S02-030 | 3 s | WS POV, 35mm, static, through dark tree trunks | **His POV: a lone hut in the clearing.** Through rain and black trunks, a lightning flash reveals the lone thatched hut in its clearing, right of centre. Darkness returns. No people.<br>*ashrama-exterior / night-storm; no characters* | thunder |
| S02-040 | 4 s | WS, 24mm, static with a slight follow pan right | **He crosses the clearing to the door.** Poigai crosses the swept yard screen left to right with steady, unhurried steps, past the tulasi madam, toward the low front door under the dripping eaves at frame right. End: he stoops under the eaves at the door.<br>*ashrama-exterior / night-storm; poigai-alvar* | rain off the thatch |
| S02-050 | 4 s | WS, 24mm, static (setup M) | **He steps into the dark idaikazhi.** Start: the front door at frame left opens a crack of cold blue storm light and Poigai ducks in under the low lintel. He closes the door behind him and shakes the rain from the pink angavastram. End: standing at the front-door end, the cloth in both hands, a blue sliver across his face and chest.<br>*idaikazhi / dark-storm; poigai-alvar* | **narrator**: "In the dark hut he found the idaikazhi and lay down to sleep." |
| S02-060 | 4 s | WS, 24mm, static (setup M lowered to about 60 cm) | **Room for one to lie: he lies down.** Start: kneeling, he spreads the angavastram on the beaten-earth floor. He lies down on his back along the passage, head at the inner-door end (frame right), feet toward the front door. End: lying still, arms at his sides, his body filling the passage from door to door.<br>*idaikazhi / dark-storm; poigai-alvar* | (narration continues); rain muffled |
| S02-070 | 3 s | CU, 50mm, static, high three-quarter angle over his face | **He sleeps.** Lying on his back, a thin sliver of blue lightning across his serene face (namam and neck marks readable in it); his half-closed eyes close fully, a faint smile.<br>*idaikazhi / dark-storm; poigai-alvar* | **narrator**: "There was room enough for one to lie." |

## Scene 3: The second arrives

6 shots, fixed, 26 s. Sound bed: two knocks, the door, rain loud outside.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S03-010 | 5 s | MS, 35mm, static (setup X) | **Bhoothathalvar knocks: 'Is there room for one more?'.** Bhoothathalvar, soaked to the skin, his saffron angavastram dark with rain, stands under the dripping eaves at frame left-centre facing screen right toward the shut door (frame right edge). He knocks twice on the heavy door frame; a lightning flash lights his broad, smiling face as he asks.<br>*ashrama-exterior / night-storm; bhoothathalvar* | **bhoothathalvar** (on screen, lip sync): "Is there room for one more?" |
| S03-020 | 4 s | WS, 24mm, static (setup M at seated height) | **Poigai wakes and sits up.** Start: Poigai lying along the passage, head at frame right. At the knock his eyes open; in one smooth, unhurried movement he sits up, drawing the pink angavastram from the floor onto his left shoulder, and turns his face toward the front door (screen left). End: seated in the right half of the passage, back to the niche wall, looking screen left.<br>*idaikazhi / dark-storm; poigai-alvar* | second knock; cloth rustle |
| S03-030 | 3 s | MS, 35mm, static (setup D) | **Bhoothathalvar ducks in.** The front door (frame left, background) swings open on blue storm light; Bhoothathalvar ducks in under the low lintel, stooping beneath the rafters, and comes toward camera moving screen right, smiling, water dripping from his beard. Poigai is off frame right.<br>*idaikazhi / dark-storm; bhoothathalvar* | **poigai-alvar** (off screen): "Come, come in." |
| S03-040 | 7 s | MCU, 50mm, static (setup S, seated eye level) | **'One to sleep, two to sit, three to stand'.** Seated with his back to the niche wall, Poigai looks up screen left at the stooping newcomer with a faint, gentle smile and, with an open palm, gestures to the floor beside him. A lightning sliver keys his face from frame left.<br>*idaikazhi / dark-storm; poigai-alvar* | **poigai-alvar** (on screen, lip sync): "This place is only enough for one to sleep, two to sit, and three to stand. Let us sit." |
| S03-050 | 4 s | MS two-shot, 35mm, static (setup M at seated height) | **The two sit side by side.** Bhoothathalvar lowers himself to sit screen left of Poigai, nearer the front door. End: both sit side by side, backs against the niche wall, facing camera, knees drawn up, knee touching knee, the passage full; the unlit lamp in the niche sits above and between their heads. Rain loud outside.<br>*idaikazhi / dark-storm; poigai-alvar, bhoothathalvar* | rain loud outside |
| S03-060 | 3 s | MCU two-shot, 50mm, static (setup M) | **A warm exchange of glances.** The two turn their heads to each other and share a warm, quiet smile: two strangers, one devotion. A lightning flicker lights both faces.<br>*idaikazhi / dark-storm; poigai-alvar, bhoothathalvar* | rain; a soft shared laugh (no line) |

## Scene 4: The third arrives

6 shots, fixed, 25 s. Sound bed: wind gust at the door, rain, thunder.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S04-010 | 4 s | MS, 35mm, static (setup X, same frame as S03-010) | **Peyalvar at the door: 'Shelter, for one more?'.** Peyalvar steps into frame from the left under the dripping eaves and stops at the shut door (frame right), facing screen right: long wavy hair wild and dripping, crimson angavastram whipping in the wind, wide eyes bright. A lightning flash lights his face as he calls out.<br>*ashrama-exterior / night-storm; peyalvar* | **peyalvar** (on screen, lip sync): "Shelter, for one more?" |
| S04-020 | 5 s | MCU, 50mm, static (setup S, seated eye level) | **Bhoothathalvar smiles at Poigai and welcomes him.** Start: seated, Bhoothathalvar glances screen right toward Poigai and smiles broadly. He turns his face screen left toward the front door and calls out warmly. End: looking screen left, smiling.<br>*idaikazhi / dark-storm; bhoothathalvar* | **bhoothathalvar** (on screen, lip sync): "Come in. Two may sit... and three may stand." |
| S04-030 | 3 s | MCU, 50mm, static (setup S, seated eye level) | **'Then let us stand.'.** Seated, Poigai looks screen left toward the door with a faint smile and speaks, his weight already shifting to rise.<br>*idaikazhi / dark-storm; poigai-alvar* | **poigai-alvar** (on screen, lip sync): "Then let us stand." |
| S04-040 | 4 s | WS, 24mm, static (setup M) | **The two rise to make room.** Start: the two seated side by side. They rise together, heads just under the rafters; Poigai moves to stand against the inner door (frame right), Bhoothathalvar to the centre. End: two standing, facing camera, the left third of the passage (front-door end) empty.<br>*idaikazhi / dark-storm; poigai-alvar, bhoothathalvar* | cloth, breath |
| S04-050 | 5 s | WS, 24mm, static (setup M) | **Peyalvar ducks in; three stand pressed together.** The front door at frame left opens on blue storm light; Peyalvar ducks in, the door closes behind him, and he squeezes into the last space. End: the three stand pressed shoulder to shoulder, door to door, left to right Peyalvar, Bhoothathalvar, Poigai, heads just under the rafters, no floor space left.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | door, wind gust, door shut |
| S04-060 | 4 s | MS three-shot (chest up), 35mm, static (setup M) | **The three stood, in a space made for one.** The three stand shoulder to shoulder facing camera, faces lit only by flickers of lightning from frame left; they look at one another with quiet smiles.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "And so the three stood, in a space made for one." |

## Scene 5: The fourth

6 shots, fixed, 25 s. Sound bed: storm peaks, then hushes under a warm tone as the presence glows.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S05-010 | 4 s | WS, 24mm, static (setup M) | **Something presses them closer.** The storm rages; lightning flickers through the front-door gaps. Slowly the three are pressed closer together, as if someone else stands among them: shoulders squeeze, Peyalvar's shoulder meets the front door, Poigai's the inner door. They exchange puzzled looks. Nothing visible enters.<br>*idaikazhi / dark-storm; peyalvar, bhoothathalvar, poigai-alvar* | storm peaks |
| S05-020 | 3 s | CU, 85mm, static (setup D, on the front door) | **No one has entered.** The shut front door's edge and latch: thin slivers of blue lightning around its frame, rain spattering at the threshold. The door does not move. The saints are kept out of frame.<br>*idaikazhi / dark-storm; no characters* | rain at the threshold |
| S05-030 | 4 s | MS three-shot (chest up), 35mm, very slow push-in (setup M) | **A warmth radiates from their midst.** Start: dark, cold blue. A soft, formless golden warmth begins to radiate from the middle of the passage, in front of Bhoothathalvar at chest height, with no visible source: no figure, no silhouette, no face, no hands. It lights the three faces warmly from the front and below while blue lightning still rims them from frame left. End: faces gently gold, wondering.<br>*idaikazhi / dark-storm -> presence; peyalvar, bhoothathalvar, poigai-alvar* | storm hushes; warm tone rises |
| S05-040 | 4 s | MCU, 50mm, static (setup S) | **'There is a fourth among us...'.** Peyalvar, the warm glow on his face from frame right and below, eyes wide, glances toward the middle of the passage (screen right) and whispers.<br>*idaikazhi / presence; peyalvar* | **peyalvar** (on screen, lip sync): "(whispering) There is a fourth among us..." |
| S05-050 | 4 s | MCU, 50mm, static (setup S) | **'Who else could fill a space with such nearness?'.** Poigai, the golden warmth on his face from frame left and below, looks toward the middle of the passage (screen left); his eyes soften with dawning certainty as he speaks softly.<br>*idaikazhi / presence; poigai-alvar* | **poigai-alvar** (on screen, lip sync): "(softly) Who else could fill a space with such nearness?" |
| S05-060 | 6 s | MS three-shot (waist up), 35mm, very slow push-in (setup M) | **They know who it is.** In the golden warmth the three join their hands in anjali at their hearts one after another (Poigai, then Bhoothathalvar, then Peyalvar), hands just below the chest marks, eyes shining with recognition. The glow stays formless.<br>*idaikazhi / presence; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "In the darkness, they felt a fourth presence among them, and a warmth that radiated from their midst. And they knew who it was." |

## Scene 6: The lamp of the world (V1)

9 shots, TBD-audio, placeholder 35 s. Sound bed: V1 sung in full (adhyapakam), English subtitles; storm far away.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S06-010 | TBD (4 s) | MS, 35mm, static (setup S, niche at frame left) | **Poigai takes the lamp from the niche.** Start: Poigai standing in anjali in the golden warmth, the niche at frame left beside his right shoulder. He turns only slightly toward it (no full back view), reaches in with both hands and lifts out the small unlit clay lamp (agal vilakku). End: facing camera, the lamp cupped in both hands at heart height. Bhoothathalvar kept out of frame.<br>*idaikazhi / presence; poigai-alvar* | warm tone |
| S06-020 | TBD (4 s) | CU insert, 85mm, static | **The flame catches.** The clay lamp in Poigai's cupped hands at his chest (his chest mark and malas soft behind). The formless golden warmth gathers toward the dry wick and a tiny amber flame catches by itself and steadies. No flint, no other hand, no figure.<br>*idaikazhi / presence -> one-lamp; poigai-alvar* | tiny flame catching |
| S06-030 | TBD (4 s) | MCU, 50mm, static (setup S) | **He closes his eyes and begins V1.** The lamp at his chest lights his face warm amber from below; deep shadows around. Poigai closes his eyes, a faint smile, and begins to recite.<br>*idaikazhi / one-lamp; poigai-alvar* | **V1** (poigai-alvar, on screen, lip sync): *vaiyam thagaLiyA* + subtitle |
| S06-040 | TBD (4 s) | EWS, 24mm, slow push-in | **Vision: the earth becomes the lamp-bowl, the ocean its ghee.** In deep indigo space the earth shapes itself into a vast round clay lamp-bowl, its rim formed of mountains and coastlines; the oceans pour into it as shimmering golden ghee. No people, no deity figure.<br>*vision-cosmic-lamp / cosmic; no characters* | **V1** (poigai-alvar, V.O.): *vArkadalE neyyAga* + subtitle |
| S06-050 | TBD (4 s) | WS, 35mm, slow crane up | **Vision: the blazing sun becomes the flame.** The blazing sun settles at the lamp-bowl's spout and becomes its flame; its light radiates across the cosmos over soft star fields and nebula haze. No people, no deity figure.<br>*vision-cosmic-lamp / cosmic; no characters* | **V1** (poigai-alvar, V.O.): *veyya kadhirOn viLakkAga* + subtitle |
| S06-060 | TBD (4 s) | MCU, 50mm, static (setup S) | **The garland of words laid at the Lord's feet.** Eyes closed, Poigai gently extends the lamp forward and slightly down toward the middle of the passage, where the warmth was, as if laying an offering at unseen feet, reciting. No feet or figure shown.<br>*idaikazhi / one-lamp; poigai-alvar* | **V1** (poigai-alvar, on screen, lip sync): *seyya sudarAzhiyAn adikkE sUttinEn solmAlai* + subtitle |
| S06-070 | TBD (4 s) | MS two-shot, 35mm, static (setup M, Poigai off frame right) | **The others watch the flame steady.** Peyalvar (frame left) and Bhoothathalvar (frame right) watch the flame, faces lit warm amber from frame right; Bhoothathalvar's eyes moisten, Peyalvar's are wide.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar* | **V1** (poigai-alvar, V.O.): *idarAzhi nIngugavE enRu* + subtitle |
| S06-080 | TBD (4 s) | WS, 24mm, very slow push-in (setup M) | **A real, warm light glows between the three.** The tiny flame in Poigai's hands fills the passage with warm amber light; the shadows retreat into the corners and rafters; the three stand close, faces glowing.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "With the world as the bowl, the ocean as the ghee, and the sun as the flame, Poigai Alvar lit the first lamp: the first verse of the Mudhal Thiruvandhathi." |
| S06-090 | TBD (3 s) | MS, 35mm, static (setup S, niche at frame left) | **He returns the lit lamp to the niche.** Poigai sets the lit lamp back in the niche at shoulder height, between himself and Bhoothathalvar; its flame burns steady and lights the arch. End: his hands return to anjali, facing camera. Narration continues from S06-080.<br>*idaikazhi / one-lamp; poigai-alvar* | (narration continues) |

## Scene 7: The lamp of love (V2)

8 shots, TBD-audio, placeholder 35 s. Sound bed: V2 sung in full, English subtitles; storm almost gone.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S07-010 | TBD (5 s) | MCU, 50mm, static (setup S) | **Bhoothathalvar joins his hands and begins V2.** Warm amber from the niche lamp (frame right, behind his shoulder) rims his face. He presses his hands together at his heart in anjali, just below the chest mark, closes his eyes in bliss with a radiant smile, and begins to recite.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2** (bhoothathalvar, on screen, lip sync): *anbE thagaLiyA ArvamE neyyAga* + subtitle |
| S07-020 | TBD (4 s) | CU, 85mm, static | **A glow kindles at his heart.** His joined hands at his heart; a soft rose-gold glow kindles behind them and shines through his fingers. The neck marks and the chest mark above his hands stay visible.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2** (bhoothathalvar, V.O.): *inburugu sindhai iduthiriyA* + subtitle |
| S07-030 | TBD (4 s) | CU, 85mm, slow push-in | **Vision: the lamp of love forms.** In warm darkness a small lamp of light forms: a bowl of rose-gold light (love), golden ghee welling into it (longing), and a soft wick of light that melts and glows (a mind melting in joy). No people, no figure.<br>*vision-heart-lamp / no lighting state yet; no characters* | **V2** (bhoothathalvar, V.O.): *nanburugi* + subtitle |
| S07-040 | TBD (4 s) | CU, 85mm, static | **Vision: the lamp of knowledge kindles.** The wick kindles into a bright, steady white-gold flame; its light blooms outward and fills the frame. No people, no figure.<br>*vision-heart-lamp / no lighting state yet; no characters* | **V2** (bhoothathalvar, V.O.): *gnAnach chudar viLakkERRinEn* + subtitle |
| S07-050 | TBD (4 s) | MCU, 50mm, very slow push-in (setup S) | **He sings to Narayana.** Eyes closed, a tear of joy on his cheek, a radiant smile, hands still in anjali; the rose-gold glow at his heart and the amber lamp light together on his face.<br>*idaikazhi / one-lamp; bhoothathalvar* | **V2** (bhoothathalvar, on screen, lip sync): *nAraNaRku* + subtitle |
| S07-060 | TBD (4 s) | CU insert, 85mm, static (the niche) | **The second glow joins the first lamp.** The lit lamp in the niche: a ribbon of rose-gold light flows in from frame left (from Bhoothathalvar's heart) and joins the flame, which grows taller, golden and steady. The saints' shoulders are kept out of frame.<br>*idaikazhi / one-lamp; no characters* | **V2** (bhoothathalvar, V.O.): *gnAnath thamizh purindha nAn* + subtitle |
| S07-070 | TBD (4 s) | MCU, 50mm, static (setup S) | **Peyalvar watches the light grow.** The growing golden light falls on Peyalvar's lean face from frame right; his large eyes widen further, drawn past the others toward the inner-door end (screen right). The verse has ended.<br>*idaikazhi / one-lamp; peyalvar* | silence after the verse; flame |
| S07-080 | TBD (6 s) | WS, 24mm, static (setup M) | **The passage glows golden and steady.** The whole tiny passage glows golden and steady around the three standing saints in anjali; rafters, ochre walls and the lime-washed band are clearly lit for the first time; the blue slivers around the front door fade.<br>*idaikazhi / one-lamp; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "With love as the bowl, longing as the ghee, and a melting heart as the wick, Bhoothathalvar lit the second lamp: the first verse of the Irandam Thiruvandhathi." |

## Scene 8: The vision (V3)

9 shots, TBD-audio, placeholder 36 s. Sound bed: V3 sung in full, English subtitles; no storm.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S08-010 | TBD (4 s) | CU, 85mm, static (setup S) | **Peyalvar's eyes widen; he looks past the others.** A stronger, sun-like golden radiance rises from frame right (the inner-door end) across his face; Peyalvar's large eyes widen in awe and he looks past the others, screen right, into the glow. Lips parted, breath held.<br>*idaikazhi / one-lamp -> darshan; peyalvar* | music swells |
| S08-020 | TBD (6 s) | WS, 35mm, slow push-in (setup A, Peyalvar's POV) | **REVEAL: Perumal in the radiance.** Start: the inner-door end seen straight on, the plain wooden inner door blazing with sun-like golden light, then dissolving with the end wall and rafters into boundless radiance; no figure. End: Perumal stands revealed in the radiance on a pink lotus, full figure, frontal, serene: four arms (chakra on the raised index finger, conch, abhaya, hand on hip), Periya Piratti on his right chest, the Kaustubha glowing, a golden prabha. The ochre side walls frame the edges.<br>*idaikazhi / darshan; perumal* | music swell; no voice |
| S08-030 | TBD (4 s) | MCU, 50mm, static (setup S) | **Overcome, Peyalvar begins V3.** Bathed in gold from frame right, tears welling, Peyalvar raises his left arm (the screen-right arm) toward the Lord, palm open, and begins to sing. The raised arm stays clear of his face.<br>*idaikazhi / darshan; peyalvar* | **V3** (peyalvar, on screen, lip sync): *thirukkaNdEn* + subtitle |
| S08-040 | TBD (4 s) | CU, 85mm, static (setup A) | **'I have seen the Lady': Periya Piratti on His chest.** Perumal's chest, frontal: on his right chest (viewer's left) the small dark Srivatsa mark and, just below it, Periya Piratti as a small glowing golden seated goddess on a lotus; the lotus-red Kaustubha glowing at the centre on its golden chain; tulasi vanamala and golden necklaces. A slow breath of light.<br>*idaikazhi / darshan; perumal* | **V3** (peyalvar, V.O.): *pon mEni kaNdEn* + subtitle |
| S08-050 | TBD (3 s) | CU, 85mm, static (setup A) | **'The beauty that shines like the sun': His face.** Perumal's face, frontal, in the golden prabha: long lotus eyes full of compassion, a gentle smile, the white Thenkalai namam with its red centre line, the tall golden kireetam; sun-like radiance blooms softly around him.<br>*idaikazhi / darshan; perumal* | **V3** (peyalvar, V.O.): *thigazhum arukkan aNi niRamum kaNdEn* + subtitle |
| S08-060 | TBD (3 s) | CU, 85mm, static (setup A) | **'The golden discus': Sudarshana on His fingertip.** His upper right hand raised: the golden Sudarshana chakra, wreathed in small flames, balanced on the tip of his index finger alone, the other fingers softly curled; the discus turns slowly.<br>*idaikazhi / darshan; perumal* | **V3** (peyalvar, V.O.): *serukkiLarum ponnAzhi kaNdEn* + subtitle |
| S08-070 | TBD (3 s) | CU, 85mm, static (setup A) | **'The spiral conch in His hand'.** His upper left hand holding the white right-turning Panchajanya conch, glowing softly in the radiance.<br>*idaikazhi / darshan; perumal* | **V3** (peyalvar, V.O.): *puri sangam kaikkaNdEn* + subtitle |
| S08-080 | TBD (4 s) | MCU, 50mm, very slow push-in (setup S) | **'...in my ocean-hued Lord, today'.** Start: Peyalvar, tears streaming, face shining gold, left arm still raised toward screen right, finishing the verse in rapture. End: he lowers the hand to join the other in anjali, hands below the chest mark.<br>*idaikazhi / darshan; peyalvar* | **V3** (peyalvar, on screen, lip sync): *ennAzhi vaNNan pAl inRu* + subtitle |
| S08-090 | TBD (5 s) | MS (knees up), 35mm, static (setup A) | **The Lord blesses.** Perumal, frontal on his lotus in the radiance, serene, his lower right hand raised in abhaya, blessing toward the saints; the vanamala and the golden-yellow pitambara gleam.<br>*idaikazhi / darshan; perumal* | **narrator**: "In that light, Peyalvar saw the Lord with His divine consort, and sang: I have seen the Lady; I have seen the golden form." |

## Scene 9: The first pasurams

4 shots, fixed, 18 s. Sound bed: birdsong at dawn, dripping eaves; music resolves.

| id | duration | shot size and camera | what we see | sound/dialogue |
|---|---|---|---|---|
| S09-010 | 4 s | MS three-shot, 35mm, static (setup D, slightly high) | **All three bow before the Lord.** From the inner-door end: Poigai nearest at frame right, Bhoothathalvar centre, Peyalvar farthest at frame left, all three in anjali, bowing their heads toward camera right where the Lord stands (off frame); the golden radiance keys their faces frontally, foreheads, namams and neck marks clear.<br>*idaikazhi / darshan; peyalvar, bhoothathalvar, poigai-alvar* | **narrator**: "In that narrow passage, all three Alvars saw the Lord, and sang the first pasurams of the Nalayira Divya Prabandham." |
| S09-020 | 4 s | WS, 24mm, static (setup M widened; the inner-door end opened into radiance) | **All four: the Lord with His three Alvars.** Tableau. The three Alvars fill the left two-thirds of the frame (Peyalvar, Bhoothathalvar, Poigai), bowing in anjali toward frame right; in the right third, where the inner door was, Perumal stands on a pink lotus in boundless golden radiance, frontal (turned at most slightly toward them so Periya Piratti on his right chest stays fully visible), his lower right hand raised in blessing over them.<br>*idaikazhi / darshan; peyalvar, bhoothathalvar, poigai-alvar, perumal* | (narration continues) |
| S09-030 | 6 s | WS, 24mm, slow pull-back from the threshold across the yard | **Out through the doorway into dawn.** Start: close on the shut front door, thin slivers of golden light glowing around its edges from within. The camera pulls back slowly past the wet thinnai and the tulasi madam: the storm has ended, puddles mirror a soft pink-gold dawn sky, steam rises from the thatch. End: the whole humble hut in its clearing. No people visible.<br>*ashrama-exterior / dawn-after-storm; no characters* | (narration ends); dawn birds, dripping eaves |
| S09-040 | 4 s | EWS, 18mm, slow crane up | **Dawn over the ashrama; title.** The camera rises over the clearing: first sun rays slant through the giant trees onto the lone hut; mist and steam drift. Title card fades in over the image: 'The Lamp at Thirukovalur'. No people.<br>*ashrama-exterior / dawn-after-storm; no characters* | TITLE: The Lamp at Thirukovalur; music resolves |
