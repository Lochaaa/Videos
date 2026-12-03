# Yaksha Prashna: Film Gita (draft)

Title: **Yaksha Prashna** (director 2026-11-29).

Status: **pre-production: storyboard draft v1** (2026-11-29). Story approved for breakdown with the director's decisions below. An independent new film: it
uses no production files from `mudhal-alvars` or `thirumangai-alvar`. Nothing here is approved; only the director
approves or locks.

## Premise

Near the end of their twelve years of forest exile, the five Pandava brothers chase a deer that has carried off a
Brahmin's fire-sticks. Lost and dying of thirst, they find a still lake. A voice forbids them to drink before
answering its questions. Four brothers ignore it, drink, and fall still as death. Yudhishthira, the eldest, listens.
He answers the Yaksha's questions on nature, life, death and dharma, then chooses to save his stepmother's son
before his own mother's sons. The Yaksha is revealed as Dharma, his father, who restores all four brothers.

Source: Mahabharata, Vana Parva, Araneya Parva (see `research/source-notes.md`).
Story: `script.md` (DRAFT v1).

## Director decisions (2026-11-29, answers to the story draft v1)

1. Style: **Style C v1** (ok).
2. Runtime: option **(b)**: cut the friends and gain/happiness questions and the third boon.
3. The four brothers **die** at the lake ("dead"); shown peaceful and unhurt, brought back to life by Dharma.
4. The voice, crane, Yaksha, deer and Dharma Deva are **one being**; **no Yama iconography** (ok).
5. Characters live in the **shared library** (`library/characters/`), linked with `tools/cast.py` (ok).
6. The conduct-not-birth question: **soften** (now: "what makes a person truly noble: birth, learning or conduct?").
7. Title: **Yaksha Prashna**.

## Director brief (2026-11-29, summary)

- About 8–10 minutes; ten sequences (the forest, the deer and the search for water, the lake, the voice, the falls,
  Yudhishthira arrives, the questions, the answers, the revelation, the restoration).
- 2D illustrated animation, detailed painterly backgrounds, Indian epic atmosphere, cinematic light, rich forest,
  mystical lake, expressive acting, consistent costumes and ornaments. No photorealism, no live action.
- Tamil and English narration; Tamil natural and powerful; never sped up.
- Work phase by phase; the story waits for the director's approval before the production breakdown.
- No approvals, no locks, no paid generation, no changes to existing films.

## Style (director 2026-11-29: Style C)

**Style C v1** (`style/style-c.md`, ink and watercolour), the studio's established mythology look: crisp
inked figures, flat watercolour washes, mood-coloured painterly worlds. It already matches the brief (2D,
painterly backgrounds, cinematic graphic light, no photo detail). The alternative was a
cleaner cel-shaded cartoon look (clean dark-brown outlines, flat cel fills, warm earthy palette; the reference
image of the Yaksha Prashna production skill). Using it would need a new `style/style-d-*.md`, so it is not proposed
unless the director asks. (Not chosen.)

Mood palette per scene (colour script draft):

| Scene | Palette | Mood |
|---|---|---|
| 1 Forest | misty greens, morning gold shafts | calm exile |
| 2 Deer, banyan | hot ochre, dusty green, white glare | urgency, exhaustion |
| 3 Lake found | cool jade and aquamarine, white cranes | relief, wonder |
| 4 Voice | jade with a cold silver ripple, violet at the edges | unease |
| 5 Falls | jade going steel-blue, longer shadows | dread |
| 6 Yudhishthira | blue-gold dusk; the Yaksha's fire-orange | grief, then awe |
| 7 Questions | deep violet dusk, metaphor washes in gold | contemplation |
| 8 Great answers, choice | indigo night, stars in the water, calm gold | wonder, moral weight |
| 9 Revelation | the lake turns to lamp-gold, warm white | divine joy |
| 10 Return | rose-gold dawn, fresh green | resolve, peace |

## Cast (shared library characters, `cast.yaml`; all `exploration`, no designs approved)

| id | who | notes |
|---|---|---|
| yudhishthira | the eldest Pandava; Dharma's son | still, upright; the calm centre |
| bhima | the second; Vayu's son | broad, powerful (Style C lean-body guard still applies: strong, never bodybuilder) |
| arjuna | the third; Indra's son | archer; bow and quiver always the same design |
| nakula | the fourth, twin; Madri's son | handsome, graceful; must read clearly apart from Sahadeva |
| sahadeva | the fifth, twin; Madri's son | thoughtful, observant; distinct face and hair from Nakula |
| yaksha | the lake's guardian: the voice, the crane, the towering Yaksha | three forms of one being |
| dharma-deva | Dharma revealed; Yudhishthira's father | serene, luminous, human-scale; no Yama iconography (proposal) |
| arani-brahmin | the Brahmin who lost his arani | brief role; scenes 2 and 10 |
| dharma-deer | the deer (Dharma in disguise) | natural, beautiful, a faint gold light in the eye (proposal) |
| baka-crane | the white crane on the lake | a natural bird; the Yaksha's voice comes through it |

Cast rules: `characters/_cast-rules.md` -> `library/characters/_rules/pandava-cast-rules.md` (draft v1). Exploration prompts
(not run): `library/characters/<id>/explorations/<id>-explore-v*.prompt.md` (latest version; v2 for the brothers and Dharma Deva, without the forehead dot); the five brothers' line-up:
`characters/_lineups/pandavas-lineup-explore-v2.prompt.md`.

## Locations (`locations/<id>/gita.md`, all exploration v1)

| id | what | states |
|---|---|---|
| dvaitavana-hermitage | the forest hermitage clearing: palm-thatch huts, the sacred fire | morning, day |
| deep-forest | dense trunks, hanging roots, the deer's path | day, afternoon glare |
| banyan | the great banyan where the five rest; its high branches | afternoon, evening |
| enchanted-lake | the lake: fixed shoreline, the far-shore tree where the Yaksha stands, the crane's shallows, the bank where the four lie | day, dusk, night, revelation-gold, dawn |
| lake-path | the path between the banyan and the lake | day, evening |

The lake's geography is fixed once (a floor plan like the idaikazhi's) so every fall and every question keeps the
same screen direction: the banyan path enters screen left, the bank where the brothers fall is at front left, the
Yaksha's tree is on the far shore at right.

## Respect rules

- A sacred epic, told with reverence. No slapstick, no caricature, no comic relief.
- The four brothers die (director 2026-11-29) but are never shown hurt: **no wounds, no blood, no grey skin, no
  distress**. They lie peacefully, eyes closed, exactly themselves.
- The Yaksha is awe-inspiring, never grotesque or a horror monster.
- Dharma Deva is dignified and luminous: human proportions, calm face, controlled golden light.
- Yudhishthira never shows contempt; even under threat he answers with folded hands.
- Questions and answers are paraphrases of the text and are presented as such; no invented "scripture".
- No modern objects, no anachronisms; pre-modern forest life only (bark, cotton, wood, clay, brass).
- Women's costume (director 2026-12-03): the old unstitched dress, never a modern sari and never a stitched blouse (blouses were not made in that age): an ankle-length lower cloth (antariya) worn kachchha style (pleated in front, passed between the legs and tucked at the back), a waist sash (kayabandh) knotted in front, a cloth chest-band (stanapatta) tied at the back and fully covering the bust, and a separate upper cloth (uttariya) over one shoulder and across the chest. Royal women may add a girdle (mekhala). Dignified, never sensual. Source: the earliest Indian sculpture (Bharhut, Sanchi, Amaravati) and the texts; a careful reconstruction, not a certainty **[FLAG]**.
- Draupadi: created as a character on the director's request (2026-11-30, "create draupadi"; earlier, 2026-11-29, she was not to appear). She appears at the hermitage in S01-020 and S10-030 (director 2026-11-30: yes); her red kumkum dot stays ("keep"). Revered and dignified; her hair is always loose (her vow in exile).
- No forehead marks on the Pandavas or Dharma Deva, not even a dot (director 2026-11-29).
- Voices: Dharma Deva speaks with the Yaksha's voice, warmer (director 2026-11-29).

## Project files

```
films/yaksha-prashna/
  gita.md                       this file
  research/source-notes.md      story facts, Q&A table, flags
  script.md                     v2 screenplay (generated from the storyboard data; v1 draft: script-draft-v1.md)
  cast.yaml, characters/        10 library characters (symlinks) + _cast-rules.md + _lineups/
  locations/                    _location-rules.md + 5 location gitas
  shots.yaml                    98 shots, 9:49.5, all status: draft
  scripts/                      narration-ta.json / narration-en.json (+ -read.txt), script-v1-ta.md / script-v1-en.md
  prompts/                      <shot>-key-sb1.md: 98 storyboard keyframe prompts (built, not sent)
  storyboard/                   build_storyboard_v1.py (source of shots and lines), add_cast_rules_sb1.py,
                                build_docs_v1.py, keyframe-jobs-sb1.txt (not run)
  dailies/                      storyboard-v1.md (review page), review-queue.json
```
