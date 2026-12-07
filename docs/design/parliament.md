# The National Assembly and the National Meters

The Narodno Sabranie (National Assembly) is the main stage of the game. This document specifies the
constitutional frame, the data model, laws and votes, the parliamentarian's tools, elections,
government formation, the Grand National Assembly, and the six national meters. Implementation target:
Phase 2. The Regency Crisis (Phase 3) is built on top of it.

## 1. Goals

- The player should **see** the Assembly: 240 seats, coloured by party, government and opposition
  marked, with the majority line visible.
- Laws should feel **won**, not clicked: the player counts votes, makes deals, takes risks.
- Every tool has a **price** that surfaces later (a promise to keep, a bribe that can leak, a deputy
  who remembers being threatened).
- The system must degrade gracefully when the Assembly does not govern (absolute monarchy, junta,
  people's republic, council federation).

## 2. Constitutional frame (Tarnovo Constitution, as amended by the Armistice)

- **Ordinary National Assembly:** 240 deputies, four-year term. Simple majority 121 for laws and
  confidence. Last election 12 October 1952; next due by October 1956.
- **Grand National Assembly (GNA):** twice the size (480), elected for a single purpose. Required for:
  constitutional amendments (two-thirds, 320), electing a regency for a minor Tsar, changes of territory,
  changing the form of state. In this timeline the unused regency plan of August 1943 (an ordinary
  Assembly electing the regents) is remembered as a constitutional wound.
- **Head of state powers** (Tsar, regency, or president): appoint the prime minister, dissolve the
  Assembly, sanction laws (veto), summon the GNA, declare a state of emergency (with Assembly
  confirmation within 30 days, unless the Assembly is suspended).
- **The Armistice clauses:** free elections under Commission observation; the fascist ban. Breaching
  them raises Armistice Exposure and lowers Western Influence (and, for electoral fraud, triggers
  Commission reports).

## 3. Data model

### 3.1 Parties
Each party has these persistent variables on `BUL`:

| Variable | Range | Meaning |
|---|---|---|
| `BUR_seats_<party>` | 0–240 | Current seats |
| `BUR_support_<party>` | 0–100 | Share of the vote it would get today (computed monthly) |
| `BUR_discipline_<party>` | 0–100 | How reliably its deputies vote together |
| `BUR_trust_<party>` | −100–100 | Its trust in the current government (promises kept/broken, insults) |
| `BUR_in_government_<party>` | 0/1 | Coalition membership |
| `BUR_legal_<party>` | 0/1 | Banned parties cannot sit or stand |

Static properties (scripted triggers/loc): ideology, sub-ideology, left–right position (for seating
order), coalition preferences (who it will and will not sit with), red lines (bills it will never
support).

Party keys: `pladne`, `vrabcha`, `crown`, `democrats`, `tarnovo`, `socdem`, `natunion`, `ulf`, `cdu`,
`zveno`, `balkan`, `rights`. Reserved for parties that can appear in game: `natcom` (Kostov's
independent workers' party), `legion_front` (a legal Legion front), `renewal` (a junta's civilian front),
`orange` (an Orange Guard breakaway), `pirin` (Pirin deputies after reunification), `dobruja`.
Maximum 18 parties.

### 3.2 Seats
A 240-entry array `BUR_seat_party` holds the party index of each seat, ordered left to right, filled
after every seat change by `BUR_rebuild_hemicycle`. The GUI reads it.

Seating order (left to right): ULF, natcom, Social Democrats, Pladne, orange, Balkan Union, Rights,
Democrats, Zveno, Vrabcha, CDU, Tarnovo, Crown Bloc, National Union, renewal, legion front.

### 3.3 Starting Assembly (1952 election)

| Party | Seats | Discipline | In government | Will not sit with |
|---|---|---|---|---|
| BANU–Pladne | 44 | 60 | No | Crown Bloc, National Union |
| BANU–Vrabcha | 34 | 65 | Yes | ULF |
| Crown Bloc | 28 | 90 | Yes | ULF, Pladne (while Petkov leads) |
| Democratic Party | 26 | 70 | Yes | ULF, National Union |
| Tarnovo Constitutional Union | 24 | 75 | Yes | ULF |
| Social Democratic Party | 22 | 70 | No | National Union, Crown Bloc |
| National Union | 20 | 70 | No (supports on national questions) | ULF, Rights, Balkan Union |
| United Labour Front | 18 | 85 | No | Crown Bloc, National Union, Tarnovo, CDU |
| Christian Democratic Union | 10 | 75 | Yes | ULF |
| Zveno Circle | 6 | 60 | No | — |
| Balkan Union | 4 | 55 | No | National Union |
| Union for Rights and Equality | 4 | 80 | No | National Union |

Government 122, opposition 118; a majority needs 121. One defection leaves the government at 121, two
end its majority.

## 4. Bills (laws)

### 4.1 Lifecycle
1. **Proposal.** The player proposes a bill (decision) or a bill arrives by event (a party's demand,
   a foreign demand, a crisis). Costs political power. Some bills require a focus first.
2. **Committee** (7–21 days). Predicted votes are shown. Amendments may be offered by parties (each
   amendment changes the bill's effect and its support).
3. **Lobbying window.** The player uses the tools in §5.
4. **Vote.** Resolved by the algorithm in §6. The result is shown seat by seat in the hemicycle.
5. **Sanction.** The head of state signs or vetoes (a veto is a crisis in itself).
6. **Effect.** The law's idea or modifier is applied; flags are set; parties react.

### 4.2 Majorities
- **Simple** (121 of 240, or more yes than no if many abstain, depending on the law of procedure).
- **Absolute** (121 of 240 regardless of abstentions): budget, state of emergency confirmation.
- **Constitutional** (320 of 480 in a GNA).

### 4.3 Bill stances
Each bill defines a stance from −2 to +2 for each ideology, overridden per party where the party
differs from its ideology (for example, Vrabcha is −2 on collectivisation but +1 on cooperative credit).
Party trust, promises and current crises modify the stance at vote time.

### 4.4 Law categories and the first bills (Regency Crisis)

| Category | Bill | Notes |
|---|---|---|
| Constitution | Regency Act | Legitimises the regency (routes in `eras.md`) |
| Constitution | Summon a Grand National Assembly | Head of state power, but the Assembly can resist |
| Constitution | Electoral Law (four variants, §7.2) | Changes how votes become seats |
| Constitution | Repeal of the Defence of the Realm Act | Legalises the Communist Party |
| Constitution | Emergency Powers | 30-day confirmation vote |
| Constitution | Women's Suffrage Act | Extends the limited 1937 franchise; changes the electorate |
| Economy | Land Reform Act | Agrarian left's flagship |
| Economy | Cooperative Act | Bridge bill for both Agrarian wings |
| Economy | Budget (annual) | Absolute majority; failure triggers a crisis |
| Economy | Arsenal Export Act | Legal framework for the arms trade |
| Economy | Foreign Credit Ratification | East or West package |
| Security | Army Estimates | The 65,000 question |
| Security | Amnesty Act | Political prisoners (Kostov) |
| Society | Press Law | Liberal flagship; also a weapon against the press |
| Society | Minority Schools Act | Mother-tongue education |
| Society | Church Act | Exarchate's autonomy and property |
| Foreign | Pirin Plebiscite Act | The Bulgarian position for the Commission |
| Foreign | Treaty ratifications | Any treaty the government signs |

Each phase adds bills for its era and paths. Target: about 40 bills by Phase 4, each with a real
effect and full localisation.

## 5. The parliamentarian's tools

| Tool | What it does | Cost | Consequence |
|---|---|---|---|
| **Bargain** | Offer a party a ministry, a policy promise or a regional project for its support | Political power; a ministry; Treasury (projects) | A **promise** is recorded with a deadline; breaking it lowers trust and stability for years |
| **Bribe** | Buy individual deputies (1–5 per action) | Treasury or Rila Fund money | +Corruption; each bribe adds a scandal risk; exposure produces a major event |
| **Intimidate** | Police or army pressure on deputies (abstain or switch) | Requires control of the Interior Ministry or Army Loyalty above 50 | +Unrest; −Western Influence; the target party's discipline rises **against** you; risk of violence events |
| **Whip** | Raise coalition discipline for this vote | Political power | Repeated whipping lowers trust |
| **Appeal to the nation** | Radio address; shifts support slightly and pressures parties that fear an election | Political power | Fails if Unrest is high |
| **Royal intervention** | The Crown asks deputies to support the bill | Royal Prestige | Strong on Crown Bloc, Tarnovo, Vrabcha; failure costs extra prestige; impossible in a republic |
| **Church intervention** | The Exarch's blessing or warning | Church relation | Only on moral and social bills |
| **Foreign pressure** | Let an embassy lean on "its" deputies | Raises that bloc's influence | Works on ULF (East) or Democrats (West); visible |
| **Postpone** | Withdraw the bill before the vote | Small prestige cost | The bill can return later |

## 6. Vote resolution

For each party *p* with seats *S*:
1. Stance *s* = bill stance for *p* + modifiers (trust, bargains, promises, crisis context), clamped −2..+2.
2. Party line: yes if *s* ≥ 1, no if *s* ≤ −1, abstain at 0.
3. Rebels: *R* = *S* × (100 − discipline) / 100 × rebellion factor (higher when *s* is weak, ±1, and
   when the bill touches the party's red lines). Rebels split toward their own sub-faction's view.
4. Bribed and intimidated deputies are moved after step 3.
5. Absences: a small random number (illness, travel), higher for intimidated parties.
6. Result: yes, no, abstain counts against the majority type.

The **prediction** shown before the vote uses the same algorithm without randomness and shows a range
for rebels. The player therefore always knows whether a vote is safe, close or lost.

### 6.1 First implementation (0.6, `tools/gen_assembly.py`)

Six bills of 1954, tabled by decision (25 political power) and voted in the Assembly window.

- **Stance** = the bill's stance + 1 for a bargain + 1 if the party's trust is 30 or more (−1 at −30 or
  less) + 1 for the Crown's appeal (Crown Bloc, Tarnovo, Vrabcha only), clamped −2..+2.
- **Discipline** +20 for government parties when whipped; −10 for them while Coalition Stability is
  below 31; +10 for opposition parties while Unrest is above 69.
- **Rebels** = seats × (100 − discipline) / 100 × 0.4 at stance ±1 and × 0.1 at ±2, rounded. At ±1
  they vote against the party line; at ±2 they abstain. At 0 the whole party abstains.
- **Bribes** move 2 deputies from against to for, 3 times a bill at most; each adds 10 to the risk of
  the scandal event, rolled after every vote.
- **Absences** on the day: 0–4 deputies (weights 20/30/25/15/10), taken from the votes for.
- **Majority:** the budget needs 121 votes for; every other bill needs more for than against.
- **Trust after the vote:** whipped government parties lose 5; bargained parties gain 5.
- **Tools:** bargain (25 PP; not with a party at −2; costs Coalition Stability −3 with an opposition
  party), whip (20 PP), the Crown's appeal (Royal Prestige −5; needs 40), buy two votes (10 PP),
  withdraw (Royal Prestige −3).
- **AI:** tables a bill when it has the political power, whips and bargains (largest party first) while
  the count is short of 4 votes to spare, then holds the vote at once.

Balance on paper at the start of 1954: votes for–against and the chance to pass once absences are drawn
(`python3 tools/gen_assembly.py --balance`; a test keeps this table current).

| Bill | Majority | No tools | Whip | Whip + best bargain |
|---|---|---|---|---|
| The 1954 Budget | absolute | 120–88, 0% | 122–88, 50% | 140–90, 100% (natunion) |
| The Army Estimates | simple | 116–91, 100% | 122–85, 100% | 147–86, 100% (democrats) |
| The Amnesty Act | simple | 73–106, 0% | 70–109, 0% | 107–116, 0% (pladne) |
| The Press Act | simple | 76–51, 100% | 78–50, 100% | 115–57, 100% (pladne) |
| The Cooperative Act | simple | 106–53, 100% | 105–54, 100% | 133–54, 100% (crown) |
| The Arsenal Export Act | simple | 107–104, 75% | 112–99, 100% | 137–100, 100% (democrats) |

Reading: the budget fails without help and is a coin toss with the whip alone; one bargain (the National
Union) makes it safe. The amnesty needs two bargains (Pladne and the CDU). The Arsenal Export Act is
close. The Army Estimates, the Press Act and the Cooperative Act pass on the government's own votes.

### 6.2 Motion of no confidence and successor cabinets (0.7)

- **When:** each month after Boris's death, while Coalition Stability is below 31 and no bill is in the
  Assembly, the opposition tables a motion with a 50% chance. 31 is the threshold at which government
  parties already lose 10 discipline, so a motion can actually pass; at 35 (§8) it never could.
  After a motion, none comes for 180 days.
- **The count:** the same arithmetic as a bill, by simple majority, counted as votes **for the
  government**: government parties stand at +1, the opposition at its own stance (Pladne, the ULF and
  the Social Democrats −2; the National Union and Zveno 0; the rest −1). The window says "Supports" and
  "Opposes" and "For the government" so that "for" never reads as "for the motion".
- **The tools** work as for a bill, except that a motion cannot be withdrawn. The vote is held when the
  player holds it or after 14 days at the latest (hidden event `BUR_assembly.5`).
- **Survives** (`BUR_assembly.6`): Coalition Stability +5. **Falls** (`BUR_assembly.7`): the Regency
  Council appoints one of three cabinets. Each sets who is in government and the government's seats. A
  party that joins gains trust up to 20; a party that leaves loses 15.

| Cabinet | Parties | Seats | Other effects | AI weight |
|---|---|---|---|---|
| Hadzhiev's second cabinet | the five parties of the National Concord | 122 | Coalition Stability 35, Royal Prestige −5 | 50 |
| A cabinet of the centre (Mihail Gendov) | Vrabcha, Democrats, Tarnovo, Social Democrats, CDU, Zveno | 122 | Coalition Stability 45, Western Influence +5, Army Loyalty −5 | 30 |
| The Agrarian Concord (Nikola Petkov) | Pladne, Vrabcha, Social Democrats, Democrats | 126 | Coalition Stability 45, Army Loyalty −10, Unrest −10, Royal Prestige −5, agrarian popularity +3% | 20 |

Balance on paper of a motion against each cabinet, as it stands right after it is formed but with
Coalition Stability at 29 (the government survives at 100%):

| Motion against | Seats | Coalition 29, no tools | Whip | Whip + best bargain |
|---|---|---|---|---|
| The Government of National Concord | 122 | 107–104, 75% | 116–95, 100% | 134–97, 100% (natunion) |
| Hadzhiev's second cabinet | 122 | 107–104, 75% | 116–95, 100% | 134–97, 100% (natunion) |
| A cabinet of the centre | 122 | 105–113, 0% | 114–104, 100% | 113–77, 100% (crown) |
| The Agrarian Concord | 126 | 108–106, 50% | 119–95, 100% | 118–68, 100% (crown) |

Reading: the first cabinet survives three times in four without help and is safe with the whip. The
cabinet of the centre falls without the whip, because the Crown Bloc it left out now opposes it. The
Agrarian Concord is a coin toss without the whip. Distrust (−30) in two government parties brings down
the first cabinet even with the whip (tested in `tools/tests/test_assembly.py`).

## 7. Elections

### 7.1 When
- Regular: every four years (next due October 1956).
- Early: dissolution by the head of state; a failed budget; a collapsed government with no successor;
  a constitutional settlement.
- GNA elections: as in §9.
- Suspended: absolute monarchy (decree), military regime, emergency powers. People's Republic: single
  list "elections".

### 7.2 Electoral law (a bill)
| Variant | Effect |
|---|---|
| **Proportional (d'Hondt, district lists)** — in force since 1948 | Seats ≈ vote share, slight bonus to large parties |
| **Proportional with 5% threshold** | Small parties vanish; votes redistributed |
| **Majoritarian (single-member districts)** — the pre-war system | Seats ≈ vote share raised to the power 1.5–2 and renormalised (large and regionally concentrated parties gain); Crown Bloc notables gain a local bonus |
| **Mixed** | Half and half |

### 7.3 Vote shares
Each party's support is derived monthly from: its ideology's popularity, its share within that ideology
(Pladne vs Vrabcha depends on Agrarian Unity and the wings' sub-ideology support; ULF vs natcom on the
communist split), and party-specific modifiers (leader popularity, scandals, campaign spending, regional
strength). Banned parties' voters abstain or move to the nearest legal party.

### 7.4 Campaign (30–60 days)
Decisions: campaign funding (Treasury, Fund, foreign money: each with consequences), rallies, press
campaigns, alliances (joint lists), intimidation and fraud (raise government parties' share, raise
Corruption and Unrest, trigger Commission reports and Western Influence loss; large-scale fraud can
cause a crisis of legitimacy and street protests).

### 7.5 Results
Shown in a results event and in the hemicycle, followed by government formation.

## 8. Government formation and confidence

- The head of state gives a **mandate** to a formateur (the player chooses among plausible formateurs;
  under a regency the regents may disagree).
- The player assembles a coalition (partner parties) and allocates **ministries**: Interior, War,
  Foreign Affairs, Finance, Agriculture, Justice, Education, Trade and Industry. Ministers are
  characters; they give modifiers and decide which tools are available (Interior: police
  intimidation, elections management; War: army relations; Foreign: diplomacy costs).
- An **investiture vote** follows. Failure returns the mandate; three failures force either new
  elections, a non-party "government of experts" (technocracy route), or an extra-constitutional
  solution.
- **Confidence:** the opposition can table a motion of no confidence when Coalition Stability is below
  31 (35 in the first draft; see §6.2 for why) or after a scandal. Losing it brings down the government.
  The 0.7 build implements the motion and three successor cabinets (§6.2); mandates, ministries and the
  investiture vote are still to come.
- **Cabinet panel** in the Assembly screen lists the ministers, their party and their loyalty.

## 9. Grand National Assembly, dissolution and abolition

- **Summon a GNA:** head-of-state power. Triggers a special election (480 seats). The GNA debates the
  constitutional question it was summoned for; it can also refuse, amend, or go further than intended
  (the risk of a constituent assembly). Dissolves itself when done.
- **Dissolve the Assembly:** early election in 30–60 days. Costs Coalition Stability; can backfire.
- **Suspend or abolish the Assembly:** by royal decree, by junta, by emergency powers made permanent.
  Effects: the Assembly screen shows a closed chamber; Coalition Stability becomes Regime Cohesion;
  Western Influence falls; Unrest rises; democratic ideologies gain popularity over time; the
  Armistice's election clause is breached (Exposure). The Assembly can be restored later (by decree,
  by GNA, or by revolution).
- **Rubber-stamp assemblies:** in a People's Republic or a corporate monarchy the Assembly exists with a
  single list or corporate chambers. Votes always pass, but **Regime Cohesion** tracks the factions
  inside the ruling party or court, and the tools change (purge, promote, co-opt).

## 10. The national meters

All six are country variables on `BUL` (0–100), updated monthly by the *Political Climate* pulse and
immediately by events. Their effects are applied through dynamic modifiers whose values read the
variables, and through threshold events. Each meter's tooltip lists its current drivers.

### Coalition Stability (`BUR_meter_coalition`) / Regime Cohesion
- **Up:** majority margin; ideological closeness of partners; promises kept; votes won; coalition summits.
- **Down:** lost votes; broken promises; scandals; partners losing support; crises.
- **Thresholds:** below 31, no-confidence motions possible (§6.2); below 20, government collapse chain;
  above 75, bills cost less political power.

### Army Loyalty (`BUR_meter_army`)
Loyalty of the officer corps to the current government and constitution.
- **Up:** army budget; respect for the officer corps; generals in government; victories; anti-communist
  measures (for the royal army); paying the hidden reserve.
- **Down:** cuts to meet the Armistice ceiling; purges; civilian interference; humiliations; exposure
  of Zhelezen Dol (splits the army); left-wing governments (until the army is reformed); unpaid salaries.
- **Thresholds:** below 40, coup plots advance faster; below 25, a coup chain fires; above 80, the army
  enforces orders reliably (intimidation and emergency powers become stronger and safer).

### Royal Prestige (`BUR_meter_prestige`) / Monarchist Sentiment
- **Up:** ceremonies; Simeon's public acts; a lawful regency route (the GNA route is best); the Church's
  support; crises overcome.
- **Down:** scandals (the Fund, the death); defeats; palace coups; Kantardzhiev's excesses.
- **Thresholds:** below 25, republican movements surge and a referendum becomes possible; above 70, the
  Crown can intervene in votes cheaply.

### Eastern Influence (`BUR_meter_east`) and Western Influence (`BUR_meter_west`)
Two independent meters, not a single slider: a state can be penetrated by both or by neither.
- **Up:** aid and credit accepted; trade through that bloc's routes; its agents' networks; parties of
  that orientation in government; treaties; its press and radio.
- **Down:** counter-intelligence; expelling diplomats; refusing demands; the other bloc's success.
- **Thresholds:** above 60, that bloc's embassy makes demands (events); above 80, "penetrated state"
  (its operations are cheaper, it can sponsor a coup); both below 20, "isolated" (no aid, sovereignty
  bonus to stability and war support); both above 50, "battleground" (agent wars, events).

### Public Unrest (`BUR_meter_unrest`)
- **Up:** prices; unemployment; failed harvests; repression; scandals; war; refugees; broken promises
  to unions and peasants.
- **Down:** reforms; subsidies; prosperity; popular decisions; successful crises.
- **Thresholds:** above 50, strikes; above 70, riots and a stability penalty; above 85 with Army Loyalty
  below 40, insurrection (civil war chain).

### Secondary values
| Variable | Meaning |
|---|---|
| `BUR_corruption` (0–100) | From bribes, the Fund, patronage. Raises scandal risk, lowers Western Influence and efficiency |
| `BUR_armistice_exposure` (0–100) | How visible Bulgaria's Armistice violations are. Drives great power posture |
| `BUR_treasury`, `BUR_debt` | Million leva. See `systems.md` §1 |
| `BUR_investigation_<mystery>` | Rung reached on each mystery's ladder. See `lore/secrets.md` |

## 11. User interface

**National Assembly screen** (opens from a button in the politics view; scripted GUI):
- **Hemicycle:** 240 seat icons positioned in concentric arcs (positions generated by a Python tool
  into the `.gui` file), coloured by party (frame index), with a small marker for government seats and
  a majority line at seat 121.
- **Party list:** name, leader portrait, seats, support, trust, discipline, government/opposition.
  Hover: demands, red lines, internal currents.
- **Meters panel:** the six meters with drivers in tooltips.
- **Bills panel:** current bill, predicted vote (yes/no/abstain, with rebel ranges), lobbying buttons
  with costs and risks in tooltips, vote date.
- **Government panel:** prime minister, ministries and ministers, coalition stability, promises and
  their deadlines.
- **Closed state:** when suspended, the chamber is shown dark with the decree text.

**Elections:** a results view (seat changes per party) shown as an event with a custom window.

## 12. Implementation notes (Phase 2)

- Scripted GUI with `context_type = player_context`; dynamic lists for parties; properties with
  `frame` bound to variables for the seat icons (exact syntax checked against the installed version).
- Seat positions generated by `tools/gen_hemicycle.py` (geometry: rows on concentric arcs, seats
  allocated per row in proportion to row length, sorted by angle).
- All arithmetic in scripted effects using HOI4 variables; the majoritarian power law approximated with
  repeated multiplication; results rounded with largest-remainder correction so seats always sum to 240.
- Monthly pulse from an `on_monthly` hook restricted to `BUL` (cheap; no global loops).
- AI-controlled Bulgaria uses the same system with weighted decisions.
- Every number above is a starting value to be tuned in Phase 2 testing.

## 13. Party behaviour (AI)

Parties are not countries; their behaviour is scripted:
- They propose bills from their agenda (events offering the player a choice to sponsor, oppose or
  bargain).
- They react to promises and insults (trust).
- They split and merge through events (Agrarian schism or reunion; communist split; Legion capture of
  the National Union youth).
- They choose coalition partners by preference tables when the player is not the formateur (for
  example when an opposition-led government forms after an election the player's side lost).
