# Progress

Update this file at the end of every session. A new session must be able to continue from here alone.

## Current state

- **Phase:** 1 — The mod loads. **Status:** in progress. Phase 0 approved by the owner on 2026-12-05.
- **Release:** **alpha 0.1.0** ("The Tsar's Last Week"), a first playable slice, published on the
  `release` branch. Download: <https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip>.
  **Not yet tested in game.** Player guide and lore primer: `docs/release/README.md`, `docs/release/LORE.md`.
- **Milestones:** 1.2 Tooling **done**. 1.3 Skeleton **done for the alpha** (descriptor, defines,
  bookmark). 1.4 Ideologies **done for the alpha** (14 ideologies, 55 sub-ideologies, loc).
  1.5 The 1954 world: specification done; leaders and politics **generated** (`tools/gen_world.py`);
  borders only corrected by script (history files still need 1.1). 1.1 Access and version: **still
  blocked** on access to the game.
- **Game version:** **not yet checked** (expected 1.20.x). See *Rule 3 deviation* below.
- **Vanilla access:** none yet. The game is on the owner's computer; this cloud container cannot see it.
  No computer is attached to the session (Remote Control lists no folders).
- **Git:** branch `main`, pushed to `origin` = GitHub `Monkevr689/hoi4-mod` (a **public** repository,
  the owner's choice on 2026-12-05). Push after every working session.

## Rule 3 deviation (alpha 0.1)

On 2026-12-05 the owner asked for a downloadable mod with lore ("continue building it and give me the
finished mod link"). The game folder is not reachable from this container, so alpha 0.1 was written
**without checking the installed version and without vanilla files as syntax reference**
(CLAUDE.md rule 3). It was written against well-known 1.1x syntax, kept deliberately conservative,
and the owner was told. **The owner's first `error.log` is the version check:** milestone 1.1 resolves
it, and every item under *To verify in 1.1* below must be checked then. No further game script beyond
fixes should be written before 1.1.

Choices made because of the deviation:
- **Legacy vanilla ideology groups kept** (`democratic`, `communism`, `fascism`, `neutrality`, with
  their vanilla sub-ideologies) inside `common/ideologies/00_ideologies.txt`, emptied at game start,
  so that vanilla files that still name them do not break. Remove in 1.4 once vanilla is read.
- **No `history/` overrides.** The vanilla map at its latest vanilla date is corrected at game start by
  `BUR_setup_world_fixes` (white peace, factions dissolved, subjects freed, countries released or
  annexed by tag), every block guarded by `country_exists`.
- **Engine elections off** everywhere (`elections_allowed = no`) until the Phase 2 election system.
- **Fallback politics** for any country the spec does not cover (`BUR_setup_world_fallback`).

## Owner decisions (2026-12-05)

The owner accepted all five recommendations. Recorded in `docs/DESIGN.md` decisions log:

| Decision | Summary |
|---|---|
| D-013 | No DLC required. Own systems for everything core; fixed equipment archetypes instead of designers |
| D-014 | Boris III may be given invented letters, notes and quotations; no invented scandals. Strict rule for everyone else, Simeon above all |
| D-015 | One canonical culprit for the Tsar's death; the four 1947 losses stay |
| D-016 | A few signposted early game-overs (Soviet occupation, royal state destroyed in civil war, nuclear catastrophe), each with a warning and a last-chance choice |
| D-017 | Threshold capability on assertive paths; a device only on the most extreme sub-ideologies; the engine's nuclear strike never used against populated places |

## Done

**Phase 0 (approved):** `CLAUDE.md`; `docs/DESIGN.md` (decisions D-001 to D-017); `docs/design/`
(ideologies, parliament, eras, wars and expansion, systems, map); `docs/lore/` (README, timeline,
world, factions, characters, secrets, geography); `docs/ROADMAP.md`, `docs/FILE_STRUCTURE.md`,
`docs/WRITING_GUIDE.md`, `docs/ASSETS.md`.

**Phase 1:** owner decisions folded into every affected document.

**1.2 Tooling** (usage in `tools/README.md`):
- `tools/validate.py`: syntax and braces, encoding, registers (`descriptor.mod`, `replace_path`,
  overrides, file names), duplicate IDs, the `BUR_` prefix (IDs, flags, variables, event targets),
  localisation (BOM, header, format, duplicates, missing keys for every definition, literal text,
  placeholder words, nested keys, scripted localisation, language parity), sprites and textures,
  focus trees (prerequisites, mutual exclusion, out-of-tree links, cycles, positions, empty focuses),
  events, references (events, focuses, trees, ideas, characters, ideologies, decisions, scripted
  effects and triggers, modifiers, GUI windows, tags, OOBs), the asset register, and the map
  (definition, bitmap, states, strategic regions, adjacencies, railways, supply nodes).
- `tools/gen_placeholders.py`, `tools/package.py`, `tools/map_backup.py`.
- 45 unit tests (`python3 -m unittest discover -s tools/tests -t tools`), with a clean fixture that
  must stay clean and a broken fixture with one planted error per check. All pass.

**1.5 The 1954 world (specification):** `docs/design/world_1954.md` — global setup (NATO as the only
faction at start, the Soviet bloc by guarantees until the Warsaw Pact event, the Balkan Pact and other
pacts as scripted relations, no engine wars at start, our own election on-action, leases, Austria,
Trieste, the Saar, colonies), border changes from vanilla 1936, and 87 countries with leader, ruling
ideology and sub-ideology, popularity, elections and bloc, plus the 1954 government changes Phase 3
must script. The validator check `world` (codes `SPEC_*`) keeps it consistent with
`docs/design/ideologies.md` and the tag register in `docs/design/map.md` §2. Trieste no longer gets
its own tag (map.md §1 updated).

## Alpha 0.1 contents

| Area | Files | Contents |
|---|---|---|
| Skeleton | `descriptor.mod`, `common/defines/BUR_defines.lua`, `common/bookmarks/BUR_1954.txt` | 1954.1.1 – 1977.1.1, one bookmark, Bulgaria first; `replace_path` for bookmarks and focus trees |
| Ideologies | `common/ideologies/00_ideologies.txt`, `BUR_ideologies_l_english.yml`, `interface/BUR_ideologies.gfx` | 14 ideologies, 55 sub-ideologies, faction names, placeholder icons |
| World | `tools/gen_world.py` → `BUR_world_leaders.txt`, `BUR_world_generated_effects.txt`, `BUR_world_l_english.yml`; `BUR_world_effects.txt` | 86 leaders, 1954 politics and country names, NATO faction, Soviet guarantees and satellite spirit, map corrections, fallback |
| Bulgaria | `BUR_BUL_characters.txt`, `BUR_bulgaria_effects.txt`, `BUR_meter_effects.txt`, `BUR_bulgaria_ideas.txt`, `BUR_traits.txt` | 14-person cast, 1954 popularities, 19 spirits, 6 national meters with threshold spirits, 240 seats in variables, investigation ladder |
| Events | `events/BUR_prologue.txt`, `BUR_succession.txt`, `BUR_truth.txt` | The Tsar's last week (9), the succession to spring 1954 (13), the investigation (2) |
| Focus trees | `BUR_regency_focus.txt`, `BUR_generic_focus.txt` | The Regency (32 focuses, seven branches), a generic 1954 tree (10) |
| Decisions | `BUR_regency_decisions.txt`, `categories/BUR_categories.txt` | The Regency Council category (meters and seats in its text) and 5 decisions |
| Art | `gfx/`, `thumbnail.png` | All placeholders (registered in `docs/ASSETS.md`) |

### Known gaps in alpha 0.1 (also told to players in `docs/release/README.md`)

- The map is vanilla's: no division of Germany, Korea or Vietnam, no Republic of China on Taiwan, no
  post-war Poland, no Free Territory of Pirin (tag `PIR`), no Varna lease. New tags (`PIR`, `NKR`, `DRV`
  and others in `world_1954.md` §6) do not exist yet, so their spec rows are skipped by the guards.
- Armies, navies, air forces and technology are vanilla's.
- Foreign countries have politics but no content; vanilla events can still fire where their
  conditions are met (vanilla focus trees are removed by `replace_path`).
- The parliament has no GUI; seats live in variables and are shown in the decision category text.
- The story ends in spring 1954 (`BUR_succession.13`); after that the game is a sandbox.

### Alpha items to check in the first `error.log`

Effects and syntax used without a vanilla reference: `promote_character`, `kill_country_leader`,
`white_peace = PREV`, `dismantle_faction`, `leave_faction`, `OVERLORD = { end_puppet = PREV }`, `release`,
`annex_country = { target transfer_troops }`, `transfer_state = PREV`, `hours =` in `country_event`,
`[?BUR_meter_x|0]` in localisation, `on_monthly_BUL`, the bookmark block format (`minor`, `"---"`,
empty `ideas`/`focuses`), the sprite names `GFX_ideology_<ideology>_group`, `GFX_select_date_1936`,
the decision icons `generic_political_actions` and `generic_army_support`, vanilla `GFX_goal_*` focus
icons, tech-bonus categories (`land_doctrine`, `industry`, `air_doctrine`, `naval_doctrine`), the
legacy ideology names, and every vanilla tag used in `BUR_setup_world_fixes`.

## To verify in 1.1 (needs the installed game)

The tools encode these assumptions; each must be checked against the installed version:

1. Sprite names the engine derives: idea `picture` → `GFX_idea_`, decision `icon` → `GFX_decision_`,
   decision category `icon` → `GFX_decision_category_` (`tools/validate_config.json`).
2. Localisation keys each definition needs: ideology `_noun` and `_desc`, sub-ideology `_desc`,
   focus `_desc`, decision and category `_desc` (`tools/checks/localisation.py`).
3. Whether `replace_path` also clears subfolders (`replace_path_includes_subfolders`).
4. Trigger and effect names in the reference tables (`tools/checks/references.py`), extended from
   the game's own script documentation.
5. Launcher `.mod` path style (`package.py` writes `path="mod/iron_rose"`).
6. Event namespace casing, scripted GUI properties, superevents, demilitarised zones,
   `load_focus_tree`, language slots, equipment with and without DLC, keeping nuclear bombs out of
   Bulgarian hands (from the roadmap), and the asset sizes marked *(verify)* in `docs/ASSETS.md`.
7. Validator run time and memory against the full vanilla install (parser speed is about 2.5 MB/s;
   add a parse cache if a full run is too slow).
8. Every tag marked `verify` or `new` in `docs/design/world_1954.md` §6, the 1936-only tags that must
   own nothing in 1954, and the vanilla states behind each border change in §3.

## Waiting on the owner

1. **Access to the installed game** (blocks 1.1 and all game script). Either share the Hearts of
   Iron IV folder through Remote Control in the Claude desktop app (Settings → Claude Code → Remote
   Control) so this session can read it, or give a path that the tools can read with `--vanilla`.
2. **Review of `docs/design/world_1954.md`** (optional before 1.1): the leaders, ideology mappings and
   popularity splits are design calls; corrections are cheap now and expensive once generated.

## Next steps

1. **Owner:** install alpha 0.1, start Bulgaria, play to spring 1954, send `error.log`, the game
   version and screenshots of the bookmark screen, the political screen and the Regency tree.
2. Fix everything in that log (this is the version check of 1.1 for the alpha's syntax).
3. 1.1 proper as soon as the game folder is reachable: validator with `--vanilla`, the lists above.
4. Then 1.5 history files from the spec (replacing the script corrections), 1.6 Bulgaria's states
   (Pirin, Varna), remove the legacy ideology groups (1.4), and finish Phase 1.

## Known issues

- Alpha 0.1 is untested in game (see *Rule 3 deviation*). The validator has not yet been run against
  real vanilla files; 71 non-`BUR_` names are unchecked until `--vanilla` is available.

## Accepted validator warnings

- None.

## Change log

| Date | Session | Summary |
|---|---|---|
| 2026-12-05 | 1 | Phase 0 design package written |
| 2026-12-05 | 1 | Phase 0 approved; decisions D-013 to D-017 folded in; Phase 1 started |
| 2026-12-05 | 1 | 1.2 Tooling: validator, map validators, placeholders, packaging, map backups, 34 tests |
| 2026-12-05 | 1 | Remote `Monkevr689/hoi4-mod` configured and pushed (owner's choice) |
| 2026-12-05 | 1 | 1.5 world specification for 1 January 1954 (87 countries) and its validator check; 45 tests |
| 2026-12-05 | 1 | Alpha 0.1 on the owner's request: skeleton, ideologies, generated 1954 world, Bulgaria's opening chapter, Regency tree; release branch; 48 tests |
