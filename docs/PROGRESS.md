# Progress

Update this file at the end of every session. A new session must be able to continue from here alone.

## Current state

- **Phase:** 1 — The mod loads. **Status:** started. Phase 0 approved by the owner on 2026-12-05.
- **Milestones:** 1.2 Tooling **done** (everything that does not need the game install).
  1.5 The 1954 world: **specification done** (`docs/design/world_1954.md`, checked by the validator);
  the history files are generated from it after 1.1.
  1.1 Access and version is **blocked** on access to the game; no game script is written before it.
- **Game version:** not yet checked (expected 1.20.x). Must be verified before any game code (1.1).
- **Vanilla access:** none yet. The game is on the owner's computer; this cloud container cannot see it.
  No computer is attached to the session (Remote Control lists no folders).
- **Git:** branch `main`, pushed to `origin` = GitHub `Monkevr689/hoi4-mod` (a **public** repository,
  the owner's choice on 2026-12-05). Push after every working session.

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

1. 1.1 as soon as the game is reachable: record the version, run the validator with `--vanilla`,
   resolve the list above and every *(verify)* item in the docs.
2. Then 1.3 (skeleton), 1.4 (ideologies), 1.5 (a generator writes `history/countries/` from the spec;
   state ownership from vanilla states), 1.6 (Bulgaria's states). No game script before 1.1.

## Known issues

- None in game code (there is none yet). The validator has not yet been run against real vanilla
  files; see item 7 above.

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
