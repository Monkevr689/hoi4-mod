# Prompt: Stage 1, the real 1954 map, borders, leaders and areas

For a Claude Code session on the owner's Windows laptop, in the `iron_rose` repository, with read
access to the game at `C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV`.
Do this in parts. Finish and commit a part before starting the next. If you run out of usage, stop at a
part boundary, update `docs/PROGRESS.md` ("MAKE IT REAL", Stage 1) with the part you finished and the
part you are on, commit and push. The next session continues from there.

## Rules (never break)
1. Read first: `CLAUDE.md`, `docs/PROGRESS.md`, `docs/design/world_1954.md`, `docs/WORLD_1954.md`,
   `docs/LEADERS_1954_1976.md`, `docs/design/map.md`, `docs/REPLACED_PATHS.md`, `docs/STYLE_GUIDE.md`.
2. **Never edit the game folder or the owner's other mods.** Never commit Paradox files, logs or
   unlicensed images. Copy nothing from TNO or any other mod. Original work only.
3. **Do not guess file formats.** Open the vanilla file of this game version and match it exactly (record
   the version in `docs/PROGRESS.md`; the owner reports 1.20.1).
4. `replace_path` only for a folder we fully replace, each with a row in `docs/REPLACED_PATHS.md` saying
   why. When a replaced folder is one vanilla files depend on, supply every file and ID the remaining
   game scripts still reference, or replace those too.
5. `BUR_` prefix on every new ID. Localisation UTF-8 with BOM. Real people: no invented quotes or private
   lives (Boris III may be quoted). Simeon II is never killed or humiliated. No atrocity, deportation or
   population-exchange mechanics. No DLC dependency.
6. After every change run: `python tools/validate.py --vanilla "<game path>"`, the unit tests
   (`cd tools; python -m unittest discover -s tests -t .`) and the generator `--check`s. Never commit with
   new errors. Never call something working until a check shows it, and say what only the owner can test
   in the game.
7. Commit after each part: `[P1] <area>: <summary>`, ending with the attribution lines your session gives.
   Push to `main` (and publish with `tools/publish_release.py` when a part is a releasable build).
   No pull requests.

## Part 0: measure (do first)
Run, from the repo:
```
python tools/leakage_report.py --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV" --out docs/LEAKAGE.md
python tools/world_check.py --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV" --out world_check.md --previews previews
python tools/state_report.py --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV"
```
Read the three outputs. Commit `docs/LEAKAGE.md` (not `world_check.md` or `previews/`; keep those untracked).
Write in `docs/PROGRESS.md` what vanilla still loads and the first list of problems.

## Part 1: read the game, record the facts
Without writing mod files yet, read these in the game and write what you found (names, formats, counts,
anything odd) in `docs/design/vanilla_facts.md` (our own words; no pasted Paradox files):
`common/country_tags`, `history/countries` (file naming, what every file sets), `history/states`
(format, IDs, which states hold victory points, buildings, resources), `history/units`,
`history/general`, `map/definition.csv`, `map/provinces.bmp` (size and colour use), `map/adjacencies.csv`,
`map/supply_nodes.txt`, `map/railways.txt`, `map/strategicregions`, `common/bookmarks`, `common/countries`
(colours), `common/characters`, `common/ideologies`. Note which game scripts reference our replaced
`common/national_focus` and bookmarks.

## Part 2: states and ownership (borders as data, no bitmap edits yet)
Replace `history/states` (add it to `docs/REPLACED_PATHS.md`). Supply every state ID the map, strategic
regions, supply, the game's scripts and AI files use. For each state set the 1 January 1954 owner,
controller, cores and claims from `docs/design/world_1954.md` and `docs/WORLD_1954.md`: the real 1954
borders of the world, with the Balkans in detail and Bulgaria as the bible says (Rila Armistice borders,
Free Territory of Pirin, no engine wars at start). Buildings, manpower and victory points must be
plausible for 1954, not 1936. Prefer generating the files by a tool (`tools/gen_states.py`, with `--check`
and tests) so the data stays reproducible and is not hand-typed.
Done when `world_check.py` reports no NO_OWNER, TWO_DEFINITIONS, PROVINCE_TWO_STATES or
VANILLA_HISTORY_LOADS for `history/states`, and the previews show the 1954 map (Europe and Balkans).

## Part 3: countries and leaders
Replace `history/countries`: one file for every tag in `common/country_tags`, each with a capital that is a
real state ID owned by it, 1954 ruling party and ideology, a leader, laws, stability and support, research
and ideas that exist, and NO completed vanilla focuses. Use the existing `tools/gen_world.py`,
`tools/gen_leaders.py` and `tools/gen_history.py` (extend them; do not hand-write 80+ files). Leaders,
cabinets and commanders come from `docs/LEADERS_1954_1976.md`. NATO is an engine faction from the start
(per `docs/design/world_1954.md` §2); no Soviet faction until the Warsaw Pact event of 14 May 1955; the
Balkan Pact is scripted, not a faction. Add the 1954 bookmark with a start date of 1954.1.1, Bulgaria first.
Done when `world_check.py` reports no COUNTRY_NOT_1954, NO_HISTORY, NO_CAPITAL, CAPITAL_NOT_OWNED,
NO_RULING_PARTY, NO_LEADER, WAR_AT_START, FACTION or FOCUS_IN_HISTORY, and the game's own
`complete_national_focus` lines are gone.

## Part 4: armies and diplomacy
Replace `history/units` with 1954 orders of battle that use only equipment and unit types that exist in
the game as it stands (Stage 2 changes the research tree later). Bulgaria's forces follow
`docs/design/systems.md` §4.1. Diplomatic starting relations, guarantees and alliances follow the bible.
Check `history/general` and `history/diplomacy`.

## Part 5: the map bitmap and new areas (only if the design needs them)
Only after Parts 2 to 4 load cleanly. Back up first (`python tools/map_backup.py`), edit borders and any
new provinces for the Balkans per `docs/design/map.md` (Free Territory of Pirin, Bulgarian Macedonia and
Thrace borders), run the map validators (`tools/mapcheck`), and show before and after preview PNGs.
Every province in exactly one state and one strategic region, unique colours, definition.csv consistent.

## Part 6: prove it, ship it
1. `python tools/validate.py --vanilla ...`, all tests, all `--check`s, `world_check.py`: no problems.
2. `python tools/leakage_report.py --vanilla ... --out docs/LEAKAGE.md`: `history/countries`,
   `history/states` and `history/units` read "ours".
3. Update `docs/PROGRESS.md`, `docs/REPLACED_PATHS.md`, `docs/LEAKAGE.md`, `tools/README.md`.
4. Build and publish: `python tools/package.py`, then `python tools/publish_release.py --phase 1 --push`
   with the attribution trailers. Install into the owner's mod folder with `python tools/install.py`
   (it only touches `mod/iron_rose/` and `mod/iron_rose.mod`).
5. Final message: what changed, what is still vanilla, the release link
   (https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip), and three things to look at in
   game. Say plainly that nothing is verified in the game until the owner runs it and sends
   `Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log`; then read it and fix every error from
   our files.
