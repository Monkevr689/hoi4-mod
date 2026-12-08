# Iron Rose tools

Python 3.10 or newer. The validator, packager and map tools use the standard library only (numpy is
used for map bitmaps if installed). The art and interface tools (`gen_art.py`, `import_art.py`,
`gen_gui.py`, `preview_gui.py`) also need **Pillow** and **numpy** (`pip install pillow numpy`); their tests are
skipped without them. Run everything from the repository root. None of these tools ever writes to the
game install.

| Tool | What it does |
|---|---|
| `validate.py` | The master validator. Run after every change; never commit with errors |
| `gen_placeholders.py` | Creates marked placeholder art for every `needed` row in `docs/ASSETS.md` |
| `map_backup.py` | Timestamped backups of `map/` and `history/states/`; run before every map edit |
| `package.py` | Validates, then builds a clean release copy in `dist/` (folder, zip, launcher `.mod`) |
| `install.py` | Validates, packages and installs the build into the user data `mod` folder (only `mod/iron_rose/` and `mod/iron_rose.mod`; refuses the game folder and other mods) |
| `errorlog.py` | Saves a dated copy of the game's `error.log` in `backups/logs/` and writes a report: lines from our files, by file; vanilla lines, by pattern; the rest |
| `gen_world.py` | Writes the 1954 world leaders, start-of-game politics and blocs from `docs/design/world_1954.md` |
| `gen_leaders.py` | Writes the successions 1954–1976, start cabinets and commanders of the major powers and Balkan states from `docs/LEADERS_1954_1976.md` |
| `gen_history.py` | Writes `history/countries/<TAG> - Iron Rose.txt` for every country with Iron Rose characters (the only place the game allows `recruit_character`) and `BUR_check_history`, which logs to `game.log` any country whose file did not load |
| `publish_release.py` | Packages the committed state and replaces the build on the `release` branch (mod folder, launcher file, INSTALL.txt, RELEASE_NOTES.md, README, LORE); `--push` pushes it |
| `state_report.py` | Lists every state with owner, controller, cores and claims on 1 January 1954 (game files plus the mod's) and flags what does not fit the 1954 spec |
| `leakage_report.py` | Stage 0 of "MAKE IT REAL": which game files still load in each area (history, focus, technologies, ideas, characters, countries, interface, map); writes `docs/LEAKAGE.md` |
| `world_check.py` | Stage 1 check: state owners, no-owner and doubly-defined states, 1936 countries, leaders, capitals, wars, factions, focus completions, proof that no game history file loads; map previews by owner |
| `gen_art.py` | Writes every texture: the procedural art (portraits, event and superevent pictures, ideology icons, interface textures) and the owner's icons at game size; keeps `docs/ASSETS.md` in step |
| `import_art.py` | Cuts the owner's icon sheets in `art_raw/` into icons (black background removed), holds the table of which icon each focus, spirit, technology and superevent uses, makes a contact sheet, and imports single pictures named after a placeholder (`--drops` lists them) |
| `gen_gui.py` | Writes the custom interface and the minigame plumbing (windows, sprites, scripted GUIs, scripted localisation, generated effects and triggers) |
| `gen_assembly.py` | Writes the Assembly Vote: six bills, the count, the parliamentarian's tools, the result events and their texts; `--balance` prints each bill's chance to pass |
| `gen_superevents.py` | Every superevent as one table of data; writes their effects, localisation and debug preview decisions; `--report` lists them with picture and caller; `--check` |
| `gen_sound.py` | Synthesises the superevent sting (`sound/BUR_superevent_sting.wav`); original, deterministic; `--check` |
| `art_batch.py` | Stage 5: the one command after each upload to `art_raw/`: says what each file is, imports it (sheets sliced, black removed by edge flood fill, DDS written, sprites registered), rewrites the prompts, the register and the credits, and draws `docs/art/CONTACT_SHEET.jpg`; exits 1 if a file matches nothing |
| `asset_register.py` | Writes `docs/ASSET_REGISTER.md` (every temporary, final, vanilla and missing image with file, size, format, status and licence) and the player's `CREDITS.md`; `--check` also fails on an unregistered image, a missing file, a wrong size or an unknown licence |
| `art_prompts.py` | Writes `docs/ART_PROMPTS.md`: an image prompt, file name and size for every placeholder in `docs/ASSETS.md` (real people get a request for a licensed photograph instead); `--check` |
| `preview_gui.py` | Renders the custom windows to PNG with their longest possible texts, and reports text overflow, labels too wide for buttons and overlaps; with `--screen`, lays them out on a 1920×1080 or 2560×1440 screen and reports windows off the screen or over the top bars |

## validate.py

```bash
python3 tools/validate.py
```

```bash
python3 tools/validate.py --vanilla "C:/Program Files (x86)/Steam/steamapps/common/Hearts of Iron IV"
```

The vanilla path can also be set once in the `HOI4_VANILLA` environment variable. Without it, only
our own names (`BUR_` prefix) can be checked; other names are counted, and `--verbose` lists them.
Other options: `--strict` (warnings fail too), `--json`, `--only <check>` (repeatable), and
`--map auto|full|off` (`full` always reads `provinces.bmp`).

Exit code: 0 clean, 1 errors (or warnings with `--strict`), 2 bad usage.

### What it checks

| Check | Codes |
|---|---|
| Syntax | `UNBALANCED_BRACE` (with a hint where the `}` is probably missing), `PARSE_ERROR`, `ENCODING` |
| Registers | `DESCRIPTOR`, `REPLACE_PATH_UNREGISTERED`, `REPLACE_PATH_EMPTY`, `OVERRIDE_UNREGISTERED`, `FILE_NAME_PREFIX` |
| Duplicates | `DUPLICATE_ID` for focuses, trees, events, ideas, decisions, categories, characters, advisor tokens, ideologies, scripted effects/triggers/GUIs/localisation, modifiers, sprites, GUI windows, tags |
| Engine rules | `TAG_UNKNOWN` (tag neither in the game's list, `tools/data/vanilla_tags.txt`, nor the mod's), `RECRUIT_OUTSIDE_HISTORY`, `HISTORY_RECRUIT_LAST`, `HISTORY_FILE_TAG`, `GUI_ORIENTATION`, `ON_ACTION_UNKNOWN`, `ON_STARTUP_SCOPE`, `EQUIPMENT_TYPE` (`checks/engine.py`; each one an error the game reported for 0.3.0) |
| Prefix | `PREFIX`: every ID, flag, variable and event target we create starts with `BUR_` |
| Localisation | `LOC_NO_BOM`, `LOC_BAD_HEADER`, `LOC_BAD_LINE`, `LOC_FILENAME`, `LOC_DUPLICATE`, `LOC_MISSING`, `LOC_MISSING_DESC`, `LOC_LITERAL`, `LOC_PLACEHOLDER`, `LOC_SCRIPTED_MISSING`, `LOC_LANG_PARITY`, `LOC_TAB`, `LOC_INDENT` |
| Graphics | `GFX_MISSING`, `GFX_TEXTURE_MISSING`, `GFX_TEXTURE_CASE` |
| Focus trees | `FOCUS_MISSING_REF`, `FOCUS_OUT_OF_TREE`, `FOCUS_CYCLE`, `FOCUS_MUTEX_ASYMMETRIC`, `FOCUS_SAME_POSITION`, `FOCUS_EMPTY`, `FOCUS_NO_ICON`, `FOCUS_NO_ID`, `FOCUS_EMPTY_BLOCK`, `TREE_NO_ID`, `TREE_NO_COUNTRY`, `TREE_MISSING` |
| Events | `EVENT_ID_FORMAT`, `EVENT_NAMESPACE`, `EVENT_MULTI_NAMESPACE`, `EVENT_NO_TITLE`, `EVENT_NO_DESC`, `EVENT_NO_OPTION`, `EVENT_OPTION_NO_NAME`, `EVENT_MISSING` |
| References | `REF_UNDEFINED` (ideas, characters, ideologies, decisions, scripted effects/triggers, modifiers, tags), `GUI_WINDOW_MISSING`, `OOB_MISSING`, `TAG_FILE_MISSING` |
| Assets | `ASSET_REGISTER`, `ASSET_MISSING`, `ASSET_SIZE`, `ASSET_UNREGISTERED` |
| Map | `MAP_DEFINITION`, `MAP_BMP`, `MAP_STATE`, `MAP_REGION`, `MAP_ADJACENCY`, `MAP_RAILWAY`, `MAP_SUPPLY` |
| World spec | `SPEC_TABLE`, `SPEC_TAG` (format, duplicates, `new` tags registered in `docs/design/map.md` §2), `SPEC_IDEOLOGY` (keys from `docs/design/ideologies.md`, sub-ideology belongs to the ruling ideology, Bulgarian sub-ideologies only on `BUL`), `SPEC_POPULARITY` (adds up to 100, ruling ideology present), `SPEC_FIELD` (elections, blocs, one leader per bloc), `SPEC_SOURCE` |

Accepted warnings go in `validate_config.json` under `"accepted"` as
`{"code": "...", "path": "glob", "contains": "text"}` and are listed in `docs/PROGRESS.md`.

## install.py and errorlog.py (on the owner's computer)

```bash
python tools/install.py                 # validate, package, install into the user data mod folder
python tools/install.py --dry-run       # report what would change
python tools/errorlog.py                # copy logs/error.log to backups/logs/ and write a report
```

Both find the user data folder from `--user-data`, then `$HOI4_USER_DATA`, then
`Documents/Paradox Interactive/Hearts of Iron IV` under the home folder. `install.py` writes only
`mod/iron_rose/` (with a marker file, so it never replaces a folder it did not install) and
`mod/iron_rose.mod` (with the absolute path the launcher reads). It refuses a folder that looks like
the game install. Game logs are never committed: `*.log` and `logs/` are in `.gitignore`.

## Tests

```bash
python3 -m unittest discover -s tools/tests -t tools
```

`tests/fixtures/clean` must stay free of issues; `tests/fixtures/broken` holds one planted error
per check, and the test fails if any is missed or anything unplanted is reported.

`tests/test_style.py` checks the texts that `docs/STYLE_GUIDE.md` §10 lists as rewritten to the
guide: no phrase from the banned table in §6 (read from the guide itself), no one-line paragraph in
an event description, no rhetorical question or exclamation mark in narration, no intensifier,
-ize spelling or sentence over 40 words, no number of 10 or more in words outside speech and clock
times, and no "joint session" or "Speaker". When a further text is
rewritten, add it to §10 and to the test's list.

## Layout

```
tools/
├── validate.py, gen_placeholders.py, map_backup.py, package.py, gen_world.py, gen_leaders.py
├── gen_art.py, import_art.py, gen_gui.py, gen_assembly.py, preview_gui.py, state_report.py
├── leakage_report.py, world_check.py, gen_superevents.py, gen_sound.py
├── asset_register.py, art_batch.py
├── validate_config.json   prefixes, ignored folders, derived sprite names, map limits, accepted issues
├── burlib/                script parser (pdx), localisation reader, project model, index, report,
│                          image writers, asset register, world spec reader (worldspec),
│                          world bible and leaders readers (bible, leaders), shared portraits
├── checks/                one module per validator check
├── mapcheck/              map data readers, BMP reader, map validators
└── tests/                 unit tests and fixtures
```

## gen_world.py

```bash
python3 tools/gen_world.py
```

Reads the country tables in `docs/design/world_1954.md` (after the validator's `world` check passes)
and writes three files that are never edited by hand:
`common/characters/BUR_world_leaders.txt`, `common/scripted_effects/BUR_world_generated_effects.txt`
and `localisation/english/BUR_world_l_english.yml`. Bulgaria is skipped (written by hand). Every
country block is guarded by `country_exists`. Rerun after every change to the spec;
`python3 tools/gen_world.py --check` exits 1 if the generated files are out of date.

## gen_leaders.py

```bash
python3 tools/gen_leaders.py
```

Reads `docs/LEADERS_1954_1976.md` (successions, start cabinets, commanders, the trait names of §3) and
the 1954 leader of each country from `docs/design/world_1954.md`, and writes four files that are
never edited by hand: `common/characters/BUR_world_cabinets.txt`,
`common/scripted_effects/BUR_world_cabinet_effects.txt` (`BUR_setup_world_cabinets`, called from
`BUR_on_startup`), `events/BUR_world_succession.txt` (namespace `BUR_wsuc`: one event per succession,
`.1001` onwards for commanders who arrive later) and
`localisation/english/BUR_world_cabinets_l_english.yml`. Bulgaria is written by hand and only
tested. It refuses to write while the document has problems: dates out of order, unknown ideologies
or traits, a shift without a change of ruling ideology, one person with two ideologies, a minister
who later leads (outside Bulgaria). `--check` exits 1 if the files are out of date.

Event numbers live in `tools/gen_leaders_ids.json`, which the generator updates and which is
committed with everything else: a succession keeps its number when rows around it change, and a
removed row's number is never given out again (`docs/FILE_STRUCTURE.md`). A corrected date or name
counts as a new row.

The advisor traits themselves are hand-written in `common/country_leader/BUR_advisor_traits.txt`.
Portraits come from `burlib/portraits.py`: a stable hash of the character id picks one of the shared,
marked placeholder busts that `gen_art.py` draws.

## gen_art.py

```bash
python3 tools/gen_art.py [--only TEXT] [--sheet contact.png]
```

Draws every generated image from code (no source images, nothing taken from other mods): duotone
sepia with grain, vignette and a rust accent. Portraits are anonymous figures, never likenesses.
Placeholder art is stamped **PROVISIONAL** and registered as `placeholder` in `docs/ASSETS.md`;
interface textures are registered as `final`. The output is deterministic (fixed seeds), so rerunning
it changes nothing unless the code changed. `--only` limits the run to names containing the text;
`--sheet` also writes a contact sheet of everything drawn. The owner's icons are written here too, from
`import_art.py`. A file the tool no longer makes is deleted, and its register row removed.

## import_art.py

```bash
python3 tools/import_art.py --sheet contact.png --missing
```

The owner's art lives in `art_raw/` (source sheets, never shipped; see `art_raw/README.md`). This tool:

1. finds the panels of each sheet (grey separator lines) and the 3 × 3 icons in each panel, cutting at
   the emptiest line near each third;
2. removes the black background with a flood fill from the edge of each icon: only dark pixels
   *connected to the edge* become transparent, so dark parts inside an icon (shadows, a black eagle,
   a dark doorway) stay; dim smoke and glow fade out softly instead of being cut;
3. un-mixes the black from soft edges (the sheet is the icon composited over black, so dividing by the
   alpha gives the true colour; a test checks that the result over black matches the sheet), fades
   icons that touch the edge of their cell, and trims;
4. fits each icon to its game size on a transparent canvas: focus 95 × 85, spirit 64 × 64,
   technology 64 × 64; superevent collages are cropped to 900 × 420.

The tables at the bottom (`FOCUSES`, `SPIRITS`, `TECHNOLOGIES`, `SUPEREVENT_ART`) are the only place
that says which icon goes where; after changing one, run `gen_art.py` then `gen_gui.py`. Every icon of
every sheet is written and gets a sprite, used or not (`GFX_BUR_goal_<icon>`,
`GFX_idea_BUR_icon_<sheet>_<icon>`, `GFX_BUR_tech_icon_<icon>`), so new content can pick one by name.
`--sheet` draws every icon at game size on a dark and a light panel (holes in an icon show on the
light one) with where it is used; `--missing` lists focuses, spirits and technologies without an icon.
A new sheet with the same grid needs only a file name and a list of names in reading order.

## gen_gui.py

```bash
python3 tools/gen_gui.py [--check]
```

Writes, and owns, these files (never edit them by hand): `interface/BUR_ui.gui`,
`interface/BUR_ui.gfx`, `interface/BUR_ideas.gfx`, `interface/BUR_goals.gfx`,
`interface/BUR_goals_shine.gfx`, `interface/BUR_tech_icons.gfx`, `common/scripted_guis/BUR_ui.txt`,
`common/scripted_localisation/BUR_scripted_loc.txt`, `common/scripted_effects/BUR_meter_effects.txt`,
`common/scripted_effects/BUR_generated_effects.txt` and
`common/scripted_triggers/BUR_generated_triggers.txt`. The cache networks, the Bureau's projects, the
meters and the superevents are tables at the top of the file. Texts live in the hand-written
`localisation/english/BUR_ui_l_english.yml`, `BUR_caches_l_english.yml` and `BUR_bureau_l_english.yml`.
`--check` exits 1 if the generated files are out of date.

## gen_assembly.py

```bash
python3 tools/gen_assembly.py [--check] [--balance]
```

Writes, and owns, `common/scripted_effects/BUR_assembly_effects.txt`,
`common/scripted_triggers/BUR_assembly_triggers.txt`, `common/decisions/BUR_assembly_decisions.txt`,
`common/ideas/BUR_assembly_ideas.txt`, `common/scripted_localisation/BUR_assembly_scripted_loc.txt`,
`events/BUR_assembly.txt` and `localisation/english/BUR_assembly_l_english.yml`. The parties, the bills
and their stances, and the price of every tool are tables at the top of the file; the rules are in
`docs/design/parliament.md` §6.1. `gen_gui.py` takes the party list and the window's buttons from it, so
run `gen_gui.py` after changing those. The count is also written in Python (`count`): `--balance` prints
every bill's votes and chance to pass, and `tests/test_assembly.py` runs the generated script through a
small interpreter and checks it counts the same votes.

## art_batch.py and asset_register.py (art, Stage 5)

```bash
python3 tools/art_batch.py [--sheet docs/art/CONTACT_SHEET.jpg]
python3 tools/asset_register.py [--check] [--vanilla PATH]
```

Run `art_batch.py` after every upload to `art_raw/`. A file is recognised by its name: one of the owner's
sheets (`import_art.SHEETS`, `BANNER_FILE`), a 3 × 3 icon sheet (`import_art.DROP_SHEETS`, one prompt in
`docs/ART_PROMPTS.md` per sheet), a single picture named after a placeholder (its **Save as** name), or a
photo listed in `import_art.PHOTOS` whose licence is in `art_raw/README.md`. Anything else is listed as
matching nothing and left alone. Icons lose their black background by a flood fill from the edge of each
cell, so black inside an icon (a hole, an outline, a shadow) stays opaque (`tests/test_art_pipeline.py`
plants such icons). `asset_register.py` reads sizes and formats from the files; with `--vanilla` it also
measures the game's images that our content names.

## gen_superevents.py

```bash
python3 tools/gen_superevents.py [--check] [--report]
```

Writes, and owns, `common/scripted_effects/BUR_superevent_effects.txt`,
`common/decisions/categories/BUR_debug_categories.txt`, `common/decisions/BUR_debug_decisions.txt` and
`localisation/english/BUR_superevents_l_english.yml`. A superevent is one `Superevent(...)` entry: id,
key, group, headline, place, quote, attribution, context, placeholder scene, art prompt (REAL PLACE or
FICTIONAL), what calls it, and optionally a global flag that limits it to one showing. Ids never change
once shipped (saves store them). After adding one, run `gen_art.py` (placeholder picture and
`docs/ASSETS.md`), `gen_gui.py` (window, sprite, scripted localisation) and `art_prompts.py`.
`tests/test_superevents.py` checks the table covers the brief, that no real person but Boris III is
quoted, and every generated piece. The debug decisions are visible only in a game started with `-debug`.

## gen_sound.py

```bash
python3 tools/gen_sound.py [--check]
```

Writes `sound/BUR_superevent_sting.wav` (3.4 s, mono, 44.1 kHz, 16-bit) from numpy alone. The game does
not play it until `gen_superevents.SOUND_VERIFIED` is set, after the sound definition format has been
matched to a game file (`docs/design/systems.md` §6.4).

## preview_gui.py

```bash
python3 tools/preview_gui.py OUT_DIR [--window NAME] [--screen 1920x1080 --screen 2560x1440]
```

Draws each window of `interface/BUR_ui.gui` with its textures and English texts. Every text is filled
with its longest possible value (the longest branch of a scripted localisation, three-digit numbers),
so the preview is the worst case. A window with two modes (the Assembly: elements named `_idle_` and
`_vote_`) is drawn twice, as `NAME.png` and `NAME_vote.png`. It reports `OVERFLOW`, `WIDE` and `OVERLAP` and exits 1 if there are
any; a test runs it. It is a layout check, not a screenshot: the game's fonts differ slightly, and
colour codes (`§Y`) are not drawn.

With `--screen WxH` it also places every window by its position and orientation on a screen of that
size, under a band for the game's own top bar (64 px, an assumption until checked in game), and saves
`screen_<W>x<H>_<window>.png`. It reports `OFFSCREEN` for a window that does not fit and `TOPBAR` for
one that starts above the bottom of our top bar. The tests check both resolutions of Stage 3.

## state_report.py

```bash
python3 tools/state_report.py --vanilla "PATH/TO/Hearts of Iron IV" --out state_report.md [--strict]
```

The Stage 1 checklist. Reads the state history files the game would load (the mod's, plus the
game's unless replaced), applies dated history blocks up to `--date` (default 1954.1.1) and writes one
row per state with its owner, controller, cores, claims and flags. It compares owners with the
countries of `docs/design/world_1954.md`, and with `docs/design/states_1954.md` (state ID → `Owner
1954`) once that table exists. Flags marked `!` (`OWNER_NOT_IN_SPEC`, `CONTROLLER_DIFFERS`,
`EXPECTED_OWNER`, `CAPITAL_NOT_OWNED`, `SPEC_COUNTRY_LANDLESS`) must be fixed before Stage 1 is
finished; `--strict` exits 1 while any remain. Start-of-game scripts are not applied: the report shows
the history files themselves. Without the game folder it lists only the mod's own states and says so.

## leakage_report.py

```bash
python3 tools/leakage_report.py --vanilla "PATH/TO/Hearts of Iron IV" --out docs/LEAKAGE.md [--list 25]
```

Stage 0 of the owner's brief "MAKE IT REAL". For each area the brief names it counts the game's files,
the mod's files, the game files that still load (all except those in a folder replaced with
`replace_path`, which covers that folder and not its subfolders, and those overridden by a file of the
same path), and gives a status: `ours`, `mixed`, `vanilla`, `EMPTY` (replaced with nothing in it) or
`absent`. It lists the game files still loading, 25 per area by default. Without the game folder it
proves only what the mod alone shows (a replaced folder loads no game file; an area where the mod ships
nothing is wholly vanilla) and marks the rest `?`. Re-run after every stage.

## world_check.py

```bash
python3 tools/world_check.py --vanilla "PATH/TO/Hearts of Iron IV" --out world_check.md --previews previews/
```

The Stage 1 check. Reads the history files the game would load, applies dated blocks up to `--date`
(default 1954.1.1) and reports `VANILLA_HISTORY_LOADS` (or `NOT_PROVEN` without the game files, unless
the folder is replaced), `NO_OWNER`, `TWO_DEFINITIONS`, `PROVINCE_TWO_STATES`, `COUNTRY_NOT_1954`,
`NO_HISTORY`, `NO_CAPITAL`, `CAPITAL_NOT_OWNED`, `NO_RULING_PARTY`, `NO_LEADER` (no recruited character
or `create_country_leader` with a `country_leader` role in the ruling party's ideology), `WAR_AT_START`,
`FACTION` (NATO is the only faction at the start, with the members of `docs/design/world_1954.md` §2) and
`FOCUS_IN_HISTORY`. `--out` writes every state's owner. `--previews` renders `world.png`, `europe.png`
and `balkans.png` coloured by owner from `map/provinces.bmp`, `map/definition.csv` and the countries'
map colours (`common/countries/colors.txt`, else the country file); needs Pillow and numpy. Exits 1 while
any problem remains.

