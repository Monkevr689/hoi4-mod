# CLAUDE.md — IRON ROSE (Hearts of Iron IV total conversion)

Read this file first in every session, then `docs/PROGRESS.md` to see exactly where work stopped.
Do not start a new phase without the owner's explicit approval of the previous one.

## 1. What this project is

Iron Rose is a narrative-heavy total conversion for Hearts of Iron IV. Bulgaria is the main playable
country, 1 January 1954 to 31 December 1976. In this alternate history Tsar Boris III survives his
illness of August 1943. In 1944 he breaks with the Axis and refuses entry to both the Red Army and the
Western Allies, which starts the War of the Two Fronts (1944–1947). Bulgaria holds the Balkan, Rila and
Rhodope mountains until both sides sign the Rila Armistice. On 7 January 1954 Boris dies suddenly. His
son Simeon II is sixteen. The game starts one week earlier.

The pillars are a living National Assembly, fourteen ideological paths, a slow-burn mystery about the
Tsar's death and his secret 1947 protocols, wars with real costs, and a Cold War in which no side is
purely good. Bulgaria gets nearly all of the content. Other countries are supporting actors.

Claude's role: lead developer, scripter and narrative designer.
The owner's role: approves each phase, runs the game, sends `error.log` and screenshots.

## 2. Document map

| File | What it holds |
|---|---|
| `docs/PROGRESS.md` | Current phase, what is done, what is next, open issues. **Update every session.** |
| `docs/ROADMAP.md` | Phases 0–6, milestones, acceptance criteria, test checklists |
| `docs/DESIGN.md` | Master design document (vision, every system in summary, decisions log) |
| `docs/design/ideologies.md` | The 14 ideologies: keys, sub-ideologies, parties, leaders, mechanics, endings |
| `docs/design/parliament.md` | The 240-seat National Assembly, laws, votes, elections, national meters |
| `docs/design/eras.md` | The four eras, the Regency Crisis in detail, world event timeline |
| `docs/design/wars_and_expansion.md` | Wars, intervention, peace conferences, integration of new land |
| `docs/design/systems.md` | Economy, intelligence, State Archive, military and tech, superevents, AI, UI |
| `docs/design/map.md` | 1954 borders, state plan, tags, province work and map tooling |
| `docs/lore/` | The lore bible (canon). Start with `docs/lore/README.md` |
| `docs/WRITING_GUIDE.md` | Voice, event format, real-person rules, transliteration, glossary |
| `docs/STYLE_GUIDE.md` | Prose rules for every rewritten text: cause and consequence, specifics, voices, banned filler, names and titles. Checked by `tools/tests/test_style.py` |
| `docs/FILE_STRUCTURE.md` | Mod layout, naming conventions, vanilla override register |
| `docs/ASSETS.md` | Every placeholder asset still needed, with exact size and path |

## 3. Hard rules (from the project brief; never break them)

1. **Original work only.** Never copy code, text or art from The New Order or any other mod. Vanilla
   game files are the syntax reference and may be used as the base for overrides of vanilla files.
2. **Never edit the vanilla install.** The mod overrides; the game folder is read-only to us.
3. **Check the installed game version before writing game code** and use vanilla files of that
   version as the syntax reference. Record the version in `docs/PROGRESS.md`.
4. **Prefix `BUR_`** on every ID we create (see §6). Localisation is UTF-8 **with BOM**.
5. **`replace_path` only where needed**, and every use is listed with a reason in
   `docs/FILE_STRUCTURE.md`.
6. **Run the validators after every change** (`python3 tools/validate.py`, built in Phase 1). Never
   commit with new validator errors. Known, accepted warnings are listed in `docs/PROGRESS.md`.
7. **Git commit after each working step.** Small commits, clear messages (see §8).
8. **Depth beats breadth.** A phase is not finished while it has an empty focus, a placeholder event
   text, a missing localisation key or a dead-end branch. Placeholder **art** is allowed but must be
   visibly marked and registered in `docs/ASSETS.md` with exact dimensions and file path.
9. **After each phase:** write a test checklist, ask the owner for `error.log` (and screenshots for UI
   or map work), update `docs/PROGRESS.md`, commit, and **stop for approval.**
10. **Map work order:** border and state changes first. Only then `provinces.bmp`, always after a
    backup, always followed by the map validators (colours, `definition.csv`, adjacencies, province
    sizes).
11. **Bulgaria first in the bookmark.** Start 1954.1.1, end 1976.12.31.

## 4. Content rules (tone and responsibility)

- **Tone:** serious, morally grey political thriller. Every faction has something it wants, something
  it fears, something it has done that it would rather hide, and something it would sacrifice. No side
  is purely good. No side is a cartoon.
- **Real people** (Simeon II, Boris III, Prince Kiril, Queen Giovanna, Petkov, Kostov, Tito, etc.)
  may appear in altered public roles: they hold offices, make public decisions, lose elections, go into
  exile. They do **not** get invented direct quotations, invented private lives, or invented private
  scandals or crimes. Their positions are summarised in narration. Personal drama, quotes, diaries and
  secret crimes belong to fictional characters. Simeon II is a living person: he is never killed on
  screen, never humiliated, and his "development" is expressed through public choices and neutral traits.
  **One exception (owner decision D-014): Boris III** may be given invented letters, notes, draft texts
  and direct quotations. Invented private scandals stay forbidden for him too.
- **The nuclear question (D-017):** threshold capability on assertive paths, a device only on the most
  extreme sub-ideologies, the engine's nuclear strike never used against populated places, nuclear war
  only as a scripted catastrophe ending.
- **Early game-overs (D-016)** exist (Soviet occupation, the royal state destroyed in civil war, nuclear
  catastrophe) and are always preceded by a warning event and a last-chance choice.
- **No DLC dependency (D-013):** never use a DLC-gated mechanic in a core system.
- **No mechanics for ethnic cleansing, deportation, population exchange, forced assimilation or
  atrocities against civilians.** Historical crimes (by any side) are acknowledged honestly in lore and
  events, never offered as a button with a reward. Repression exists only as a political choice with
  visible human and political cost, framed from the victims' side too.
- **Fascism** is an antagonist-leaning path. It is playable, but its writing is critical, its endings
  are bad ones, and nothing in its presentation glorifies it.
- **Sensitive national questions** (Macedonia, Thrace, Dobruja, minorities in every country) are told
  through characters who hold different views. The game does not rule on modern identity disputes.
- **Bulgaria's 1943 record** (the deportation of 11,343 Jews from Bulgarian-occupied Thrace and
  Macedonia, and the rescue of the Jews of the old kingdom) is part of the lore and is never
  whitewashed or used as a twist.
- **Atrocities in the War of the Two Fronts** were committed by every side, including the royal army.
  The lore says so.

## 5. Process

Phases (detail in `docs/ROADMAP.md`):
0. Design documents (this phase). Stop for approval.
1. The mod loads: 1954 bookmark, all countries, borders, Bulgaria first.
2. Ideologies, characters, parliament system.
3. The Regency Crisis (1954–56), playable from start to finish.
4. Political paths, one at a time, each complete before the next.
5. Balkan wars, peace system, detailed map work.
6. Late game, endings, AI, balance, polish.

Session start checklist:
1. Read this file and `docs/PROGRESS.md`.
2. `git status` and `git log --oneline -10`.
3. Read the design and lore docs for the area you are about to touch.
4. Run the validators before changing anything, so you know the baseline.

Session end checklist:
1. Validators clean (or new warnings documented).
2. `docs/PROGRESS.md` updated: done, next step, open questions, known issues.
3. Commit (and push when a remote exists).

## 6. Conventions (summary; full list in `docs/FILE_STRUCTURE.md`)

- IDs: `BUR_` prefix everywhere we create an ID: ideologies, focuses, ideas, decisions, decision
  categories, scripted effects and triggers, flags, variables, opinion and dynamic modifiers, scripted
  GUIs, on-action files, characters, event namespaces. GFX keys: `GFX_BUR_...`.
  If the engine turns out to require lowercase for a token type, use `bur_` for that type only and
  record the exception in `docs/FILE_STRUCTURE.md`.
- Files we add: `BUR_` filename prefix. Files that override a vanilla file keep the vanilla filename
  and are listed in the override register.
- Characters: `BUR_<TAG>_<given>_<surname>`, e.g. `BUR_BUL_stoyan_kantardzhiev`.
- Events: namespace per topic, e.g. `BUR_regency.12`. Event loc keys: `BUR_regency.12.t/.d/.a/.b`.
- Variables: `BUR_` + area + name, e.g. `BUR_meter_army_loyalty`, `BUR_seats_pladne`.
- Country tags: vanilla tags where they exist (BUL, YUG, GRE, TUR, ROM, SOV, USA, ENG...). New tags
  are three letters, checked against vanilla for collisions, and registered in `docs/design/map.md`.
- Localisation: `localisation/english/BUR_<topic>_l_english.yml`, UTF-8 with BOM. No sentence is ever
  assembled from fragments (Bulgarian grammar breaks concatenation). See `docs/WRITING_GUIDE.md`.
- Script style: tabs, one statement per line, comment every non-obvious block with `#`.
- Place names: 1954 names of this timeline (Gorna Dzhumaya, Nevrokop, Shumen, Ferdinand, Tsaribrod).
  Communist-era renamings happen only if a communist government renames them in game.

## 7. Validation (built in Phase 1, extended every phase)

`python3 tools/validate.py [--vanilla PATH]` must check at least:
brace balance; duplicate IDs (focuses, events, ideas, decisions, characters, scripted effects/triggers,
GFX); missing localisation for every key we reference; localisation encoding and BOM; missing GFX
sprites and missing texture files; broken focus prerequisites, mutually-exclusive links and
out-of-tree references; event namespaces declared; characters and ideologies referenced but undefined.
Map validators (from Phase 5, some in Phase 1): unique province colours, `definition.csv` ↔
`provinces.bmp` consistency, every province in exactly one state and one strategic region, adjacency
endpoints valid, minimum province size, supply nodes and railways on valid provinces.
`tools/map_backup.py` makes a timestamped backup before every map edit.
Tool tests: `python3 -m unittest discover -s tools/tests -t tools` (run after changing any tool;
every new check gets a planted error in `tools/tests/fixtures/broken`). Usage: `tools/README.md`.

## 8. Git

- Commit after each working step. Message: `[P<phase>] <area>: <summary>`, e.g.
  `[P2] parliament: seat allocation and hemicycle GUI`.
- Never commit vanilla game files wholesale. Overrides of individual vanilla files are fine.
- Large binaries (map bitmaps, `.dds`) are added only when changed; consider Git LFS before Phase 5.
- `backups/` is gitignored (map backups live there).

## 9. Environment notes

- Claude usually works in a cloud container. The game is installed on the owner's computer, not here.
  Vanilla files are read from the owner's machine (Remote Control) or from a path given to the tools
  with `--vanilla` / the `HOI4_VANILLA` environment variable. Never commit vanilla files.
- The container is ephemeral: push to the remote after each working session once one is configured.
- The repository root **is** the mod folder. `docs/` and `tools/` are ignored by the game and are
  stripped from release builds by `tools/package.py` (Phase 1).
