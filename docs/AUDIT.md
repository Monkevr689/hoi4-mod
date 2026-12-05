# Vanilla audit (5 December 2026, after alpha 0.2)

What a player of Iron Rose 0.2 still sees from vanilla Hearts of Iron IV, area by area, and which
stage of the overhaul replaces it. Method: an inventory of every file the mod adds or overrides,
checked against the areas the game loads. The game folder is not reachable from this session, so the
**vanilla side is described from the game's known layout, not read from the installed version**.
Items marked *(confirm)* need the game files or an in-game look.

Status: **ours** = replaced by the mod; **partly** = the mod changes it at game start by script or adds
to it, but the vanilla original is still loaded; **vanilla** = untouched.

## 1. The world (Stage 1)

| Area | Status | What the player sees now | Why |
|---|---|---|---|
| Map (provinces, states, strategic regions, terrain) | vanilla | The 1936 map | No `map/` files yet; province work is Phase 5 |
| State ownership, cores, claims, controllers | partly | The latest vanilla date's ownership, corrected at game start by `BUR_setup_world_fixes`: wars ended, factions dissolved, puppets freed, 16 countries released, 15 annexed | No `history/states/` overrides (rule 3 deviation) |
| Germany | vanilla | One Germany | No FRG/GDR split yet; needs new tags and state files |
| Poland and the Soviet western border | vanilla | 1936/1939 borders | Needs state transfers (Kresy to the USSR, the Oder–Neisse line) |
| Korea | partly | One Korea, released from Japan | No division at the 38th parallel; needs a second tag and state split |
| Vietnam, Laos, Cambodia | partly | Released as whole countries | No division at the 17th parallel |
| China | partly | Warlords annexed into the PRC side | No Republic of China on Taiwan *(confirm Taiwan's state owner)* |
| India, Pakistan, Israel, Syria, Lebanon, Jordan, Libya, Burma, Indonesia, Ethiopia, Albania, Austria, Czechoslovakia | partly | Released at start by script | Their borders are whatever vanilla's release gives: Pakistan without East Bengal is likely *(confirm)* |
| Colonies (Africa, Asia) | vanilla | 1936 colonial borders and owners | Mostly right for 1954, but each must be checked |
| Pirin, Varna, Southern Dobruja, Rhodope zone | vanilla | Not on the map | Needs Bulgaria's state work (map.md §4) |
| Country history (laws, research slots, starting ideas, political advisors) | vanilla | 1936 starting setups and national spirits | No `history/countries/` overrides |
| Leaders | partly | 86 countries get a 1954 leader (generated); the rest keep vanilla 1936 leaders | Generals, admirals and advisors are all vanilla 1936 |
| Portraits | partly | Bulgaria's cast has provisional portraits; the 86 world leaders have none | No portrait art yet |
| Armies, navies, air forces | vanilla | 1936 orders of battle and templates | No `history/units/` overrides |
| Factories, resources, manpower, victory points | vanilla | 1936 figures | Come with the state files |
| Factions and wars | partly | Removed at start; NATO created by script | Fine for now; becomes history data in Stage 1 |
| Flags | vanilla | The base flag file of each tag, because our ideologies have no `TAG_<ideology>` flags. For some tags the base flag is a 1936 regime's flag *(confirm Germany, Italy, Spain, Japan in particular)* | No `gfx/flags/` work yet |
| Country colours on the map | vanilla | 1936 colours | No `common/countries/colors.txt` change |
| Events | vanilla + ours | Vanilla's historical and news events are still loaded and can fire where their conditions hold | No `replace_path` on `events` yet: some vanilla on-actions call vanilla events |
| Decisions | vanilla + ours | Vanilla decision categories and decisions still appear | No `replace_path` on `common/decisions` |
| On-actions | vanilla + ours | Vanilla on-actions still run | Needs the game files to see which are required by the engine |
| AI strategies | vanilla | 1936 AI plans | Phase 6 |
| National focus trees | **ours** | Bulgaria's Regency tree; a generic 1954 tree for everyone else | `replace_path` since 0.1 |
| Ideologies | **ours** | 14 ideologies, 55 sub-ideologies | Legacy groups still defined and emptied at start |
| Bookmark | **ours** | One bookmark, 1 January 1954, Bulgaria first | Its screen art is vanilla (Stage 2) |

## 2. Interface and presentation (Stage 2)

| Area | Status | What the player sees now |
|---|---|---|
| Main menu | vanilla | Vanilla background, logo and buttons |
| Loading screens and loading tips | vanilla | 1936–1945 images; tips written for the Second World War |
| Bookmark and country selection | vanilla | Vanilla frames and art (our bookmark text) |
| Top bar | partly | Vanilla top bar; our meter strip and three buttons sit under it |
| Politics screen | vanilla | Vanilla layout; our ideologies, leaders and spirits shown in it |
| Focus tree screen | vanilla | Vanilla frame; our trees inside it, with **vanilla focus icons** |
| Decisions screen | vanilla | Vanilla frame and vanilla decision icons on our decisions |
| Event windows | vanilla | Vanilla frame; our texts and provisional pictures |
| Research screen | vanilla | The Second World War tree and its tabs |
| Diplomacy screen, tooltips, map modes | vanilla | |
| Fonts | vanilla | Vanilla fonts; Cyrillic support depends on them *(confirm)* |
| Our windows (Assembly, Caches, Bureau, superevent) | **ours** | Dark custom windows, untested in game |
| Superevents | partly | Four, through our window; no sound cue yet (Stage 3) |
| Music and sound | vanilla | The vanilla soundtrack and sounds |

## 3. Technology and equipment (Stage 4)

| Area | Status | What the player sees now |
|---|---|---|
| Technology tree | vanilla + ours | The full WW2 tree; our nine Cold War technologies are hidden and granted by script or by the Bureau |
| Starting technology | vanilla | 1936 starting techs from vanilla country history |
| Equipment | vanilla + ours | Vanilla equipment; our nine variants show vanilla icons |
| Unit templates and production | vanilla | 1936 templates and production lines |
| Doctrines | vanilla | Vanilla doctrines; the Haemus Doctrine is a national spirit |

## 4. Art coverage

Updated after the owner's icon sheets were installed (`art_raw/`, `tools/import_art.py`).

| Kind | Count | Status |
|---|---|---|
| Focus icons | 42 focuses | **Ours**: the owner's icons (54 available) |
| National spirit icons | 25 | **Ours**: the owner's icons (27 spirit icons, plus 5 technology icons) |
| Technology icons | 9 technologies | **Ours**: the owner's icons (54 available); hidden technologies, so seen only in tooltips |
| Equipment icons | 9 variants | Vanilla icons of the archetypes (no equipment art yet) |
| Decision icons | 6 decisions and categories | Vanilla icons |
| Ideology icons | 14 | Provisional procedural emblems |
| Event pictures | 19 scenes | Provisional procedural art |
| Superevent images | 4 | The Iron Rose: the owner's crown collage. Three provisional; five more collages are waiting for Stage 3 |
| Leader portraits | 14 Bulgarians | Provisional anonymous busts; 86 world leaders have none |
| Loading screens, menu background | 0 | None |

## 5. What blocks what

- **Stage 1 needs the game files.** State history files hold province lists, buildings, resources and
  victory points; writing them for every state without the installed versions would mean inventing
  hundreds of IDs. The tool that lists every state with its owner (`tools/state_report.py`) is ready
  and tested, and runs as soon as the game folder can be read.
- **Stage 2 needs the game's interface files** to reskin vanilla screens (main menu, politics, focus
  tree, events, research): a reskin overrides vanilla `.gui` and `.gfx` files, and an override must
  start from the installed version or the screen breaks. Our own windows do not need them.
- **Stage 3** can be built on our own superevent window without the game files.
- **Stage 4 needs the game files** to remove the vanilla tree without leaving references in country
  history, templates, AI and events.
- **Art from the owner's sheets** (`art_raw/`) needs nothing from the game: focus and spirit icons
  can be installed now.
