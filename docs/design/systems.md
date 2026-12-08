# Supporting Systems

Economy, intelligence, the State Archive, the military, great power posture, narrative presentation,
AI, endings and technical constraints. Numbers are starting values for tuning.

---

## 1. Economy and reconstruction

### 1.1 Treasury
A lightweight budget in **million leva**, on top of HOI4's factory economy (not replacing it).

| Variable | Start (tune in Phase 3) |
|---|---|
| `BUR_treasury` | 150 |
| `BUR_debt` | 900 (reparations and war loans) |

**Monthly income:** taxes (scaled by civilian factories and stability), tobacco exports, rose oil,
Arsenal sales, uranium payments (secret while VII-M runs), foreign aid and credits.
**Monthly expenditure:** the army (per division, plus the hidden reserve), reconstruction programmes,
bread and fuel subsidies, debt service, intelligence, the Royal Household, reparations (until 1955).

**Balance effects** (dynamic modifier): a surplus gives political power and stability; a deficit adds
debt; high debt raises interest and lowers stability; insolvency triggers a crisis chain (default,
foreign bailout with strings from East or West, austerity votes, the Rila Fund as a temptation).

### 1.2 War damage and reconstruction
Every Bulgarian state starts with a damage tier (state modifier): **Ruined** (Sofia, Kazanlak,
Pernik), **Damaged** (Plovdiv, the 1945 front in Thrace, Kardzhali), **Stripped** (the north: lightly
damaged, emptied by requisition), or none. Reconstruction programmes (decisions per region) cost
Treasury and time and remove or reduce the tier, add infrastructure and factories, and create jobs
(Unrest down) and patronage (Corruption up, unless the Civil Service Act passed).

### 1.3 Trade routes and the blockade
Five routes, each **Open**, **Throttled** or **Closed**, set by relations and events:

| Route | Controlled by | 1954 status |
|---|---|---|
| Danube | USSR and Romania (Danube Commission) | Throttled |
| Black Sea (Burgas, through the Straits) | Turkey (Straits), USSR (fleet) | Throttled |
| Edirne rail ("the lifeline") | Turkey | Open |
| Yugoslav corridor (Tsaribrod–Niš) | Yugoslavia | Open (throttled during Pirin tension) |
| Aegean outlet | Greece | Closed (opens only through a free zone or a war) |

Effects: resource import capacity, consumer goods burden, export income, aid deliveries. Sanctions
after an unrecognised annexation close routes.

### 1.4 Land and agriculture
Land policy is a law with variants: status quo smallholding, land reform (redistribution of large
estates and Church land with compensation), cooperative promotion, voluntary collectivisation, forced
collectivisation (Marxist-Leninist only; shown with its human cost: resistance, flight to towns, harvest
falls), agro-industrial complexes (Technocracy). Harvests are random with policy modifiers and drive
Unrest, Agrarian popularity and Treasury.

### 1.5 The Arsenal
The Kazanlak Arsenal sells surplus and refurbished weapons. Contracts arrive as events from buyers
(colonial powers, independence movements, Middle Eastern and Latin American governments, insurgents).
Each contract: money, influence shifts with the buyer's patrons, scandal risk, and **Arsenal
Reputation** (a hidden value that makes future Western or Non-Aligned diplomacy harder or easier).
A path can nationalise, regulate (the Arsenal Export Act), expand or shut down the trade.

### 1.6 Uranium (Buhovo)
Output per month (secret). Uses: deliveries under VII-M (until 1957 unless renewed), sale to the West,
stockpiling (adds to the Rose Reserve), a domestic research reactor (Era II–III), a power reactor (Era
III–IV), and the nuclear question (Era IV; see §4.4). Every use moves great power
posture once it becomes known.

## 2. Intelligence

### 2.1 Bulgaria's services
- **Second Bureau** (General Staff): foreign and military intelligence; loyal to the army.
- **Directorate of Public Security** (Interior Ministry): domestic security; loyal to whoever holds
  the Interior Ministry.
- Paths can merge them into a single State Security (authoritarian and communist paths), put them under
  parliamentary oversight (democratic paths), or abolish the political police (libertarian path).

### 2.2 Resources
- **Agents** (capacity, grows with budget and focuses), **Budget** (Treasury), **Network strength**
  per target country (0–100).

### 2.3 Foreign networks inside Bulgaria
Seven services (Soviet, CIA, MI6, UDBA, Greek, Turkish, Romanian) with network strength 0–100. Strong
networks raise their power's influence, make its events more effective (leaks, sponsored coups,
assassinations of NPC targets by NPC actors), and can steal Bulgaria's secrets (including the Archive's).

### 2.4 Operations (decisions with timers, costs and success chances)
**Domestic:** counter-intelligence sweep (against one network); surveillance (reveals a party's or
conspiracy's intentions); infiltration (of a conspiracy; slows it and gives warning); turning an agent
(a double agent feeds disinformation; exposure risk); protecting a witness; raids (arrests need
evidence, otherwise they backfire); investigations (mystery rungs).
**Abroad:** build network; steal documents (Archive unlocks, war plans); political support for
movements in contested regions (money, press, legal aid; armed support is possible but costly and
condemned); sabotage of military targets; radio and propaganda; smuggling routes (bypass a closed trade
route); extraction (defectors, witnesses such as Dr Tsonchev); sowing discord inside the Balkan Pact.
**Not available:** operations targeting civilians.

### 2.5 Exposure
Failed or discovered operations create diplomatic incidents, influence loss and Assembly scandals.

### 2.6 GUI
A decision category with a scripted GUI: networks map (foreign networks inside Bulgaria and Bulgarian
networks abroad), active operations with progress, agents and budget.

## 3. The State Archive

- **Data:** an array of unlocked document IDs; per document: title, category, date, source line,
  full text (localisation, multi-paragraph), related mystery, read flag.
- **GUI** (top bar button): a library list filtered by category or mystery, a reader panel with
  scrolling text, a "new document" notification, and an **evidence board** per mystery showing which
  rungs are reached and which documents support them.
- **Sources:** events, intelligence operations, focus completions, character arcs, raids, defections,
  path-specific openings of archives (the Ruse People's Courts, the martial law registers).
- **Catalogue:** `docs/lore/secrets.md`. Target about 30 documents in Phase 3, about 80 by Phase 6.

## 4. Military and technology

### 4.1 Bulgaria's forces, January 1954
- **Official army** (within the 65,000 ceiling): four mountain divisions (Rila, Pirin, Balkan,
  Rhodope), two infantry divisions, the Royal Guard brigade, one armoured brigade (Panzer IV, StuG III,
  captured T-34-85), frontier brigades; a small air force (piston fighters, a few trainers); a coastal
  flotilla at Burgas.
- **Hidden reserve** (about 45,000): Labour Service battalions, the Border Guard, the Forest Guard.
  Can be converted into combat units at an Armistice Exposure cost.
- **The Mountain Caches:** an equipment stockpile (about 140 armoured vehicles, 600 guns and mortars,
  small arms for 200,000) unlocked by decision or by whoever controls the register.
  **Built in 0.2 (D-018)** as a minigame window: six networks, each with stock and Commission suspicion;
  *draw* (equipment now, Exposure and suspicion up), *disperse* (political power, suspicion down),
  *seal* (cheaper, but nothing can be drawn for six months). Every few months the Inspectorate picks the
  most suspicious network and announces it three weeks ahead; the player can guide the inspectors,
  lean on Barinov or ask London, at a price. A find seizes depots and raises Exposure. Canon:
  `docs/lore/arsenal_and_caches.md`. Armour stays in the caches until a later milestone.
- **Equipment mix:** German (Mauser rifles, MG 42, Pak 40, 105 mm howitzers), captured Soviet
  (PPSh, T-34-85, 76 mm guns), captured British (Bren guns, some armour), Czech and Italian leftovers;
  post-war purchases from Sweden and Switzerland (Bofors anti-aircraft guns, trucks).

### 4.2 Neighbours, January 1954
- **Yugoslavia:** pre-1948 Soviet equipment plus American aid (M4 and M47 tanks, F-84G jets).
- **Greece:** American aid (M47, F-84G), British leftovers; mountain-hardened army.
- **Turkey:** American aid (M47, F-84G, F-86), a large conscript army.
- **Romania:** Soviet equipment (T-34-85, SU-76, MiG-15); Soviet troops present until 1958.
- **The Free Territory of Pirin:** a Commission gendarmerie of a few battalions.

### 4.3 Cold War technology (built in milestone 4.0)
**Started in 0.2 (D-018):** small arms (three generations), anti-tank (recoilless rifles, wire-guided
missiles), air defence (radar-directed guns, man-portable missiles), post-war howitzers and rocket
launchers. Bulgaria gets them through the **Kazanlak Design Bureau** window (one project at a time,
10/14/18 points a month by funding, the Haemus Doctrine and the mountain signals net as non-equipment
projects). Everyone else gets them by date (`BUR_coldwar_tech_grants`). The other rows of the table
below are still milestone 4.0.

**Approach:** keep vanilla mechanics and equipment archetypes; grant 1945-level vanilla technologies
at start (country-appropriate); add Cold War tiers from 1950 to 1975 with new equipment and named
variants. **No designers** (D-013): every piece of equipment is a fixed archetype, so the game plays
the same with or without DLC. Phase 1.1 checks how vanilla equipment behaves when the owner's DLC is
active, so that the 1945 baseline is identical for all players.

| Area | Generations (examples, for flavour and naming) |
|---|---|
| Small arms | Semi-automatic rifles (1950) → first assault rifles (1955) → second-generation (1965) |
| Support weapons | Recoilless rifles → first ATGM (1961) → second-generation ATGM (1972) |
| Artillery | Post-war howitzers → self-propelled guns → multiple rocket launchers (1963) |
| Air defence | Radar-guided guns → first SAMs (1957) → man-portable SAMs (1968) |
| Armour | Late-war mediums → first-generation main battle tanks (1955) → second generation (1962) → third (1973) |
| Mechanised | Wheeled APCs (1952) → tracked APCs (1960) → infantry fighting vehicles (1967) |
| Helicopters | Represented as support companies: transport (1956), assault (1965) |
| Air | First-generation jets (1950) → supersonic (1957) → multirole (1965) → fourth-generation prototypes (1975) |
| Navy | Patrol and torpedo boats → missile boats (1960) → corvettes |
| Electronics | Radar, computing (1960), command systems (1970) |
| Nuclear | Research reactor (1958) → power reactor (1966) → fuel cycle (1970) → threshold capability (1974) |

**Doctrines:** Bulgaria's unique **Haemus Doctrine** (mountain defence, pass fortification, the
redoubt), Soviet deep operations in the nuclear age, NATO forward defence, Total People's Defence
(1969, Yugoslav-style territorial defence), counter-insurgency.

### 4.4 The nuclear question (D-017)
| Stage | Requirements | Paths | World reaction |
|---|---|---|---|
| Civilian programme under safeguards | Research reactor; agreement with the international agency (from 1957) | All | Small Western Influence gain; both blocs watchful |
| Threshold capability | Rose Reserve (or Buhovo output kept back), power reactor, fuel cycle, a weapons design bureau | Royal Authoritarianism, Military Junta, National Conservatism, National Communism, Technocracy, Fascism | Posture of both blocs rises sharply once discovered; sanctions; the Commission powers demand inspection |
| Device and test | Threshold capability plus a sub-ideology of the extreme set: Colonels' Regime, Authoritarian Nationalism, Patriotic Socialism, any Fascist sub-ideology | Those sub-ideologies only | Both postures jump to Intervening; ultimatum chain; catastrophe or a deterrent standoff |

- The engine's nuclear bombs are never produced for Bulgaria, and scripted AI never uses them against
  populated places. A Bulgarian device is a political fact (deterrence, crisis, sanctions), not a
  button.
- Nuclear war, if it comes (the Varna Crisis gone wrong, a test answered by a strike), is a scripted
  catastrophe ending (D-016), told through its consequences.

## 5. Great power posture

For the USSR and for the West, a posture value (0–100) is recomputed monthly:
- **Inputs:** that bloc's influence; the other bloc's influence; Bulgaria's alignment and treaties;
  Armistice Exposure; uranium deals and their exposure; recent provocations (expulsions, missile and
  lease disputes, wars against its clients); Bulgaria's regime (ideological sympathy or hostility).
- **Bands:** Courting (0–20), Watchful (20–40), Pressuring (40–60), Threatening (60–80),
  Intervening (80–100).
- **Effects by band:** offers and credits (Courting); demands (Pressuring); ultimatums, trade route
  closures, network surges and sponsored conspiracies (Threatening); volunteers, blockade, invasion
  (Intervening, always after an ultimatum).
- **UI:** a panel in the Assembly screen shows each posture, its band and its top three drivers.

## 6. Presentation

### 6.1 Superevents
One reusable window (`BUR_superevent_window`, a scripted GUI) shows every superevent: a 900 × 420
picture, the headline, the place and date, a short quote with its attribution, a context paragraph of
up to five lines and one button. A superevent is **one entry of data** in `tools/gen_superevents.py`
and one picture: the generator writes its effect (`BUR_superevent_<key>`), its localisation, its
picture in the window and a debug preview decision. Since 0.8 there are 34 (`gen_superevents.py
--report` lists them): the five of the Regency already called by content (the opening, the Tsar's
death, the funeral, the first cache, the ships at Varna), and 29 written ahead of the content that will
call them: the coming of age, the end of the monarchy, the civil war and its end, one per ideology
taking power, the start and end of each Balkan war and of a Soviet intervention, and every ending.

Rules: quotes come from fictional characters and documents, or from Boris III (D-014); no other real
person is quoted. Each context paragraph says what happened and what it starts, as every event does.
The fascist superevent is told by a victim of the Legion. Simeon II's exile is told with dignity.
Pictures stay placeholders (stamped "PROVISIONAL" and labelled with the key) until the owner's art
arrives; each has a prompt in `docs/ART_PROMPTS.md`.

**Debug previews:** start the game with `-debug`; the decision category "Debug: Superevents" (visible
only then) holds one decision per superevent that shows its window to that player and changes nothing
else.

### 6.2 News events
What the world's press says, often different from what the player knows. Each major Bulgarian event
gets a news event for other countries and a Bulgarian press reaction.

### 6.3 Loading screens
Replacement loading tips: about 60 short in-world lines (fictional voices, Archive snippets, facts of
the timeline). Custom loading screen art (placeholder until supplied).

### 6.4 Music and sound
Optional; listed as assets. No copyrighted music.

**Superevent sting (0.8):** a 3.4-second cue synthesised by `tools/gen_sound.py` (a low drum stroke, a
struck bell and a slow A-minor swell; original, no samples), shipped as
`sound/BUR_superevent_sting.wav`. It is **not yet played**: a sound must be defined in a file under
`sound/` before `scoped_sound_effect` can play it, and that file's format has not been matched to a game
file. When it is, set `SOUND_VERIFIED = True` in `tools/gen_superevents.py`, add the definition and
re-run the generator: every superevent then plays it for each human player.

## 7. AI

- **Bulgaria (AI-controlled):** weighted choices; most likely outcome a constitutional monarchy, then a
  junta, then an agrarian government; rare outcomes possible.
- **Neighbours:** AI strategies for garrisons, fortification of passes and contested states, alliance
  behaviour (Balkan Pact, Warsaw Pact), scripted responses to Bulgarian mobilisation.
- **Great powers:** the posture system (§5) and scripted interventions.
- **War AI:** front and garrison tuning for mountain terrain; tested in Phase 5.
- **Rest of the world:** light AI strategies and historical event triggers so the Cold War follows its
  course unless disturbed.

## 8. Endings

- **Evaluation** (on 31 December 1976, or on a collapse trigger): ruling ideology and form of state;
  territory and Integration; alignment and posture; Treasury and debt; the six meters; the mystery's
  outcome; the Armistice's fate; the nuclear question.
- **Presentation:** epilogue events per major character ("What became of them"), an ending superevent,
  and **the sealing of the Archive** (a summary of what the player uncovered and what stayed hidden).
- **Sandbox:** the game may continue afterwards with no further scripted content.
- **Early endings (D-016):** Soviet occupation; destruction of the royal state in a civil war (the
  player's side loses and no successor regime continues the story); nuclear catastrophe. Each is
  preceded by a warning event and a last-chance choice with a tooltip stating that the campaign can end.
  A game-over plays its own epilogue, seals the Archive, and offers sandbox continuation.

### 8.1 First early ending: Soviet occupation (0.7, `events/BUR_crisis.txt`)

- **Pretext** (`BUR_soviet_pretext`): Eastern Influence above 74, and either Public Unrest above 69 or
  Army Loyalty below 26. Checked monthly (`BUR_crisis_monthly`, on_monthly_BUL) once the Tsar is dead.
  The earliest note can come in March 1954. None comes while a crisis, mission, cooldown or ending is
  in place.
- **The warning** (`BUR_crisis.1`, Ambassador Gusarov's note): accept a Soviet security mission; ask
  the Armistice Commission to examine the claim (−50 political power, Western Influence +5, Moscow
  looks again in 60 days); or refuse (Eastern Influence −5, Army Loyalty +5, Moscow looks again in 30
  days). The refusal's tooltip already says that refusing the final note ends the campaign.
- **The check** (hidden `BUR_crisis.9`): if the pretext still holds, **the last chance**
  (`BUR_crisis.2`, the final note); if not, Moscow lets the note lapse (`BUR_crisis.5`, Royal Prestige
  +5) and sends no new note for 365 days.
- **The security mission** (accepted at either note): the spirit `BUR_soviet_security_mission`
  (stability +5%, political power −10%), Eastern Influence +15, Western Influence −10, Royal Prestige
  −10, Army Loyalty −5, Unrest −10. No further notes while it stands. Accepting at the final note costs
  5 more Royal Prestige.
- **The ending** (refusing the final note): `BUR_crisis.3` seven days later, superevent 5 ("The Ships
  at Varna"), the global flag `BUR_ending_soviet_occupation`, the country flag `BUR_game_over`, the
  spirit `BUR_soviet_occupation` (stability −10%, political power −25%) and, if the USSR exists, Bulgaria
  becomes its puppet. The epilogue `BUR_crisis.4` ("What Became of Them") says how far the investigation
  of the Tsar's death had come (`BUR_GetSovietEndingTruth`, by `BUR_investigation_rung`) and lets the
  player continue as a sandbox. Simeon II goes into exile without abdicating; he is not harmed.
- **Still to do:** the Archive's sealing summary, and the two other early endings (civil war,
  nuclear catastrophe).

## 9. Technical constraints and conventions

- **Performance:** no monthly `every_country` loops; the political pulse runs on `BUL` only; foreign
  posture is computed only for the USSR and the West; arrays are bounded (240 seats, 18 parties,
  ~100 documents).
- **Determinism:** randomness only where it matters (rebels, harvests, operation results), and
  predictions are always shown.
- **Saves:** every system stores state in variables and flags on `BUL` (or on the scope that owns it)
  so that saves remain consistent.
- **Compatibility:** none with other total conversions. Mod order is irrelevant.
