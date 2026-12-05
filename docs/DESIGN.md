# IRON ROSE — Design Document

Status: **Phase 0 draft, awaiting owner approval.**
Detailed specifications live in `docs/design/`. Canon lives in `docs/lore/`. This document is the map
of both and the place where design decisions are logged (§18).

---

## 1. Vision

A political thriller set in a neutral, armed, wounded Bulgaria between 1954 and 1976. The player
inherits a state whose Tsar has just died, whose Assembly has a majority of one, whose army hides
tanks in monasteries, whose uranium was secretly sold to Moscow while London paid to stop it, and whose
borders were drawn by four foreign powers in a monastery refectory. Every choice is a trade. The game
asks what the player is willing to become to keep Bulgaria alive, and what kind of Bulgaria survives.

## 2. Pillars

1. **Politics is the gameplay.** The National Assembly, coalitions, the army and the great powers are
   the main battlefield. Most crises are won or lost before a shot is fired.
2. **Morally grey, never cynical.** Every faction has a case and a crime. The game shows consequences
   honestly, including the human cost of the player's own choices.
3. **A mystery worth solving.** The death of Boris III and the secret of Protocol VII run through the
   whole campaign and change the politics when they surface.
4. **Small country, great powers.** Bulgaria cannot beat the USSR or NATO. It can play them, provoke
   them, survive them, and sometimes outlast them.
5. **Depth over breadth.** Bulgaria gets the content. Every path is a full political story with its own
   tree, events, foreign policy and endings. Nothing ships hollow.

## 3. Scope and assumptions

| Item | Decision |
|---|---|
| Start / end | 1 January 1954 (bookmark "The Regency") / 31 December 1976 |
| Main country | Bulgaria (tag `BUL`), first in the bookmark |
| Supporting actors | Yugoslavia, Greece, Turkey, Romania, Albania, the Free Territory of Pirin, USSR, USA, UK; lighter: France, Italy, West Germany, Egypt, India, China |
| Other countries | Playable on a generic 1954 setup with a shared "Cold War" tree; flagged as unsupported |
| Game version | 1.20.x expected; **verified at the start of Phase 1**; vanilla of that version is the syntax reference |
| DLC | **No DLC required** (D-013). All core systems are scripted GUIs, events and decisions; equipment uses fixed archetypes |
| Language | English, structured so a Bulgarian translation can be added (see §16) |

## 4. Core loop

- **Daily/weekly:** the world moves; events fire; votes are scheduled; intelligence operations progress.
- **Monthly:** the *Political Climate* pulse updates the national meters, ideology popularity, party
  support and great power posture; the Treasury balances; integration progresses in new territories.
- **Per decision:** the player chooses among focuses (political direction), decisions (actions with
  costs), Assembly bills (laws that need votes), operations (intelligence), and event options
  (story choices).
- **Per crisis:** a scripted chain (a coup plot, a vote of confidence, a border incident, a great power
  ultimatum) with a timer, visible stakes and several ways out.

## 5. The political model

### 5.1 Form of state × ruling ideology
Two separate things are tracked:

- **Form of state** (`BUR_form_of_state`): Regency, Absolute Monarchy, Constitutional Monarchy,
  Parliamentary Republic, Presidential Republic, People's Republic, Military Regime, Council
  Federation, Federal Member State.
- **Ruling ideology**: the HOI4 ruling party, one of the 14 ideologies.

Not every ideology fits every form of state (matrix in `docs/design/ideologies.md`). Changing the form
of state is a constitutional event: an oath, a referendum, a Grand National Assembly, a coup, a
revolution, or a civil war. Changing the ruling ideology can be as ordinary as an election.

### 5.2 Fourteen ideologies
Royal Authoritarianism, Constitutional Monarchism, Liberal Democracy, Social Democracy, Agrarianism
(left and right wings), Marxism-Leninism, National Communism, Libertarian Socialism, Christian
Democracy, Military Junta, National Conservatism, Fascism, Technocracy, Federalism (Balkan Federalism).
Each has sub-ideologies, leaders, colours, popularity drivers, a focus branch, unique events, a foreign
policy and at least two endings. Full specification: `docs/design/ideologies.md`.

### 5.3 The National Assembly
A visible 240-seat hemicycle with twelve parties at start, coalition and opposition, laws that need
votes, and the tools of a Balkan parliamentarian: bargaining, bribery, intimidation, elections,
dissolution, a Grand National Assembly, and abolition. Full specification: `docs/design/parliament.md`.

### 5.4 National meters
Six core meters, each 0–100, shown in the Assembly screen and the top bar tooltip:
**Coalition Stability** (renamed *Regime Cohesion* when the Assembly does not govern), **Army
Loyalty**, **Royal Prestige** (becomes *Monarchist Sentiment* in a republic), **Eastern Influence**,
**Western Influence**, **Public Unrest**. Secondary values: Treasury, Corruption, Armistice Exposure,
and investigation progress. Thresholds trigger events and modifiers. Specification:
`docs/design/parliament.md` §6.

### 5.5 Great power posture
For the USSR and for the West (USA and UK together, with British memory as a modifier) a posture is
computed each month from influence, Bulgaria's alignment, Armistice compliance and recent provocations:
**Courting → Watchful → Pressuring → Threatening → Intervening.** Posture unlocks their events (offers,
ultimatums, coups by proxy, volunteers, invasion). The player always sees the current posture and the
reasons for it. Specification: `docs/design/systems.md` §5.

### 5.6 The Rila Armistice as a living treaty
Its obligations are mechanics: the 65,000-man ceiling, the equipment bans, the Rhodope demilitarised
zone, the Varna lease, Pirin's status, permanent neutrality. Violations raise **Armistice Exposure** and
move great power posture. Over the campaign the Armistice can be honoured, renegotiated, quietly
eroded, or repudiated.

## 6. Eras

| Era | Years | Core question | Main systems |
|---|---|---|---|
| I. The Regency Crisis | 1954–1956 | Who rules, and under what constitution? | Regency, Assembly, coups, elections, Simeon's majority, possible civil war, the mystery's first rungs |
| II. Rebuilding | 1956–1962 | What will Bulgaria become? | Path trees, reconstruction, the Pirin plebiscite (1957), VII-M's expiry (1957), the Varna Crisis (1962) |
| III. The Balkan Crisis | 1962–1969 | What is Bulgaria willing to take, and from whom? | Wars and peace conferences, integration, great power intervention |
| IV. Confrontation | 1969–1976 | Can it last? | Lease expiry (1972), the nuclear question, Helsinki (1975), endings |

The Regency Crisis is specified act by act in `docs/design/eras.md`, with the world event timeline.

## 7. Wars and expansion

Contested regions: **Macedonia** (Pirin, Vardar, Aegean), **Thrace** (Western; Eastern on reckless
paths), **Dobruja**, **the Western Outlands**. Wars have causes, build-up, foreign volunteers,
great power intervention thresholds, negotiated peace conferences and aftermaths. New land brings
resistance, autonomy debates in the Assembly, integration decisions and international recognition
problems. There are **no mechanics for ethnic cleansing or atrocities against civilians**. Neutral and
diplomatic paths are fully viable without a single war. Specification:
`docs/design/wars_and_expansion.md`.

## 8. Economy and reconstruction

A lightweight Treasury in leva (income, expenditure, debt), war damage per state with a reconstruction
programme, four trade routes under blockade pressure (Danube, Black Sea and Straits, Aegean, Yugoslav
corridor), land policy, the tobacco and rose oil exports, the Arsenal's arms trade (lucrative and
morally loaded) and the uranium of Buhovo. Specification: `docs/design/systems.md` §1.

## 9. Intelligence and the State Archive

Bulgaria's two services (the Second Bureau and the Directorate of Public Security), seven foreign
services with networks inside Bulgaria, counter-intelligence, operations abroad, double agents, and
investigations that unlock **State Archive** documents: an in-game library of treaties, minutes,
intercepts and testimony through which most secrets are delivered. Specification:
`docs/design/systems.md` §2–3; catalogue in `docs/lore/secrets.md`.

## 10. Military and technology

1954 orders of battle for Bulgaria and its neighbours (Bulgaria: an over-ceiling mountain army, mixed
German, captured Soviet and British equipment, the hidden reserve and the Mountain Caches). A Cold War
technology extension from 1950 to 1975: small arms, armour generations, APCs, ATGMs, SAMs, jets,
helicopters as support, missile boats, electronics, nuclear power and (optionally) weapons, and Cold
War doctrines including Bulgaria's mountain doctrine. Specification: `docs/design/systems.md` §4.

## 11. Map

Custom 1954 borders; Bulgaria cut into about 40 states (Phase 1 with vanilla provinces, refined in
Phase 5 with new provinces); detailed Balkans with correct 1954 names, terrain, passes, railways,
supply hubs, ports and victory points. Map work follows the brief's order: states first, then
`provinces.bmp` with backups and validators. Specification: `docs/design/map.md`.

## 12. How lore reaches the player

| Channel | Use |
|---|---|
| Country events | The main story; most choices |
| News events | What the world sees; propaganda versus reality |
| Superevents | Epochal moments (full-screen, image and music) |
| Focus and decision descriptions | Short in-world texts, never "Gain 10% factory output" alone |
| Leader and advisor descriptions | Biographies written in-world, updated by arcs |
| The State Archive | Primary documents; the mystery's main delivery channel |
| Loading screen tips | Short in-world quotations and facts (fictional voices only) |
| Tooltips and the Assembly | Party reactions, vote predictions, faction demands |
| Endings | An epilogue sequence and the sealing of the Archive |

## 13. Endings

At 31 December 1976 (or earlier on collapse), an ending is chosen from: ruling ideology and form of
state, territory held and its integration, alignment, economy, meters and story flags (the mystery,
the Armistice, the nuclear question). Each ideology has at least two endings; there are also
cross-path endings (for example, a Balkan Federation or a nuclear threshold state). The ending plays
as a sequence of epilogue events ("What became of them"), a final superevent and the sealing of the
Archive. The game may continue as a sandbox afterwards. Endings per ideology are listed in
`docs/design/ideologies.md`.

**Early game-overs** (decision D-016) are few and always signposted: **Soviet occupation**, **the
royal state destroyed in a civil war**, and **nuclear catastrophe**. Each is preceded by at least one
explicit warning event and a last-chance choice whose tooltip says the campaign can end. A game-over
plays its own ending sequence; the player may then continue in sandbox.

**The bomb** (decision D-017): Bulgaria can become a **nuclear threshold state** (material, reactor
and design, but no device) on assertive paths. **Building and testing a device** is possible only on
the most extreme sub-ideologies. The engine's nuclear strike mechanic is never available to Bulgaria
(or used by scripted AI) against populated places: nuclear war exists only as a scripted catastrophe
ending. Details: `docs/design/systems.md` §1.6 and §4.4.

## 14. AI

Scripted behaviour for great powers (posture system, not left to the generic AI), AI strategies and
weighted choices for neighbours, AI focus and event weights for Bulgaria when not player-controlled
(it drifts most often to a constitutional monarchy, sometimes to a junta, rarely elsewhere), and war
AI tuned for mountain fronts. Specification: `docs/design/systems.md` §7.

## 15. User interface inventory

| Screen | Opens from | Phase |
|---|---|---|
| National Assembly (hemicycle, parties, meters, bills, government) | Politics tab button | 2 |
| Bill and vote view (lobbying, predicted and actual votes) | Assembly screen | 2 |
| Elections and government formation | Event-driven | 2 |
| State Archive (library and reader) | Top bar button | 3 |
| Intelligence (operations, foreign networks) | Decision category with scripted GUI | 3 |
| Treasury and trade routes | Decision category with scripted GUI | 3 |
| Great power posture panel | Assembly screen | 3 |
| Integration panel for new states | State view | 5 |
| Peace conference | Event-driven | 5 |
| Superevent frame | Event-driven | 3 |
| Ending and epilogue frame | Event-driven | 6 |

## 16. Localisation and flags

- English localisation in `localisation/english/`, UTF-8 with BOM, one file per topic.
- **Bulgarian-ready:** every player-facing string is a key; no sentence is ever assembled from
  fragments; names and terms are listed with Cyrillic forms in `docs/WRITING_GUIDE.md`. HOI4 has no
  Bulgarian language slot; a Bulgarian translation would ship as a sub-mod using a Cyrillic-capable slot
  (to be confirmed against the installed game's fonts in Phase 1).
- **Flags per ideology** for Bulgaria (14 variants plus regency and form-of-state variants where they
  differ) and for Pirin; neighbours get ideology flags where a path can change their government.
  Placeholders until art exists, visibly marked and registered in `docs/ASSETS.md`.

## 17. Content safety and sensitivity

See `CLAUDE.md` §4. In short: real people in public roles only, no invented quotes or private
scandals for them (one exception: invented letters, drafts and quotations of Boris III, decision
D-014; never private scandals); no mechanics for ethnic cleansing or atrocities; fascism never glorified; contested
national questions told through characters, not ruled on by the game; historical crimes of every side
acknowledged, including Bulgaria's in 1941–44 and the royal army's in 1944–47.

## 18. Decisions log

| ID | Decision | Why |
|---|---|---|
| D-001 | The repository root is the mod folder; `docs/` and `tools/` are stripped from release builds | Simplest install for testing; clean Workshop uploads |
| D-002 | The game starts on 1 January 1954 with Boris alive; he dies on 7 January in the prologue | The player meets the Tsar and the mystery's witnesses before the death; the brief's January death is kept |
| D-003 | Boris's death has one canonical answer (Kantardzhiev and Tsonchev), with fair red herrings. **Confirmed by the owner** | A mystery the Archive can support with one consistent body of evidence |
| D-004 | Protocol VII concerns uranium from Buhovo, sold twice | Grounded in Bulgaria's real uranium mining and the 1945–49 atomic race; gives the late game a nuclear thread |
| D-005 | 1954 losses: Southern Dobruja to Romania, Pirin as a Free Territory with a 1957 plebiscite, a Soviet lease at Varna to 1972, a Rhodope demilitarised zone. **Confirmed by the owner** | "Shrunken" with ticking clocks; each loss is a later question |
| D-006 | Form of state is tracked separately from ruling ideology | Lets a constitutional monarchy have a liberal or agrarian government, and a republic have any |
| D-007 | Ideology keys and sub-ideology keys are fixed in Phase 1 (moved forward from Phase 2) | Country history files reference ideologies; writing them twice would waste a phase |
| D-008 | The 14th ideology group is displayed as "Federalism" globally; Bulgaria's party and sub-ideologies are "Balkan Federalism" | The ideology is global in HOI4 and must make sense for Nasser's Pan-Arabism too |
| D-009 | A Cold War tech and equipment foundation is built at the start of Phase 4 (milestone 4.0), not in Phase 5 | Path focuses from 1956 need modern equipment to reward |
| D-010 | Simeon II is portrayed as himself, through public acts and neutral traits only; the no-invented-quotes rule applies to him strictly. **Confirmed by the owner** | He is a living person |
| D-011 | Parties at start: 12 in the Assembly, plus extra-parliamentary movements | Covers every ideology with a plausible vehicle |
| D-012 | Great power behaviour toward Bulgaria is scripted (posture system), not left to the generic AI | Predictable, readable, story-driven confrontation |
| D-013 | **No DLC is required, and no core system uses a DLC mechanic.** Parliament, intelligence, balance meters and the Archive are our own scripted systems. Equipment uses fixed archetypes with named variants, not the tank, ship or plane designers. DLC features may be added later only as optional extras that change neither balance nor access to story content. **Confirmed by the owner** | Works identically for every player; one code path to test |
| D-014 | Exception to the real-people rule for **Boris III only**: invented letters, notes, draft texts and direct quotations are allowed for him. Invented private scandals remain forbidden for him too. Every other historical figure, living or dead, stays under the strict rule. **Owner decision** | His letters and the draft Address carry the mystery; he died in 1954 in this timeline and in 1943 in ours |
| D-015 | One canonical culprit (see D-003) and the four 1947 losses (see D-005) are final | Owner decision |
| D-016 | A few signposted early game-overs exist: Soviet occupation, destruction of the royal state in a civil war, nuclear catastrophe. Each has a warning event and a last-chance choice first, and the player may continue in sandbox afterwards | **Owner decision**: real stakes without surprise losses |
| D-017 | Nuclear threshold capability on assertive paths; an actual device only on the most extreme sub-ideologies; the engine's nuclear strike never used against populated places; nuclear war only as a scripted catastrophe ending | **Owner decision**, and consistent with the rule against atrocity mechanics |
| D-018 | Two minigames and the first Cold War generations are built in release 0.2, ahead of milestone 4.0 (D-009). **The Mountain Caches**: six depot networks to draw on, disperse or seal against the Commission's inspections. **The Kazanlak Design Bureau**: Bulgaria's own research, eleven projects that grant hidden (folderless) technologies and fixed equipment variants; forbidden weapons raise Armistice Exposure. Other countries receive the same generations by date in three tiers (great powers at the year, their allies and the industrial neutrals three years later, everyone else six). The vanilla research screen and tech tree are not changed | **Owner request** (5 December 2026) for minigames, custom UI and period weapons. Folderless technologies and fixed variants need no `replace_path` and no DLC (D-013) |

## 19. Open questions

None. The five Phase 0 questions were answered by the owner (D-013 to D-017). D-018 records an owner
request made after the alpha.
