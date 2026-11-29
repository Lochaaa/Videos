# Yaksha Prashna: Film Gita (draft)

Working title: **The Yaksha's Questions (Yaksha Prashna)** **[FLAG: confirm the title; the brief said "Yaksha Paksha"]**

Status: **pre-production, Phase 1 (research and story)** (director brief 2026-11-29). An independent new film: it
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

## Director brief (2026-11-29, summary)

- About 8–10 minutes; ten sequences (the forest, the deer and the search for water, the lake, the voice, the falls,
  Yudhishthira arrives, the questions, the answers, the revelation, the restoration).
- 2D illustrated animation, detailed painterly backgrounds, Indian epic atmosphere, cinematic light, rich forest,
  mystical lake, expressive acting, consistent costumes and ornaments. No photorealism, no live action.
- Tamil and English narration; Tamil natural and powerful; never sped up.
- Work phase by phase; the story waits for the director's approval before the production breakdown.
- No approvals, no locks, no paid generation, no changes to existing films.

## Style (proposal, not decided)

**Proposed: Style C v1** (`style/style-c.md`, ink and watercolour), the studio's established mythology look: crisp
inked figures, flat watercolour washes, mood-coloured painterly worlds. It already matches the brief (2D,
painterly backgrounds, cinematic graphic light, no photo detail). **[FLAG: director's choice]** The alternative is a
cleaner cel-shaded cartoon look (clean dark-brown outlines, flat cel fills, warm earthy palette; the reference
image of the Yaksha Prashna production skill). Using it would need a new `style/style-d-*.md`, so it is not proposed
unless the director asks.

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

## Cast (proposed ids; no designs yet)

| id | who | notes |
|---|---|---|
| yudhishthira | the eldest Pandava; Dharma's son | still, upright; the calm centre |
| bhima | the second; Vayu's son | broad, powerful (Style C lean-body guard still applies: strong, never bodybuilder) |
| arjuna | the third; Indra's son | archer; bow and quiver always the same design |
| nakula | the fourth, twin; Madri's son | handsome, graceful; must read clearly apart from Sahadeva |
| sahadeva | the fifth, twin; Madri's son | thoughtful, observant; distinct face and hair from Nakula |
| yaksha | the lake's guardian: the voice, the crane, the towering Yaksha | three forms of one being |
| dharma-deva | Dharma revealed; Yudhishthira's father | serene, luminous, human-scale; no Yama iconography (proposal) |
| brahmin | the Brahmin who lost his arani | brief role; scenes 2 and 10 |
| dharma-deer | the deer (Dharma in disguise) | natural, beautiful, a faint gold light in the eye (proposal) |
| baka-crane | the white crane on the lake | a natural bird; the Yaksha's voice comes through it |

**[FLAG: where the characters live]** Studio convention puts every character in the shared library
(`library/characters/<id>/`, linked into the film with `tools/cast.py`). The brief says to keep all new material in
the film folder. The Pandavas and Dharma are new to the studio and could be reused in later Mahabharata films, so the
proposal is to make them library characters (new folders only; no existing character is touched). The alternative is
to keep them inside `films/yaksha-prashna/` as film-only characters. Nothing is created until the director chooses.

## Locations (proposed ids)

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
- The four brothers are never shown hurt: **no wounds, no blood, no distress**. They lie as if peacefully asleep.
- The Yaksha is awe-inspiring, never grotesque or a horror monster.
- Dharma Deva is dignified and luminous: human proportions, calm face, controlled golden light.
- Yudhishthira never shows contempt; even under threat he answers with folded hands.
- Questions and answers are paraphrases of the text and are presented as such; no invented "scripture".
- No modern objects, no anachronisms; pre-modern forest life only (bark, cotton, wood, clay, brass).
- Draupadi does not appear in the episode (she stays at the hermitage); if shown at all, only in Scene 1, at a
  distance. **[FLAG]**

## Proposed project structure (Phase 7; created only after the story is approved)

```
films/yaksha-prashna/
  gita.md                  this file
  research/source-notes.md story facts, Q&A table, open flags  (DONE, v1)
  script.md                beat sheet and script                 (DRAFT v1)
  cast.yaml                library characters + rules file       (after the cast decision)
  characters/<id>          symlinks to library/characters/<id>   (after the cast decision)
  characters/_lineups/     the five brothers side by side
  locations/_location-rules.md  Dvaitavana setting rules
  locations/<id>/gita.md   canonical blocks + lighting states; enchanted-lake also gets a floor plan
  scripts/narration-ta.json, narration-en.json  timed lines (tools/script_lines.py format)
  shots.yaml               every shot, all `status: draft`
  prompts/                 keyframe and motion prompts (built with tools/build_prompt.py)
  storyboard/              storyboard review pages
  dailies/                 review pages; inbox.jsonl is written only by the app and tools/review_inbox.py
```
