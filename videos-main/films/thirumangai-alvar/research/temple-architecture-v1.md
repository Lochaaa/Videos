# Thirumangai Alvar: temple architecture research v1

2026-11-22, research desk. Research only: nothing here is approved, and nothing here is a canonical block. It feeds
`locations/_location-rules.md` and the temple location gitas, which the director approves.

**Why this exists.** On 2026-11-22 the director reviewed `locations/thirukkannamangai/explorations/thirukkannamangai-morning-v1.png`
and wrote: "gopuram is wrong. not traditional south india temple gopurams and temple styles. this applies for all temple
shots. research and update". The draft rules said "gateways are small and low ... no tall many-tiered gopurams ... no domes
or arches". The generator obeyed the negatives and invented the rest: the gateway became a plain wooden door in a wall
under a sloping tiled roof (a Kerala or village-house roof, not a Tamil temple), and the sanctum tower became a big smooth
dome with a pot on top sitting on a stepped block, which reads Mughal or Buddhist stupa, not Dravidian. Lesson: **telling
the model what is absent is not enough; every temple prompt must describe the correct Dravidian forms positively**
(section 1), and the size rules must say how small, not just "small".

**The director's answer on period (2026-11-22, "8 setting questions" card):** "some things will be absent as they are not
built yet. but construction style should not be different. but we will try to match how temples would have looked back
then." So: every temple is built in the traditional Dravidian construction style; structures added after the 8th century
are simply absent (fewer and smaller gopurams and enclosures); whatever is shown is drawn in the true traditional style.
Section 2 turns that into a rule; section 3 applies it temple by temple.

Reference photos for this note: `research/refs/locations/<id>/*-gopuram-*.jpg`, `*-vimana-*.jpg`, and
`research/refs/locations/_period-anchors/` (sources and licences in each folder's `sources.txt`). They are for the team to
look at; they are never attached to a generator.

How sure we are: "Wikipedia" or a named source = what that source says; **UNSURE** = I could not confirm it; check
before designing from it.

---

## 1. Dravidian temple vocabulary (plain visual description)

Each entry: what it is, how to describe it to an image model, what makes it look right, and the mistakes to forbid.
The words in *italics* are the Tamil/Sanskrit terms for the team; prompts should use the plain description.

### 1.1 The overall temple (read this first)
A Tamil temple is a **walled rectangle** on an east-west (sometimes north-south) axis. On the axis, from outside in: the
**tank** (often outside the main gate), the **gateway tower** (*gopuram*) in the middle of the enclosure wall, a stone
altar (*bali-pitha*) and a tall flagstaff (*dhvaja-stambha*), the small shrine of the deity's mount facing the sanctum
(for Vishnu, Garuda), one or more flat-roofed pillared halls (*mandapa*), and at the back the **sanctum** (*garbhagriha*)
under its own tower (*vimana*). Bigger temples nest several walled rectangles one inside another, each with a gopuram on
the axis. **Two towers, two shapes:** the gopuram is an **oblong, tapering pyramid crowned by a long barrel-vaulted roof
with a row of pot finials**; the vimana is a **square, stepped pyramid crowned by a single dome-like cupola with one pot
finial**. Getting this pair right is most of what makes a temple read as South Indian at a glance.

### 1.2 Gopuram (gateway tower)
**Describe it as:** "a South Indian temple gateway tower (gopuram), oblong in plan, set in the middle of the enclosure wall:
a tall granite base storey with a tall rectangular doorway and carved door-guardian figures in niches on both sides of
the door; above it a tapering pyramidal superstructure of N receding storeys of brick and lime plaster, each storey lined
along its edge with a row of miniature pavilions (small square domed shrines at the corners and small barrel-roofed
pavilions between) and stucco figures of deities in the bays, with a central opening on each storey of the long faces;
crowned along the top by a long barrel-vaulted wagon roof with horseshoe-shaped gable ends and a row of N pot finials
(kalasas) along its ridge."
- **Base storey** (*upapitha, adhishthana, pada*): dressed granite, vertical walls on a moulded plinth (stacked
  horizontal bands: a flat base band, a half-round band, a recessed neck band); walls divided by **flat square
  pilasters**; shallow rectangular **niches** with figures; the **doorway is rectangular** (never arched), tall and
  narrow, with a stepped granite frame (jambs and lintel carved with creepers), heavy timber doors with metal bosses.
  **Door guardians** (*dvarapalaka*) stand on either side: for Vishnu temples Jaya and Vijaya, four-armed, holding
  a mace, with conch and discus in the upper hands.
- **Superstructure** (*talas*): brick and lime, **straight sloping sides** (a trapezoid in elevation, never curved like
  a North Indian tower); each storey is a smaller copy of the one below, separated by a projecting curved cornice
  (*kapota*) decorated with small horseshoe-shaped dormer motifs (*kudu*); along each storey's top runs a **parapet
  string of miniature pavilions** (*hara*): square domed ones (*kuta*) at the corners, oblong barrel-roofed ones
  (*shala*) in the middle, small gable-niches (*panjara*) between; stucco figures fill the bays. The middle of each long
  face carries a vertical line of window openings, one per storey.
- **Crown** (*shala-shikhara*): a **barrel-vaulted wagon roof** along the long axis, shaped like an upturned boat hull;
  its two short ends are big **horseshoe-shaped gables** (*mahanasika*) with a **lion-faced "glory mask"** (*kirtimukha*)
  at the apex; along the ridge a **row of an odd number of pot finials** (*kalasas*: 3 or 5 on a small gopuram, 7 to 13 on
  a big one) of copper or brass, or plastered.
- **Proportion:** the base is wider than deep (about 3:2 on big ones); the crown is roughly a third to a half the width
  of the base. A 2-storey gopuram is about as tall as it is wide; a 5-storey one about twice.
- **Looks right when:** the trapezoid silhouette with the wagon roof and finial row reads from far away; the base
  storey is plainly stone and the upper storeys plainly lime-plastered brick; there is a doorway with guardians.
- **Forbid:** a plain doorway in a wall with no tower; a sloping tiled or thatched roof over the gate (Kerala or house
  roof); a dome or a single spire on top of a gopuram; curved (convex) sides; a smooth stepped ziggurat with no
  pavilions or figures; flared multi-eaved roofs (Chinese/Japanese pagoda); a round or pointed arch over the door.
- **Look at:** `_period-anchors/anchor-kailasanathar-entrance-gopuram.jpg` (8th-c. scale), `anchor-thanjavur-rajarajan-gateway-guardians.jpg`
  (base storey and guardians), `srirangam/srirangam-gopuram-1.jpg` and `sirkazhi/sirkazhi-gopuram-1.jpg` (full build,
  unpainted), `anchor-AVOID-madurai-nayak-south-gopuram.jpg` (what is too tall and too bright).

### 1.3 Vimana (tower over the sanctum)
**Describe it as:** "over the sanctum a square South Indian temple tower (vimana): a moulded stone base, walls divided by
flat pilasters with rectangular niches holding carved deities, then N smaller receding storeys each edged with a row of
miniature pavilions, then a short recessed neck with a horseshoe-arched gable window projecting on each of its four
faces, crowned by a single [square / octagonal / round] cupola roof and one pot finial on top."
- **Base** (*adhishthana*): moulded plinth of horizontal bands, as on the gopuram.
- **Wall** (*pada*): flat pilasters (square or octagonal shafts, cushion capitals with a flat slab on top), rectangular
  niches (*devakoshtha*) with deities on the three outer faces; in Pallava work the pilasters often stand on **rearing
  lions** (*vyala*).
- **Storeys** (*talas*): 1 to 4 for 8th-century temples (the 11th-century Thanjavur vimana has 13); each edged with the
  same parapet of little square and barrel-roofed pavilions as the gopuram.
- **Neck** (*griva*): a short recessed drum; on each cardinal face a **large horseshoe-arched gable dormer** (*nasika* /
  *kudu*) with a figure in it; small seated figures at the corners (Garuda on Vishnu temples).
- **Cupola** (*shikhara*): the crowning roof sits **like a cap** on the neck, widest at its lower edge (a slight eave),
  rising to a point; its plan gives the four classic types: **square** (four curved faces, *nagara*), **octagonal**
  (*dravida*, eight curved faces), **round** (*vesara*), and **apsidal / wagon-roofed** (*shala*, oblong with a row of
  finials, like a gopuram crown). The Shore Temple's two towers have octagonal cupolas; Srirangam's Ranga vimana is an
  oblong (elongated) type.
- **Finial** (*stupi*): **one** pot finial on a square, octagonal or round cupola. (Only the oblong wagon type carries a
  row; Uthamar Koil's vimana is said to have five.)
- **Looks right when:** the cupola is small relative to the tower (about the width of the top storey), sits on the neck
  with its four gable windows, and the storeys below have their pavilion parapets.
- **Forbid:** an **onion or bulbous dome** (bulging wider than its base, pinched neck: Mughal/Islamic); a **smooth
  hemisphere** on a plain drum or block (**Buddhist stupa**); a big dome directly on a cube; a **North Indian curvilinear
  spire** (tall beehive tower with a ribbed disc on top, *rekha shikhara*); several finials on a square or round cupola;
  round windows; a Kerala conical or sloping roof.
- **Look at:** `thirukkadalmallai/thirukkadalmallai-vimana-2.jpg` or `_period-anchors/MAHABALIPURAM_Sea_shore_temple.jpg`
  (Shore Temple, octagonal), `kanchipuram/kanchipuram-vimana-1.jpg` / `-2.jpg` (Vaikunta Perumal),
  `_period-anchors/anchor-kailasanathar-vimana.jpg` (square), `sweta-pushkarini/sweta-pushkarini-vimana-1.jpg` and
  `sirkazhi/sirkazhi-vimana-1.jpg` (round, village scale), `uthamar-koil/uthamar-koil-vimana-1.jpg` (oblong wagon type).

### 1.4 Enclosure walls (*prakara*)
High, plain walls of dressed granite blocks (or lime-plastered brick on a granite base in the delta), with a simple
moulded coping; the gopuram rises from the middle of one side. Inside some walls a pillared cloister (Pallava:
Kailasanathar's ring of small shrine cells; Vaikunta Perumal's lion-pillared cloister). The Shore Temple's wall carries a
row of seated bull (Nandi) figures: a Shaiva marker, keep it out of Vishnu temples.
**Forbid:** battlements and crenellations (fort walls), arcades of arches, iron gates and railings. The vertical red-and-white
stripes painted on many temple walls today are of unknown age (**UNSURE**): leave them out unless the director asks.

### 1.5 Mandapa (pillared hall)
A **flat-roofed** hall of stone slabs on rows of **square-sectioned pillars**: each shaft square at the bottom and top
with an octagonal (chamfered) band between, the square blocks carved with lotus medallions; the capital ends in a
**corbel bracket** (*potika*) whose arms project to carry the beams (rolled or wavy profile in early work, drooping-bud
in later); along the roof edge a **heavy curved overhanging cornice** (*kapota*) with small horseshoe motifs, and a low
parapet. Pallava halls: pillars on **seated or rearing lions**. Open fronts, raised on a moulded plinth with steps.
**Forbid:** arches between pillars, domes on halls, round columns with Greek or Mughal capitals, carved horse-and-rider
or yali piers (Vijayanagara/Nayak, 16th c), a hall of a hundred or a thousand pillars, sloping tiled roofs on temple halls.
**Look at:** `_period-anchors/anchor-vaikunta-perumal-lion-cloister-1956.jpg`.

### 1.6 Flagstaff (*dhvaja-stambha*) and altar (*bali-pitha*)
On the axis between the gopuram and the sanctum: a **tall slender flagstaff** on a square moulded granite base, with a
small horizontal cross-piece and bells at the top; just by it a **lotus-shaped stone altar** (bali-pitha) on a moulded
pedestal; beyond them a **small Garuda shrine facing the sanctum** (Vishnu temples). Today's flagstaffs are sheathed in
gilded copper or brass; for the 8th century draw a timber pole on a granite base, perhaps copper-banded (**UNSURE**).

### 1.7 Temple tank (*pushkarini*, *kulam*)
A **square or rectangular sunken tank** with **continuous flights of steps on all four sides** going down to the water
(granite slabs in the great temples, brick in delta villages), small pavilions or landings at the top of the steps, often
in front of or beside the main gate. Many tanks have a **central water pavilion** (*neerazhi mandapam*): a small square
open pavilion of four or more pillars on a platform in the middle of the water, with a little cupola or barrel roof.
Its date at any given temple is usually unknown (**UNSURE**; research §1.5): use only where the gita asks for it.
**Forbid:** concrete steps, railings, a fountain, a round tank, water hyacinth.

### 1.8 Materials and colour (all elements)
Grey to pinkish-grey **granite** for bases, walls and pillars; **brick and lime plaster** for upper storeys; lime plaster
painted in **soft mineral earth colours** (lime white, cream, yellow ochre, red ochre, faded green earth, lamp black),
worn, with rain streaks and dark lichen; finials of dull copper or brass. This is also the Style C palette.
**Forbid:** bright enamel-painted stucco (the repainted rainbow gopurams of today), white-and-gold enamel, polished granite,
electric lights and tube lights along the tiers, loudspeakers, concrete, steel railings and queue barricades.

### 1.9 A short checklist for every temple prompt
1. Name the elements positively (gopuram with wagon roof and finial row; square vimana with neck gables and one finial;
   granite wall; flat-roofed pillared hall; stepped tank).
2. Give the counts: gopuram storeys and finials, vimana storeys and cupola shape.
3. Add the forbid line once: "not a dome or onion dome, no arches, no North Indian spire, no Kerala sloping roof, no
   stupa, no pagoda, never a plain doorway without a tower".
4. Keep the vimana visible above the wall in wide shots.

---

## 2. Period versus convention, and the rule

### 2.1 What stood when (history)
| Period | Gopuram | Vimana | Examples to look at |
|---|---|---|---|
| **Pallava, c. 700 to 800** (the Alvar's lifetime) | Small gateway towers already exist, in full Dravidian form: a stone base with the door, one or two storeys, a **barrel-vaulted wagon-roof crown**, set in the enclosure wall; always lower than the vimana | The tallest thing in the temple: square stepped pyramid of 2 to 5 storeys, octagonal, square or round cupola, one finial | Kailasanathar, Kanchi (c. 700 to 728; "Mahendravarman III completed the front facade and the gopuram"; its entrance wall has "eight small shrines and a gopura"); Shore Temple, Mamallapuram ("the entrance is through a transverse barrel vault gopuram"; main tower 5 storeys, about 18 m); Vaikunta Perumal, Kanchi (late 8th c, three-storeyed vimana with three stacked sanctums, lion-pillared cloister; the Alvar praised it) |
| **Early Chola, 9th to 10th c** | Small or none on village temples | Compact stone vimanas of 1 to 3 storeys | Koranganatha, Srinivasanallur; Vijayalaya Cholisvaram, Narttamalai |
| **Imperial Chola, 11th to 12th c** | Grow to 3 to 5 storeys but stay **smaller than the vimana** | Giant vimanas | Thanjavur (1010): outer gopuram 5 storeys, about 30 m, against a 66 m vimana; Darasuram (12th c) |
| **Pandya and later Chola, 12th to 13th c** | Gopurams overtake the vimana and become the landmark | Vimanas stay modest; old ones kept as sacred | Chidambaram (13th c gopurams); Madurai's Sundara Pandya gopuram (1231) |
| **Vijayanagara and Nayak, 14th to 17th c** | **Rajagopurams** of 7 to 13 storeys, 40 to 70 m, in concentric rings; thousand-pillar halls, yali piers | Hidden behind the gopurams | Madurai south gopuram (16th c, 52 m); Srirangam rajagopuram (base c. 1500, finished 1987, 13 storeys, 73 m) |
| **20th c to now** | Repainted in bright enamel colours at each consecration (Srirangam repainted 2015); electric lights, concrete pavilions | Often gilded | most of today's photos |

Sources: Wikipedia articles *Gopuram*, *Kailasanathar Temple, Kanchipuram*, *Shore Temple*, *Tiru Parameswara Vinnagaram*,
*Brihadisvara Temple*, *Meenakshi Temple*, *Ranganathaswamy Temple, Srirangam*; research/locations.md §0.2.

So the director is right on both counts: **gopurams are part of the traditional style from the Alvar's own century**
(the Pallava gopura with its wagon-roof crown is the ancestor of every later one), and **the tall many-storeyed gopurams
of today are later additions** that "were not built yet". Our v1 rule threw away the first fact to protect the second.

### 2.2 Recommended rule (fits the director's answer)
1. **Style is always traditional Dravidian.** Every temple, however small, is built from the vocabulary in section 1:
   a gopuram with granite base, receding storeys and wagon-roof crown with a finial row; a square vimana with storeys,
   neck gables and a single cupola and finial; granite walls; flat-roofed pillared halls; stepped tanks. Never another
   style, and never a bare doorway in a wall.
2. **What was not yet built is absent.** No rajagopurams, no outer rings of walls, no thousand- or hundred-pillar halls,
   no Vijayanagara/Nayak halls and piers, no temple cars or car streets of the later towns, no later shrines.
3. **Scale for the 8th century (proposal):** count storeys as the tapering tiers above the granite base, not counting
   the wagon-roof crown.
   - Small and village temples: **one gopuram of 2 storeys** (3 finials) in a single wall; vimana of 1 to 2 storeys.
   - Important temples (Thirunagari, Thirukkannamangai, Thiruvindalur, Thirunaraiyur, Thirukkannapuram, Thirukkurungudi,
     Thiruninravur): **one gopuram of 3 storeys** (5 finials); vimana of 2 to 3 storeys.
   - Royal and great temples (Kanchi; Srirangam after the Alvar's work, version A): **3 storeys at most** on the outer
     gopuram, smaller 2-storey gopurams on inner walls; vimana of 3 or more storeys.
   - In every case the **vimana stays at least as tall as the gopuram and visible above the walls**: that single
     proportion is what makes a temple look 8th-century while still reading as a gopuram temple. (One exception:
     Srirangam's Ranga vimana is low and broad by nature; see 3.1.)
   - **5 storeys is the ceiling** for the whole film, used only if the director picks the convention version (B) for
     Srirangam (his A/B review is open; see section 3.1). Nothing above 5.
   - For comparison: the approved Mudhal Alvars plate (`films/mudhal-alvars/locations/thirukovalur-storm/`, "a single
     tall, majestic temple gopuram") draws a gopuram of about seven storeys with no vimana in view. That stays approved for
     that film; it is the studio convention this rule replaces for Thirumangai Alvar, unless the director says otherwise.
4. **Surfaces:** weathered lime plaster in soft mineral colours and bare granite; stucco figures in soft colour or plain
   lime; copper or brass finials. No bright repainted enamel stucco, no electric light, no concrete, no steel railings,
   no polished granite, no signboards.
5. **Shaiva temples** (Sirkazhi's Brahmapureeswarar; the Kailasanathar and Shore Temple as anchors): same construction,
   but no Nandi, linga or other Shaiva markers in frame (film gita).

**Paste-ready lines for the location rules block (proposal, the director approves):**
> Temples are built in the traditional South Indian (Dravidian) style, as they stood in the 8th century: a walled granite
> enclosure entered through a gateway tower (gopuram) with a tall granite base storey, a rectangular doorway flanked by
> carved door guardians, two or three receding storeys of lime-plastered brick lined with miniature pavilions and stucco
> figures, and a barrel-vaulted wagon roof on top with a row of pot finials; inside, flat-roofed stone halls on
> square-sectioned pillars with bracket capitals, a flagstaff and stone altar on the axis, and over the sanctum a square
> stepped tower (vimana) with a recessed neck carrying horseshoe-arched gable windows, a single cupola and one pot finial,
> as tall as or taller than the gopuram. Later additions are absent: no towering many-tiered gopurams, no outer rings of
> walls, no great pillared halls. Surfaces are weathered lime plaster in soft earth colours and bare granite. Never a plain
> doorway without a tower, never onion or bulbous domes, round arches, North Indian spires, Kerala sloping roofs, stupas or
> pagoda roofs, and no bright repainted stucco, electric light, concrete or steel railings.

(The "no domes or arches" line in today's draft rules should go: it is what pushed the generator to a bare door, and the
Dravidian cupola and the horseshoe gable dormer are both correct. Replace it with the specific forbid list above.)

---

## 3. The temples

Present-day facts come from Wikipedia unless another source is named. Vimana names follow temple tradition (Divya Desam
listings) and are **UNSURE** unless marked confirmed. "Then" = what plausibly stood in the Alvar's time; "Later" = to leave
out.

### 3.1 srirangam: Ranganatha (Srirangam)
**Today.** On the island between the Kaveri (south) and the Kollidam (north); the temple faces **south**. Seven
concentric walled enclosures (sapta-prakaram), **21 gopurams** (17 major), 39 pavilions, about 50 shrines, many tanks. The
outermost south **Rajagopuram**: 13 storeys, 73 m, base begun c. 1500, finished 1987; the other 20 gopurams are 12th to
early 17th century; the **Vellai (white) gopuram** on the east of the fourth enclosure, about 44 m, is lime-white with a
steep pyramid. "The gopurams have pronounced projections in the middle of the long sides, generally with openings on
each of the successive levels." All coloured gopurams were repainted in 2015. **Vimana: the Pranava (Pranavakara) or
Ranga vimana** (confirmed), "shaped like the Tamil omkara": an **oblong, elongated cupola** over a round sanctum chamber,
with a large horseshoe gable on its south face carrying the figure of **Paravasudeva**, today plated in gold (gilding
recorded from Jatavarman Sundara Pandya, 1251 to 1268; gold sheets again in the 15th century). In the photo
`Le_temple_de_Srirangam_..._13903661293_.jpg` it is **low and broad, not a tall tower**: an oblong cupola with a
scale-patterned surface on a squat base, the huge horseshoe gable framing Paravasudeva filling its south face, and a short
**row of four pot finials** along the ridge (four visible from that angle; exact count UNSURE). Tanks: Chandra Pushkarini and Surya Pushkarini inside the walls (the
two largest of twelve). Thousand-pillar hall (Vijayanagara), Sesharaya mandapa with horse piers (Nayak).
**Then vs later.** Tradition credits the Alvar with the walls of the **fourth enclosure (Alinadan tiruveedhi)**, with
shrines, towers and the Dasavatara shrine. So "after his work" = the sanctum and the inner rings plus his fourth ring.
Later, leave out: the three outer rings, the Rajagopuram, the Vellai gopuram and every tall gopuram, the thousand-pillar
and Sesharaya halls, the temple cars. (History: nothing standing can be proven 8th century; earliest inscriptions late
9th c. The gold on the vimana is the director's open question.)
**How to draw it.** Version A (period, fits the director's rule): the island and south axis; the oblong Ranga vimana
with its big front gable at the centre of every wide view; four nested lime-plastered walls, each pierced on the south
axis by a true gopuram, inner ones 1 to 2 storeys, the Alvar's outer (fourth) one 3 storeys with 5 finials; flat-roofed
halls on lion pillars. Because the real Ranga vimana is low and broad, Srirangam is the one temple where "vimana at least
as tall as the gopuram" cannot hold literally: keep the gopurams modest and make the vimana the focus by its central place,
its gable and its light (or gold, if the director chooses).
Version B (convention): the same with the fourth-wall south gopuram at 5 storeys (our proposed ceiling; the existing
convention plate draws 7). Note on the v1 plates: the "after-period" gateways are barrel-roofed doorways and need to
become real 2 to 3 storey gopurams, and its halls have sloping tiled roofs (make them flat-roofed stone halls); in both
"after" plates the vimana reads as a big round dome with a window and several pots, and should be redrawn as the low,
oblong Pranava form with its large front gable.

### 3.2 thiruvali-thirunagari: Thiruvali (Azhagiyasingar) and Thirunagari (Vedarajan), the Alvar's home temples
**Today.** Two temples 5 km apart. **Thiruvali, Azhagiyasingar (Lakshmi Narasimha):** small (about 0.5 acre), **west
facing**, in a rectangular granite enclosure; the flagstaff, Garuda shrine and a four-pillared hall stand on the axis
**outside** the compound wall; the Alvar's south-facing shrine is outside the walls; the vimana has a **round cupola**
on a short tower (photo `Thiruvali1.jpg`, painted); gopuram: none visible in the photos we have (**UNSURE**).
**Thirunagari, Vedarajan / Kalyana Ranganathar:** about 2 acres, **seven-storey rajagopuram about 38 m** (photos: one
painted, one in terracotta-ochre), a **second gateway tower** before the sanctum, huge granite walls; the sanctum stands
on an **elevated base** ("a series of pillared structures around the basement of the first enclosure"); vimana "Ashtanga"
(eight-part) with stucco figures, **octagonal cupola** (a devotional source: "single tier from griva to shikhara, eight
faces"); vimana name **Ashtakshara** for both temples (devotional listings; UNSURE); the Alvar's north-facing shrine with
its own flagstaff in the elevated enclosure. "The water tank is located in a street axial to the eastern gateway"
(Wikipedia; which of the two temples is UNSURE). Built by the Cholas (date unknown) with 16th-century Vijayanagara and
Thanjavur Nayak halls and shrines.
**Then vs later.** Both temples were sung by Kulasekhara Alvar and Thirumangai, so both shrines stood. Later, leave out:
the 7-storey rajagopuram, the 16th-century halls; the Alvar's own shrine appears only from the §9 consecration on.
**How to draw it.** Thiruvali: a small walled shrine facing west, a 2-storey gopuram, vimana of 1 to 2 storeys with a
round cupola and one finial, flagstaff and hall outside the wall. Thirunagari: granite walls, a 3-storey east gopuram,
a small 2-storey inner gateway, the sanctum raised on a high moulded base with steps, vimana with an octagonal cupola.

### 3.3 thirukkannamangai: Bhaktavatsala Perumal, Darshana Pushkarini
**Today.** **East facing**; a **five-storey rajagopuram about 27 m** (90 ft), brightly painted, with a four-pillared open
hall (painted pavilion) in front of it; granite enclosure walls (painted stripes); the **Darshana Pushkarini** lies right
opposite the entrance, "one of the largest temple tanks in the state", with stepped edges; the vimana (**Utpala vimanam**,
several devotional sources; shape in photos: a round white cupola, UNSURE) shows over the wall to the right of the
gopuram. A beehive is worshipped in Abhishekavalli Thayar's shrine (tradition; a 2014 essay by Sriram V notes no
reference to it in the Alvar's hymns, so it may be later). History: Medieval Chola foundation (late 9th c) with
Thanjavur Nayak additions.
**Then vs later.** The Alvar sang the temple, so a shrine stood. Later, leave out: the 5-storey gopuram, the entrance
pavilion, Nayak halls, painted stripes, electric light.
**How to draw it.** The great stepped tank fills the foreground; across the water a granite wall with **one 3-storey
gopuram** (5 finials, wagon roof, guardians at the door) on the axis, and the vimana's cupola rising behind; palms
reflected. The honeycomb hangs under a cornice of the gopuram base or inside the shrine. This replaces v1's plain door
under a sloping roof and its bulbous dome.

### 3.4 thiruvindalur: Parimala Ranganatha (Mayiladuthurai)
**Today.** Near the Kaveri at Mayiladuthurai; **east facing**; **five-storey rajagopuram**, painted, with a modern
painted entrance arch in front (photo `Parimala_Ranganathar_temple_Thiruindalur_1_.jpg`); three enclosures; Dhvajastambha
mandapa and Garuda mandapa with sculpted pillars (the ten avatars); the reclining Parimala Ranganatha is a 12 ft image of
green stone facing east. Vimana name **Vedachakra** (UNSURE); tank name **Indu Pushkarini** (UNSURE).
**Then vs later.** Only Thirumangai sang this temple; a shrine stood. Later, leave out: the 5-storey gopuram, the entrance
arch, the sculpted halls, electric light.
**How to draw it.** The scene is the shut doors at dusk, so draw the **granite base storey of a 3-storey gopuram** close
up: moulded plinth, flat pilasters, Jaya and Vijaya in niches either side, the tall rectangular doorway with a stepped
granite frame, heavy studded timber doors shut, lamplight in the gaps; above, the receding storeys and the wagon roof
with its finials dark against the dusk; the vimana's cupola just showing over the wall.

### 3.5 thiruninravur: Bhaktavatsala Perumal (near Chennai)
**Today.** Tiruvallur district; Bhaktavatsala Perumal and Ennai Petra Thayar. Wikipedia: built by the Pallavas in the late
8th century (marked "to be verified"), with Chola and Vijayanagara additions; **rajagopuram of four storeys** (Wikipedia;
the photo `Thirunindravur_2_.jpg` looks like five, cream-painted, UNSURE) with a four-pillared pavilion in front; a granite
wall encloses all the shrines and two bodies of water; vimana **Srinivasa (Utpala) vimanam** (several devotional sources;
its cupola shape: UNSURE, no clear photo found; the domed structure in `Tirunindravur2.jpg` is captioned as the temple
car, not the vimana); tank **Varuna Pushkarini** (devotional sources). A large irrigation lake beside the town: UNSURE.
**Then vs later.** If the Pallava date is right, the temple was new or nearly new when the Alvar came. Later, leave out:
the 4/5-storey gopuram and its pavilion, Vijayanagara additions, painting.
**How to draw it.** A small Pallava temple on the flat Tondai plain: granite wall, **a 2-storey gopuram** with its doors
shut at evening, lion-based pilasters, vimana of 2 storeys with a round cupola over the wall; the Alvar's party walking
away along a tank bund.

### 3.6 thirukkadalmallai: Sthalasayana Perumal (Mamallapuram) and the Shore Temple
**Today.** **Sthalasayana Perumal** (in the town): "the Vijayanagara king Parankusa shifted the temple to its current
location away from the shore" in the 14th century; an **unfinished granite-base gopuram** at the entrance and a
**rajagopuram of the 15th to 16th century, five or seven storeys** (blogs say five, Wikipedia says seven: UNSURE); two
precincts; on the axis a dhvajastambha, bali-pitha, lamp pillar and Garuda mandapa; vimana **Gaganakriti vimanam**
(Wikipedia infobox); tank **Pundarika Pushkarini** outside the temple. **Shore Temple** (c. 700 to 728, Rajasimha): finely
cut granite; the east-facing main shrine is a **five-storey** tower about 18 m high on a 15 m square platform; a smaller
**two-storey** shrine behind it; both have **octagonal cupolas on round necks**, each storey with overhanging eaves;
between them the oldest, smallest shrine, a reclining Vishnu; walls divided by pilasters on rearing lions; the enclosure
wall is topped by seated Nandis; "the entrance is through a transverse barrel vault gopuram".
**Then vs later.** The Shore Temple was new in the Alvar's time; the town temple and its gopurams are 14th to 16th c.
**How to draw it.** The Shore Temple as built, sharp and new, at the surf's edge at dawn; frame the Vishnu shrine; the
two octagonal-capped towers in the background; if a gateway shows, the low barrel-vaulted gopuram in the enclosure wall;
keep the Nandi figures out of frame (research §2.13 open question). No Sthalasayana gopuram.

### 3.7 thirunaraiyur: Nachiyar Koil (Srinivasa and Vanjulavalli)
**Today.** Near Kumbakonam. **Five-storey rajagopuram on the east, about 23 m** (75 ft); through it a **sixteen-pillared
hall** (Neenila Mutram) with the flagstaff and bali-pitha one behind the other and a small Garuda shrine on the axis; the
**sanctum is raised (madakkoil) and reached by a flight of 21 steps**; the famous **Kal Garuda** in its own shrine; a
hundred-pillared hall (wedding festival) and a spring hall (Vasantha mandapa) by the garden of the magila tree. Vimana
name: UNSURE (Srinivasa or Hema vimanam in some listings). Tank name: UNSURE.
**Then vs later.** Tradition: built by the early Chola king Kochengat (praised by the Alvar himself), so the raised
sanctum belongs to the story. Later, leave out: the 5-storey gopuram, the hundred-pillared hall, Vijayanagara additions.
**How to draw it.** A **3-storey gopuram** on the east; inside, the sanctum on a high moulded base of granite and brick
with a steep straight flight of steps, a 2-storey vimana with a cupola above it; dark, lamp-lit sanctum at the top.

### 3.8 kanchipuram: Varadaraja (Hastigiri), Vaikunta Perumal (Paramesvara Vinnagaram), Kailasanathar
**Varadaraja today.** The main sanctum faces **west** and is entered through a **7-storey western rajagopuram, about
40 m**; "the eastern gopuram is taller than the western" (height UNSURE; research §2.8 gives 40 to 55 m); the sanctum
stands on the **Hastigiri hillock**, reached by steps; its vimana is the **Punyakoti vimanam** (confirmed), the Thayar
shrine's the Kalyana Koti vimanam; 32 shrines, 19 vimanas, 389 pillared halls, the 16th-century hundred-pillar hall, the
1532 Thulabara mandapas; tank **Anantha Theertham** (the Athi Varadar image is kept under its water). Chola renovation
from 1053. **Then:** a shrine on a rocky hillock (sung by Bhoothathalvar, Peyalvar and Thirumangai). **Later, leave out:**
both rajagopurams, the halls, the outer enclosures, the temple car.
**How to draw Varadaraja.** A low rocky hillock with a small stone sanctum and a 2 to 3 storey vimana on top, steps cut up
the rock, a granite wall with a **3-storey gopuram** at the foot, a stepped tank below.
**Vaikunta Perumal today.** Built by Nandivarman II (8th c), granite with sandstone; the **three-storeyed vimana** has three
sanctums stacked one above another (seated, standing and reclining Vishnu), "three concentric squares ... the top layer
closed by a finial"; stepped pyramidal roof; a drainage moat round the vimana base; a **cloister of lion pillars** whose
walls carry the reliefs of Pallava history; now bare stone (originally plastered and painted; murals survive). Cupola
shape: UNSURE (square or octagonal; see `kanchipuram-vimana-*.jpg`). **Then:** exactly what the Alvar saw and praised,
brand new. **How to draw it:** as built, with fresh lime plaster and soft painted colour, the vimana the tallest thing,
lion-pillared cloister; entrance gopuram small (whether the present entrance is original: UNSURE).
**Kailasanathar** (c. 700 to 728): sandstone on a granite footing; four-storey square pyramidal vimana; a ring of small
shrine cells along the inner face of the wall; the front wall with eight small shrines and a **small entrance gopuram**
completed by Mahendravarman III, plastered, with a barrel-vaulted crown. The best surviving model of an 8th-century
royal temple front. Shaiva: architecture only.

### 3.9 uthamar-koil: Purushottama Perumal (Uthamar Koil / Bhikshandar Koil, Trichy)
**Today.** On the north side of the Kollidam near Srirangam; a temple of the three deities (Vishnu, Shiva, Brahma);
granite wall; the tank (**Kadamba Theertham**) lies outside the main gateway; a travel guide notes it "does not have huge
gopurams"; the street entrance is a flat painted facade (photo `Uthamarkovil_4_.jpg`); the vimana is an **oblong,
wagon-roofed** type, the **Udyoga vimanam "with five kalasams"** (devotional source; photo `Uthamarkoil1.jpg`, painted).
Wikipedia dates the temple to "Medieval Cholas of the late 8th century" (muddled; UNSURE).
**How to draw it.** A small temple across the Kollidam sand: granite wall, **a 2-storey gopuram**, and the oblong
wagon-roofed vimana with its row of five finials; Srirangam across the river in its "during" state.

### 3.10 thirukkurungudi: Vaishnava Nambi
**Today.** About 7.5 ha, five enclosures; the **rajagopuram is 34 m** (110 ft), **five storeys** (Wikipedia), painted
terracotta-red in the photo; Wikipedia also mentions "a flat entrance tower" (probably an unfinished or flat-topped
gateway: UNSURE); a long enclosure wall among coconut palms; Nayak halls with sculpted pillars, Virabhadra columns of the
early 1500s; set against **Mahendragiri**; vimana name **Panchakethaka** (UNSURE). Earliest inscription 10th c.
**Then vs later.** A smaller temple in the Alvar's time. Leave out: the 34 m gopuram, Nayak halls, the outer enclosures.
**How to draw it.** Green paddy against forested blue mountains; a small walled temple with a **3-storey gopuram** and the
vimana above the wall; stillness.

### 3.11 sweta-pushkarini: Annan Koil (Srinivasa Perumal, Thiruvellakkulam)
**Today.** A **three-storey rajagopuram**; a single enclosure in a rectangular granite wall; the tank lies **opposite the
gopuram**; shrines for Perumal, Nachiyar, Nammalvar and Manavala Mamunigal. The tank photo `Annan_Perumal_Kovil1.jpg`
shows lily pads and a small square platform in the water (a ruined central pavilion? UNSURE). Vimana name UNSURE
(Tattvadyotaka in some listings).
**How to draw it.** The lily tank in front; across it a small temple facing the water, **a 2-storey gopuram**, the
vimana's cupola behind; moonlight or dawn (research §1.5).

### 3.12 sirkazhi: Thadalan (Thrivikrama, Kazhicheerama Vinnagaram) and the Brahmapureeswarar (Sambandar's temple)
**Thadalan today.** "Large concentric walls" and a **three-storey rajagopuram** (Wikipedia; the photo
`sirkazhi-gopuram-1.jpg` shows a weathered, largely unpainted gopuram that looks taller than three storeys: UNSURE); the
vimana has a round cupola with one finial (`sirkazhi-vimana-1.jpg`); tank **Chakra Tirtham** behind the shrine; vimana
name **Pushkala vimanam** (Dinamalar listing; UNSURE). Tradition: the Alvar built this temple for the image the old woman gave him.
**Brahmapureeswarar / Sattainathar today.** A large Shaiva complex with high enclosure walls and **two seven-storey
gopurams** on the outer walls; three shrines on three levels: Brahmapureeswarar on the south bund of the tank, Toniappar on
a raised mound, Sattainathar on an upper floor reached by steps; a big stepped tank (photo `Sattainathar_temple_14_.jpg`).
**Then vs later.** Sambandar (7th c) sang this temple, so a shrine stood; the Thadalan temple does not yet exist at the
meeting (the image is in the old woman's house). Leave out: the 7-storey gopurams.
**How to draw it.** If Sambandar's temple shows: a granite wall with **a 2 to 3 storey gopuram** beside a large stepped tank,
no Nandi, linga or other Shaiva markers. If the Alvar's new Thadalan temple is ever shown: small, with a 2-storey gopuram.

### 3.13 captivity-temple: the temple where Neelan is held
**Which temple:** not named in the script, and none of our sources names it (research §2.7; one devotional site says only
that the king held him "in a Perumal koil"). UNSURE.
**Today's gita** draws a lonely stone temple on a granite rock with "no gateway tower" (Narttamalai model), and flags two
round-arched niches as an error.
**How to draw it under the new rule.** Keep it small but unmistakably Dravidian: square vimana of 2 storeys with pavilion
parapets, a neck with four horseshoe gable windows, an octagonal or square cupola and **one** finial; rectangular niches;
flat-roofed hall on square pillars. Because the director said the gopuram note "applies for all temple shots", consider
adding a low granite enclosure with **a small 1 to 2 storey gopuram** (3 finials) where the torches burn; director's call.

### 3.14 thirukkannapuram: Sowriraja / Neelamegha Perumal (if added)
**Today.** Near Nagapattinam; a **seven-storey rajagopuram about 30 m**; a second gateway tower of 18 m inside; the complex
measures 96 x 64 m; the **Nityapushkarini**, the largest of four tanks (140 x 126 m), lies right opposite the temple;
vimana **Utpalavataka** (devotional source; UNSURE); Chola with Thanjavur Nayak additions. Legend: the temple once had
seven enclosures reaching to the sea.
**How to draw it.** A montage plate: the huge tank in the foreground reflecting **a 3-storey gopuram** and the vimana
behind it; flat delta, palms, sea light.

---

## 4. Reference photos saved for this note

39 new files.

- **_period-anchors/** (6)
  - `anchor-vaikunta-perumal-lion-cloister-1956.jpg` (Public domain; Photo Division, Government of India): ANCHOR (8th c.): Vaikunta Perumal cloister, 1956 (PD): a row of Pallava pillars standing on seated lions under a flat stone roof with a curved eave: t...
  - `anchor-kailasanathar-entrance-gopuram.jpg` (CC BY-SA 4.0; Nandhinikandhasamy): ANCHOR (c. 700-728, the Alvar's century): Kailasanathar, Kanchi, front: the small entrance gopuram in the middle of the front wall (one low storey und...
  - `anchor-kailasanathar-vimana.jpg` (CC BY-SA 4.0; Swaythaa.b): ANCHOR (c. 700-728): Kailasanathar vimana close up (file is titled "Gopram" but shows the vimana): walls with pilasters on rearing lions, receding sto...
  - `anchor-thanjavur-keralantakan-gopuram-1010.jpg` (CC BY-SA 4.0; Anupam Mukherjee): ANCHOR for the growth of gopurams (1010 CE, imperial Chola, two centuries after the Alvar): Thanjavur's outer entrance gopuram, five storeys, about 30...
  - `anchor-thanjavur-rajarajan-gateway-guardians.jpg` (CC BY-SA 4.0; MADHURANTHAKAN JAGADEESAN): ANCHOR (1010 CE): Thanjavur's inner gopuram (Rajarajan tiruvasal) base storey: the rectangular doorway in a moulded granite base flanked by giant door...
  - `anchor-AVOID-madurai-nayak-south-gopuram.jpg` (CC BY 3.0; Ilya Mauter): AVOID / CONTRAST (16th c. Nayak, about 52 m): the Madurai south gopuram, the tall, brightly repainted many-storeyed tower that people picture today. S...
- **kanchipuram/** (6)
  - `kanchipuram-gopuram-2.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Varadaraja temple, an inner whitewashed gopuram with its finial row, the gilded flagstaff and a gilded pavilion on the axis (all later than the A...
  - `kanchipuram-sanctum-wall-1.jpg` (CC BY-SA 3.0; Ravindraboopathi): NOW: Varadaraja temple, outer walls of a sanctum in bare granite: moulded base bands, flat pilasters, rectangular niches under small cornices, curved ...
  - `kanchipuram-vimana-2.jpg` (CC BY-SA 4.0; Ravichandran KP): ANCHOR (8th c.): the same vimana in colour, seen over the cloister wall of dressed sandstone blocks: scale of vimana against enclosure; surfaces now b...
  - `kanchipuram-gopuram-1.jpg` (CC BY-SA 3.0; రహ్మానుద్దీన్): NOW: Varadaraja temple rajagopuram (Vijayanagara era, about 40 m, 7 storeys), whitewashed: form reference only; it did not exist in the Alvar's time (...
  - `kanchipuram-gopuram-3.jpg` (CC BY-SA 3.0; Ravindraboopathi): NOW: a Varadaraja temple gopuram in bare grey stucco and stone with a small pillared pavilion with a cupola in front: shows the true gopuram build and...
  - `kanchipuram-vimana-1.jpg` (Public domain; Photo Division, Government of India): ANCHOR (8th c., the temple the Alvar himself praised): Vaikunta Perumal / Paramesvara Vinnagaram, 1956 photo (PD): the three-storeyed vimana with its ...
- **sirkazhi/** (3)
  - `sirkazhi-gopuram-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: the Thadalan (Thrivikrama) temple gopuram, weathered and largely unpainted: granite base with doorway, plastered receding storeys with pavilion p...
  - `sirkazhi-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: the Thadalan temple's vimana over its plastered enclosure: square tower, neck with figures, round cupola, one finial; a clear village-scale viman...
  - `sirkazhi-gopuram-2.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: one of the two tall (7-storey) gopurams of the Shaiva Brahmapureeswarar / Sattainathar temple, grey and unpainted: form reference only; far talle...
- **srirangam/** (3)
  - `srirangam-gopuram-1.jpg` (CC BY 3.0; rajaraman sundaram): NOW (form reference): the Vellai (white) gopuram, east side of the 4th enclosure, about 44 m, lime-white and unpainted: shows the true gopuram build (...
  - `srirangam-gopuram-2.jpg` (Public domain; Kurt Boeck): NOW c. 1903 (Kurt Boeck, PD): a Srirangam gopuram before modern repainting, weathered lime and stone; form and surface reference (later and taller tha...
  - `srirangam-gopuram-3.jpg` (CC BY 2.0; Jean-Pierre Dalbéra from Paris, France): NOW: the east gates of successive enclosures in a line, each gopuram a different size: how nested walls each get a gopuram on the axis (the scale ladd...
- **sweta-pushkarini/** (2)
  - `sweta-pushkarini-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Annan Koil (Thiruvellakkulam) vimana: plastered square sanctum with pilasters, a storey with its pavilion parapet, figures at the neck and a roun...
  - `sweta-pushkarini-gopuram-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Annan Koil's 3-storey gopuram wrapped in renovation scaffolding (2015): shows the modest height of a 3-storey village gopuram against the street;...
- **thirukkadalmallai/** (4)
  - `thirukkadalmallai-gopuram-1.jpg` (CC BY-SA 4.0; Benjamín Preciado Centro de Estudios de ): NOW: the Sthalasayana Perumal temple's tall gopuram (15th-16th c, in the town; NOT in the Alvar's time), seen unpainted and weathered grey: good surfa...
  - `thirukkadalmallai-gopuram-2.jpg` (CC BY-SA 3.0; Ssriram mt): NOW: Sthalasayana Perumal temple, gopuram (left, with its row of finials) and vimana (right, cupola with one finial) above the plastered enclosure wal...
  - `thirukkadalmallai-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Sthalasayana Perumal temple, unpainted: left a vimana with a round ribbed cupola on its neck, right a gopuram seen end-on showing the horseshoe g...
  - `thirukkadalmallai-vimana-2.jpg` (CC BY 2.0; Jean-Pierre Dalbéra from Paris, France): ANCHOR (8th c., the Alvar's own time): the Shore Temple's main vimana close up: receding storeys each edged with a parapet of miniature pavilions and ...
- **thirukkannapuram/** (3)
  - `thirukkannapuram-gopuram-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Sowriraja / Neelamegha Perumal temple seen across the Nityapushkarini tank: the 7-storey rajagopuram (about 30 m) and the temple front reflected;...
  - `thirukkannapuram-gopuram-2.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Thirukkannapuram gopurams from inside the precinct (the outer rajagopuram and the 18 m second gopuram), painted; form reference, both later
  - `thirukkannapuram-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: inside the Thirukkannapuram temple: whitewashed shrines with a cupola-topped vimana in the courtyard (identification as the main Utpalavataka vim...
- **thirukkurungudi/** (1)
  - `thirukkurungudi-gopuram-1.jpg` (CC BY-SA 4.0; Niranjan Ramamurthy): NOW: the Thirukkurungudi rajagopuram's granite base storey and doorway seen close (2023 3D-scanning photo): moulded plinth, pilasters, niches, door gu...
- **thirunaraiyur/** (4)
  - `thirunaraiyur-gopuram-1.jpg` (CC BY 3.0; Shankaran Murugan): NOW: the present 5-storey east rajagopuram (about 23 m), painted (later): form reference for base storey, guardian niches and storey rhythm; draw ours...
  - `thirunaraiyur-gopuram-2.jpg` (CC BY-SA 4.0; SARANYAMANIVANNAN): NOW: close view of the same gopuram's upper storeys: the parapet strings of miniature pavilions, stucco figures, central openings and the wagon-roof c...
  - `thirunaraiyur-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: the high granite walls of the raised (madakkoil) sanctum with its tower above at left: the elevated-shrine massing for the samashrayanam scene (i...
  - `thirunaraiyur-steps-1.jpg` (CC BY-SA 4.0; Muralikrishna m): NOW: the flight of steps up to the raised sanctum (the 21 steps); take the steep climb and the stone doorway; IGNORE the steel railings, electric ligh...
- **thiruninravur/** (2)
  - `thiruninravur-gopuram-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: the present cream-painted rajagopuram (Wikipedia says 4 storeys; photo reads 5: UNSURE) with a four-pillared pavilion in front (later); form refe...
  - `thiruninravur-gopuram-2.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: second view of the Thiruninravur gopuram and enclosure wall; pavilion, railings and painting are modern
- **thiruvindalur/** (3)
  - `thiruvindalur-gopuram-1.jpg` (CC BY-SA 4.0; E.Saravanan): NOW: the present 5-storey east rajagopuram, brightly painted (later): use for the base storey, doorway and guardian niches; draw ours at 3 storeys, un...
  - `thiruvindalur-gopuram-2.jpg` (CC BY 4.0; VasuVR): NOW: second view of the Thiruvindalur gopuram (2026 photo); the doorway and base storey for the shut-doors dusk scene
  - `thiruvindalur-vimana-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: a painted vimana with a round cupola and single finial over a shrine inside the temple (main sanctum or a sub-shrine: UNSURE); cupola-on-neck for...
- **uthamar-koil/** (2)
  - `uthamar-koil-entrance-1.jpg` (CC BY-SA 4.0; Ssriram mt): NOW: Uthamar Koil's street entrance: a flat-topped painted entrance block with no tower (later facade). Under the new rule our film gives it a small 2...
  - `uthamar-koil-vimana-1.jpg` (CC BY-SA 3.0; Mohan Krishnan (talk)): NOW: Uthamar Koil vimana, painted (colours modern): the OBLONG WAGON-ROOFED vimana type, with big horseshoe gables carrying lion-face (kirtimukha) mas...

No new photos for: **thiruvali-thirunagari** (no better free photos on Commons; the existing `Thirunagari1-4.jpg` and `Thiruvali1.jpg` already show both gopurams and both vimanas), **thirukkannamangai** (Commons has only the tank views already saved, `Thirukannamangai1/2/4.jpg`, plus 400 px snapshots; no close photo of the gopuram or vimana: UNSURE what the vimana cupola looks like), **captivity-temple** (temple not identified). Licences: all Wikimedia Commons, CC BY, CC BY-SA or public domain; credit the author if any image is ever shown publicly. Every entry (URL, licence, author, why) is appended to that folder's `sources.txt` under a dated header; no existing line was changed. Files over 1280 px were taken as 1280 px Commons thumbnails; all are under 3 MB.
