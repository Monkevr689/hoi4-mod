# Prompt: build the whole mod (Stages 1-3, then the content), in resumable parts

For a Claude Code session on the owner's computer (desktop app Code tab or terminal), in the `iron_rose`
repository, with read access to the installed game. The owner plays and reports what is wrong; do not ask
for logs. Work in the parts below, in order. Finish, check and commit a part before the next. When usage
runs low, stop at a part boundary, update `docs/PROGRESS.md` (what is done, which part is next, what is
unverified) and push. A new session starts by reading `docs/PROGRESS.md` and this file and continues.

## Rules (never break)
1. Read first: `CLAUDE.md`, `docs/PROGRESS.md`, `docs/DESIGN.md`, `docs/design/*.md`, `docs/lore/README.md`,
   `docs/STYLE_GUIDE.md`, `docs/REPLACED_PATHS.md`, `docs/LEAKAGE.md`.
2. **Original work only.** "TNO-inspired" means the same kind of features (custom research screens, a
   nuclear tab, a space tab, a dark and gritty interface), designed and written from scratch. Never copy
   code, text, layouts, filenames, icons or art from The New Order or any other mod, and never open another
   mod's files to imitate them. Never edit the game folder or the owner's other mods. Never commit Paradox
   files, logs or unlicensed images.
3. Do not guess file formats. Open the vanilla file of the installed game version and match it. Record the
   version in `docs/PROGRESS.md`.
4. `replace_path` only for folders we fully replace, each with a row in `docs/REPLACED_PATHS.md` saying why.
   When a replaced folder is one vanilla files depend on, supply every file and ID the remaining game
   scripts still reference, or replace those too.
5. `BUR_` prefix on every new ID; localisation UTF-8 with BOM; no DLC dependency; no atrocity, deportation or
   population-exchange mechanics. Real people: no invented quotes or private lives (Boris III may be quoted);
   Simeon II is never killed or humiliated. The nuclear question (D-017): threshold capability on assertive
   paths, a device only on the most extreme sub-ideologies, the engine's nuclear strike never used against
   populated places, nuclear war only as the scripted catastrophe ending.
6. After every change run `python tools/validate.py --vanilla "<game path>"`, the unit tests
   (`cd tools; python -m unittest discover -s tests -t .`), the generator `--check`s and, where relevant,
   `world_check.py` and `preview_gui.py`. Never commit with new errors. Say plainly what only the owner can
   test in the game; never call something working until a check shows it.
7. Commit after each part: `[P<phase>] <area>: <summary>` with the attribution lines your session gives. Push
   to `main`. Publish a playable build after each part that changes the game:
   `python tools/publish_release.py --phase 1 --push`. No pull requests.
8. Images from the web only if public domain, CC0 or a licence that allows redistribution with credit, with the
   licence confirmed on the source page and the author, source URL and licence written into `CREDITS.md`
   and `art_raw/README.md`. Never use an image whose licence you cannot confirm. Real people: licensed photographs
   only, never generated faces. Placeholder art stays stamped and registered in `docs/ASSETS.md`.

## Part A: the 1954 map (follow `docs/prompts/STAGE1_MAP.md`, Parts 0-6)
Real 1954 borders (states, owners, cores), countries and leaders, armies, the 1954 bookmark; the map bitmap
only if the design needs it. Done when `world_check.py` is clean and `docs/LEAKAGE.md` shows
`history/countries`, `history/states` and `history/units` as ours. Release.

## Part B: research trees, a nuclear tab and a space tab
Read `docs/design/systems.md` §4.3 and §4.4 first. Replace `common/technologies` and `common/technology_tags`
(and the equipment and unit folders if needed) with a Cold War tree for 1954-1976, supplying every
technology, equipment and unit ID the remaining game files still name.
1. A Cold War research tree: land (small arms, anti-tank, anti-air, artillery, armour, mountain warfare), air
   (jets, missiles), navy (coastal, submarines), electronics, industry, intelligence. Each node is an original
   design with a real effect and a cost; Bulgaria's Kazanlak Design Bureau minigame stays the way into the
   Bulgarian-made tiers.
2. A **nuclear tab**: a custom window (scripted GUI, our own layout) for the Buhovo uranium chain, reactors,
   a threshold capability and the diplomatic and Armistice-exposure cost of each step, bound by D-017. It
   reads and writes our own variables and flags; none of it needs a DLC.
3. A **space tab**: a custom window for a 1954-1976 programme (instruments and sounding rockets, a first
   satellite with a partner or alone, tracking stations), with research costs, events and prestige effects.
   Original names, original art.
4. Make the research screen itself dark and legible. Show where each node comes from in a tooltip.
Done when the validator is clean, every technology is reachable, no vanilla tech ID is still named by any file
that loads, and the preview of each custom window shows no overflow at 1920x1080 and 2560x1440.

## Part C: the interface (dark and gritty, ours)
Stage 3 of `docs/PROGRESS.md`: restyle the screens the player sees (events, focus tree, decisions, politics,
diplomacy, production, main menu, top bar) by overriding the game's `.gui` and `.gfx` files at their exact
paths and sizes, matched to the vanilla originals. Original textures only (generated by `tools/gen_art.py`),
registered in `docs/ASSETS.md`. Check at 1920x1080 and 2560x1440.

## Part D: playable story, Act I to Act III
Complete the Regency (Jan 1954 to the 1956 Settlement): every focus has an effect and loc, every event has a
cause and consequence, no dead ends. Fix what the owner reports.

## Part E: the 14 ideological paths, one at a time
For each of the 14 ideologies (royalist, constitutionalist, liberal, socdem, agrarian, marxist, natcom, libsoc,
chrdem, junta, natcon, fascist, technocrat, federalist): a focus tree, events, laws, decisions, an ending and
its superevent (already in `tools/gen_superevents.py`; wire the call). Each path complete before the next.
Fascism stays critical and its endings bad.

## Part F: wars and peace
Macedonia, Thrace, Dobruja and the Soviet intervention: causes, mobilisation, the war's course, peace
conferences, integration of new land, per `docs/design/wars_and_expansion.md`. No expulsion mechanics.

## Part G: late game, endings, AI, balance
The 1976 evaluation, all endings with superevents, the AI for Bulgaria and neighbours, and balance with the
tools in `tools/gen_assembly.py --balance` and the tests.

## Part H: art
Replace placeholders as pictures arrive in `art_raw/` (`python tools/art_batch.py`). Find licensed images
(rule 8) for the six real people and for real places; credit each. Flag designs, the 1954 bookmark picture and
loading screens once their sizes are read from the game.

## Each time you stop
Final message: what changed, what is still vanilla, the release link
(https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip), three things to look at in game,
and which part comes next.
