# File Structure and Conventions

The repository root is the mod folder (decision D-001). The game ignores `docs/`, `tools/` and
`backups/`; `tools/package.py` strips them from release builds.

## 1. Layout (planned; folders appear as phases create them)

```
iron_rose/
├── CLAUDE.md                       Instructions for every session
├── README.md
├── descriptor.mod                  (P1) name, version, supported_version, replace_path list
├── thumbnail.png                   (P1, placeholder)
├── common/
│   ├── bookmarks/                  BUR_1954.txt
│   ├── characters/                 BUR_BUL_characters.txt, BUR_<TAG>_characters.txt
│   │                               BUR_world_leaders.txt (gen_world.py: 1954 leaders),
│   │                               BUR_world_cabinets.txt (gen_leaders.py: successors, cabinets,
│   │                               commanders 1954–1976)
│   ├── country_leader/             BUR_advisor_traits.txt (BUR_adv_* traits for ministers and chiefs)
│   ├── country_tags/               BUR_country_tags.txt (new tags only)
│   ├── countries/                  new tags' colour/graphical files
│   ├── decisions/                  BUR_*.txt; categories/BUR_categories.txt
│   ├── defines/                    BUR_defines.lua (start/end date and other single overrides)
│   ├── dynamic_modifiers/          BUR_meters.txt, BUR_states.txt
│   ├── ideas/                      BUR_*.txt (national spirits, laws, Armistice obligations)
│   ├── ideologies/                 00_ideologies.txt (overrides vanilla; the 14 ideologies)
│   ├── national_focus/             BUR_regency_tree.txt, BUR_<path>_tree.txt, BUR_shared_*.txt
│   ├── on_actions/                 BUR_on_actions.txt
│   ├── opinion_modifiers/          BUR_opinion_modifiers.txt
│   ├── scripted_effects/           BUR_<topic>_effects.txt; BUR_meter_effects.txt and
│   │                               BUR_generated_effects.txt are written by tools/gen_gui.py
│   │                               BUR_world_generated_effects.txt (gen_world.py) and
│   │                               BUR_world_cabinet_effects.txt (gen_leaders.py) are generated too,
│   │                               and so is BUR_assembly_effects.txt (gen_assembly.py)
│   ├── scripted_guis/              BUR_ui.txt (generated: top bar, Assembly, Caches, Bureau, superevents)
│   ├── scripted_localisation/      BUR_scripted_loc.txt, BUR_assembly_scripted_loc.txt (generated),
│   │                               BUR_crisis_scripted_loc.txt (the Soviet ending's epilogue)
│   ├── scripted_triggers/          BUR_minigame_triggers.txt, BUR_crisis_triggers.txt;
│   │                               BUR_generated_triggers.txt and BUR_assembly_triggers.txt (generated)
│   ├── technologies/               BUR_coldwar.txt (0.2: hidden techs, no folder; more in P4.0)
│   ├── (units/equipment/           none since 0.4: the Cold War technologies give modifiers)
│   └── ai_strategy/ ai_strategy_plans/  BUR_*.txt
├── events/                         BUR_<topic>.txt (one namespace per file)
│                                   BUR_world_succession.txt is generated (gen_leaders.py)
├── history/
│   ├── countries/                  one file per tag (vanilla filenames where they override)
│   ├── states/                     one file per state (vanilla filenames where they override)
│   └── units/                      BUL_1954.txt, <TAG>_1954.txt
├── interface/                      BUR_*.gui, BUR_*.gfx (BUR_ui.*, BUR_ideas.gfx, BUR_goals.gfx,
│                                   BUR_goals_shine.gfx and BUR_tech_icons.gfx are generated)
├── gfx/
│   ├── event_pictures/BUR/         BUR_evt_<scene>.dds (210×176, gen_art.py)
│   ├── interface/BUR/              window, card, button, gauge textures (gen_art.py)
│   ├── interface/superevents/      BUR_super_<key>.dds (900×420, gen_art.py)
│   ├── interface/goals/BUR/        BUR_goal_<icon>.dds focus icons (95×85, owner's art)
│   ├── interface/ideas/BUR/        BUR_icon_<sheet>_<icon>.dds national spirit icons (64×64, owner's art)
│   ├── interface/technologies/BUR/ BUR_tech_icon_<icon>.dds technology icons (64×64, owner's art)
│   ├── interface/parliament/       seat icons, hemicycle frame
│   ├── interface/archive/          archive GUI art
│   ├── leaders/BUL/                portraits
│   ├── flags/ (+ medium/, small/)  BUL_<ideology>.tga etc.
│   └── loadingscreens/
├── localisation/
│   ├── english/                    BUR_<topic>_l_english.yml (UTF-8 with BOM)
│   └── replace/english/            only if vanilla keys must be overridden
├── map/                            (P1 states only; P5 province work)
├── music/ sound/                   (optional)
├── art_raw/                        the owner's source art sheets (not loaded, not shipped; README.md)
├── docs/                           design and lore (not loaded by the game)
├── tools/                          Python validators and generators (not loaded; see tools/README.md)
│   ├── validate.py                 the master validator
│   ├── validate_config.json        prefixes, ignored folders, derived sprite names, accepted issues
│   ├── burlib/                     parser, localisation reader, project model, index, images,
│   │                               asset register, world spec reader
│   ├── checks/                     one module per check
│   ├── mapcheck/                   map data readers and map validators
│   ├── tests/                      unit tests and fixtures
│   ├── gen_hemicycle.py            (P2) seat positions → interface/BUR_parliament.gui
│   ├── gen_placeholders.py         marked placeholder art from docs/ASSETS.md
│   ├── gen_art.py                  writes every texture (needs Pillow and numpy)
│   ├── import_art.py               cuts the owner's sheets in art_raw/; which icon goes where
│   ├── gen_gui.py                  custom interface and minigame plumbing
│   ├── gen_assembly.py             the Assembly Vote: bills, count, tools, results
│   ├── preview_gui.py              renders the windows and checks their layout
│   ├── map_backup.py               timestamped backups of map files
│   └── package.py                  clean release build
└── backups/                        map backups (gitignored)
```

## 2. Naming conventions

| Thing | Pattern | Example |
|---|---|---|
| Any new ID | `BUR_` prefix | `BUR_regency_council` |
| Ideology | `BUR_<name>` | `BUR_agrarian` |
| Sub-ideology | `BUR_<name>` | `BUR_left_agrarianism` |
| Focus | `BUR_<tree>_<name>` | `BUR_reg_summon_the_gna` |
| Focus tree | `BUR_<name>_tree` | `BUR_regency_tree` |
| Event namespace | `BUR_<topic>` | `BUR_regency`, `BUR_assembly`, `BUR_archive`, `BUR_news` |
| Event | `<namespace>.<n>` | `BUR_regency.12` |
| Idea / national spirit | `BUR_<name>` | `BUR_rila_armistice_ceiling` |
| Decision / category | `BUR_<name>` / `BUR_cat_<name>` | `BUR_bribe_deputies` / `BUR_cat_assembly` |
| Scripted effect / trigger | `BUR_<verb>_<object>` / `BUR_is_<state>` | `BUR_rebuild_hemicycle` / `BUR_is_monarchy` |
| Variable | `BUR_<area>_<name>` | `BUR_meter_army`, `BUR_seats_pladne` |
| Flag | `BUR_<name>` | `BUR_boris_dead` |
| Character | `BUR_<TAG>_<given>_<surname>` | `BUR_BUL_boyan_danailov` |
| Archive document | `BUR_doc_<name>` | `BUR_doc_gate_log` |
| GFX sprite | `GFX_BUR_<kind>_<name>` | `GFX_BUR_focus_crown_decree`, `GFX_BUR_event_vrana_night` |
| GFX sprite the engine derives from a short name | `GFX_idea_BUR_<name>`, `GFX_decision_BUR_<name>` | idea `picture = BUR_regency_council` → `GFX_idea_BUR_regency_council` |
| Focus icon sprite | `GFX_BUR_focus_<focus id without BUR_>` (+ `_shine`) | `GFX_BUR_focus_reg_the_gate_log` |
| Technology icon sprite (engine-derived, verify) | `GFX_<technology id>_medium` | `GFX_BUR_tech_small_arms_1_medium` |
| Localisation file | `BUR_<topic>_l_english.yml` | `BUR_regency_l_english.yml` |
| Script file we add | `BUR_<topic>.txt` | `BUR_parliament_effects.txt` |

If the engine rejects uppercase in some token type, that type uses `bur_` and is listed here:

| Token type | Exception | Reason |
|---|---|---|
| (none yet; checked in Phase 1) | | |

## 3. File rules

- Script files: UTF-8 (BOM handling confirmed against vanilla in Phase 1), tabs, braces on the same
  line as the key, comments with `#`.
- Localisation: UTF-8 **with BOM**, header `l_english:`, one space indentation before keys, version
  number `:0`, one file per topic, no key defined twice anywhere.
- One event namespace per event file; event IDs never reused, even after deletion.
- Every file that overrides a vanilla file keeps the vanilla filename and is listed in §5.
- No vanilla file is copied unless it is being overridden.

The validator reads §4 and §5 below: keep each path in backticks in the first column.

## 4. `replace_path` register

Each entry needs a reason. Candidates (confirmed or rejected in Phase 1 after reading vanilla):

| Path | Reason | Status |
|---|---|---|
| `history/countries` | Every country gets a 1954 history file; vanilla 1936 files would leak | Candidate |
| `history/states` | 1954 ownership for every state; new and re-cut states | Candidate |
| `history/units` | 1954 orders of battle; vanilla 1936 OOBs reference vanilla templates | Candidate |
| `common/national_focus` | Vanilla trees reference vanilla ideologies and 1936 events | **Used** since alpha 0.1 (unverified against vanilla: rule 3 deviation, see PROGRESS.md) |
| `events` | Vanilla events reference vanilla ideologies, characters and 1936 situations | Candidate |
| `common/decisions` (and categories) | Same reason | Candidate |
| `common/characters` | Vanilla characters carry vanilla ideologies | Candidate |
| `common/ai_strategy`, `common/ai_strategy_plans` | 1936 strategies | Candidate |
| `common/bookmarks` | Only our bookmark should appear | **Used** since alpha 0.1 |
| `common/on_actions` | Vanilla on-actions fire 1936 events; must check for engine-required entries first | Candidate (careful) |
| `common/scripted_effects`, `common/scripted_triggers` | Only if vanilla ones break with our ideologies | To evaluate |
| `common/ideas` | Country-specific vanilla ideas; generic laws may be kept | To evaluate |

## 5. Vanilla override register

| File | Overrides | Reason | Phase |
|---|---|---|---|
| `common/ideologies/00_ideologies.txt` | Vanilla ideologies | The 14 ideologies | 1 |
| (filled in as overrides are added) | | | |
