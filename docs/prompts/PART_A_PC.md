# Prompt: Part A on the PC (finish the 1954 map with the game's files)

For a Claude Code session on the owner's Windows PC (terminal or the desktop app's Code tab), in the
`iron_rose` repository, where Hearts of Iron IV is installed. The half of Part A that needs no game was
done on 2026-12-15 in a cloud session: the 1954 data and the generators. This prompt does the other half.
The owner plays and reports what is wrong; do not ask for logs.

## Rules
The rules of `docs/prompts/FULL_MOD.md` (1-8) apply in full. In short: read the game's files, never edit
or commit them; nothing copied from other mods; `BUR_` prefix; `replace_path` only with a row in
`docs/REPLACED_PATHS.md`; validators and tests before every commit; say what is unverified.

## What is already there
| Piece | Where |
|---|---|
| Who owns what on 1 January 1954, without IDs | `tools/data/territory_1954/*.json` (format: its `README.md`) |
| Factories, dockyards, population growth | `tools/data/economy_1954.json`, `docs/design/economy_1954.md` |
| Land armies of 1954 | `tools/data/armies_1954.json`, `docs/design/armies_1954.md` |
| State files from the game + the data | `tools/gen_states.py` |
| New tags (Pirin, North Korea, North Vietnam) | `tools/gen_tags.py` |
| Orders of battle | `tools/gen_units.py` |
| A full history file per country | `tools/gen_history.py --full` |
| Every assumption made about the game's formats | `docs/design/vanilla_assumptions.md` |
| The checks | `tools/territory_lint.py`, `tools/world_check.py`, `tools/state_report.py`, `tools/leakage_report.py` |

Nothing in the shipped mod has changed yet: the generators write only when they can read the game.

## Steps
Set `GAME` to the game folder (Steam's `steamapps\common\Hearts of Iron IV`); every tool takes
`--vanilla "<GAME>"`. Commit after each step that passes.

1. **Baseline.** `git pull`. Run the tests, `python tools/validate.py --vanilla "<GAME>"` and
   `python tools/leakage_report.py --vanilla "<GAME>" --out docs/LEAKAGE.md`. Record the game version
   (from the game's launcher settings or its version file) in `docs/PROGRESS.md`.
2. **Confirm the assumptions.** Open each game file named in `docs/design/vanilla_assumptions.md` and
   mark every row confirmed or wrong. Fix the tools where a row is wrong, with a test. Write what you
   read in `docs/design/vanilla_facts.md` in our own words (no pasted game files).
3. **Tags.** `python tools/gen_tags.py --vanilla "<GAME>"`. Resolve any collision it reports by choosing
   another tag in `docs/design/world_1954.md` and `docs/design/map.md` §2.
4. **States.** `python tools/gen_states.py --vanilla "<GAME>" --dry-run --report states_report.md`.
   It lists every rule that matched nothing (`UNMATCHED_RULE`, with the nearest real names), every state
   nothing decided (`UNRESOLVED_STATE`) and every split it could not make. Correct the **names** in the
   data files from what the game really calls its states and victory points, or fill in `ids` now that
   you can read them; use each rule's `real_world` text to find the right state. Never change an owner
   to make a rule fit: the history in `real_world` and `source` is the authority, the names were
   written blind. Repeat until the report has no error. Then add `replace_path="history/states"` to
   `descriptor.mod`, move its row to "In use" in `docs/REPLACED_PATHS.md`, and run without `--dry-run`.
5. **Look at the map.** `python tools/world_check.py --vanilla "<GAME>" --previews previews`. Open
   `previews/world.png`, `europe.png` and `balkans.png` and compare them with a 1954 atlas: Germany's
   division, Poland's borders, the Soviet western border, Korea, Indochina, India and Pakistan, Israel,
   and above all Bulgaria, Pirin, Varna, the Rhodope zone and Southern Dobruja. Fix the data, not the
   output files. Bulgaria's states: cut as many of `docs/design/map.md` §4 as the game's provinces
   allow by adding seeds or `seed_provinces` to the splits in `balkans.json`.
6. **Armies.** Add `replace_path="history/units"` and its row, then
   `python tools/gen_units.py --vanilla "<GAME>"`. Read the game's own naval and air order-of-battle
   files, then extend the generator to write navies and air wings from the counts already in
   `tools/data/armies_1954.json` (with and without the naval and air expansions, as the game's own
   history files do it).
7. **Countries.** Add `replace_path="history/countries"` and its row, then
   `python tools/gen_history.py --full --vanilla "<GAME>"`.
8. **Prove it.** Tests, validator, every `--check`, then `world_check.py` must report no problem and
   `docs/LEAKAGE.md` must show `history/countries`, `history/states` and `history/units` as ours.
   Check `history/general` and `history/diplomacy` in the game and replace them if they still carry
   1936. Search the game's remaining scripts for state IDs, tags and files our replacement removed.
9. **Ship.** Update `docs/PROGRESS.md`, `docs/REPLACED_PATHS.md`, `tools/README.md`; raise the version
   to 0.10.0 in `descriptor.mod` and the release notes; `python tools/publish_release.py --phase 1 --push`
   with the attribution trailers; `python tools/install.py` to put the build in the owner's mod folder.
10. **Final message:** what changed, what is still vanilla, the release link
    (https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip), three things to look at in
    game, what is only checked by tools, and that Part B (research trees, nuclear and space tabs) is next.

If usage runs low, stop after a step, write the step number in `docs/PROGRESS.md`, commit and push.
