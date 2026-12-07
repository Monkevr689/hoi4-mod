# Replaced paths

Every `replace_path` in `descriptor.mod`, and why it exists. The validator (`tools/validate.py`) fails on a
`replace_path` that has no row in **In use**. A `replace_path` removes every game file in that folder (not
its subfolders), so each row also says which game files still reference what was removed and how the
mod supplies it. `tools/leakage_report.py` measures what still loads (`docs/LEAKAGE.md`).

Rule (owner's brief "MAKE IT REAL"): `replace_path` for every folder the mod fully replaces, and for
nothing else.

## In use

| Path | Since | Why | What still references the removed files, and the fix |
|---|---|---|---|
| `common/bookmarks` | 0.1 | Only the 1954 bookmark may appear; the 1936 and 1939 bookmarks start the old world | Nothing known in game scripts (bookmarks are read by the front end). Unverified against the game files |
| `common/national_focus` | 0.1 | Every country gets our Regency tree or the generic 1954 tree; vanilla trees use 1936 ideologies, characters and events | **The game's own history files** complete and reference vanilla focuses (`complete_national_focus`): the about 2,500 "unknown focus" errors in the owner's log of 0.3.0. They go only when `history/countries` is replaced (Stage 1, item 7). Vanilla events, decisions and scripted triggers that check `has_completed_focus` may log errors too: to be listed from the game files |

## Planned

From the "MAKE IT REAL" brief. Each needs the game's files first: the replacement must supply every file
and ID that the remaining game scripts still reference.

| Path | Stage | Why | Depends on |
|---|---|---|---|
| `history/countries` | 1 | A 1954 setup for every country; removes the vanilla focus completions | Every tag in `common/country_tags` needs a file with a capital that is a real state ID |
| `history/states` | 1 | 1954 owners, cores, buildings and victory points; new Balkan states | Every state ID the map, strategic regions, supply and the game's scripts use |
| `history/units` | 1 | 1954 orders of battle | The equipment and unit types of Stage 2; history files name these OOB files |
| `common/technologies` | 2 | The Cold War tree replaces the WW2 tree | Every technology still named by history, AI files, ideas, units and equipment |
| `common/technology_tags` | 2 | Our research categories and folders | The research screen's folder names (`interface/countrytechtreeview.gui` or its equivalent; to be read) |
| `common/units/equipment` and `common/units` | 2 | 1954 equipment and unit types | Templates, AI equipment designs, production lines in history |
| `events` | later | Vanilla events reference 1936 situations | Vanilla on-actions that fire vanilla events |
| `common/decisions` (and categories) | later | Same reason | Vanilla scripts that reference decision categories |
| `common/characters` | 1 | Vanilla characters carry 1936 roles | Character IDs referenced by vanilla history and events |
| `common/ai_strategy`, `common/ai_strategy_plans` | later | 1936 AI plans | Nothing known |
| `common/on_actions` | careful | Vanilla on-actions fire 1936 events | Engine-required entries must be kept: read from the game files first |
| `common/ideas` | 1–2 | Country-specific 1936 spirits; generic laws may be kept | Ideas named by vanilla history and focus files |
| `map` | 1 (item 8) | New Balkan provinces and states | Only after the state data loads; backup first (`tools/map_backup.py`) |
