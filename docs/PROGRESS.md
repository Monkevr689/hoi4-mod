# Progress

Update this file at the end of every session. A new session must be able to continue from here alone.

## Current state

- **Phase:** 1 — The mod loads. **Status:** in progress. Phase 0 approved by the owner on 2026-12-05.
- **Release:** **alpha 0.9.0** ("Art Pipeline", 2026-12-08, Stage 5 of "MAKE IT REAL"): `docs/ASSET_REGISTER.md`, the player's CREDITS.md, ideology icons prompted as 3 × 3 sheets, `tools/art_batch.py` (one command per upload, with a contact sheet). Before it, **0.8.0** ("Superevents", 2026-12-08, Stage 4): 34
  superevents as one table of data (`tools/gen_superevents.py`), a context paragraph in the window,
  debug previews (game started with `-debug`), placeholder pictures and prompts for all, and an
  original sting that is not yet played (format unverified). Before it, **0.7.0** ("No Confidence",
  2026-12-07): the motion of no confidence and three
  successor cabinets (`parliament.md` §6.2), the Soviet crisis and the first early ending of D-016,
  Soviet occupation, with superevent 5 (`systems.md` §8.1). Before it, **0.6.0** ("The Assembly
  Votes"): the Assembly Vote (`tools/gen_assembly.py`, six bills, five tools, results, the bribery
  scandal), the windows checked at both resolutions (Stage 3) and the art prompts and drop-in import
  (Stage 4). Before that, **0.5.0**
  ("Voice"): every text rewritten to `docs/STYLE_GUIDE.md`, the deferred contradictions fixed, and
  `test_style.py` extended to every localisation and lore file. Before that,
  **0.4.0** ("Stable", Stage 1): characters recruited in history files, no unknown tags, Cold War
  technologies as modifiers, no custom equipment, top bar without `CENTER_UP`, monthly world update
  from Bulgaria. Both published on the `release` branch on 2026-12-07 with INSTALL.txt and
  RELEASE_NOTES.md.
  Download: <https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip>.
  **Not yet tested in game** by any check of ours; the owner's log of 0.3.0 named the six error classes fixed in 0.4.0. Player guide and lore primer:
  `docs/release/README.md`, `docs/release/LORE.md`.
- **Milestones:** 1.2 Tooling **done**. 1.3 Skeleton **done for the alpha** (descriptor, defines,
  bookmark). 1.4 Ideologies **done for the alpha** (14 ideologies, 55 sub-ideologies, loc).
  1.5 The 1954 world: specification done; leaders and politics **generated** (`tools/gen_world.py`);
  borders only corrected by script (history files still need 1.1). 1.1 Access and version: **still
  blocked** on access to the game.
- **Game version:** **1.20.1, as reported by the owner on 2026-12-06**; not yet confirmed from the game
  files. See *Rule 3 deviation* below.
- **Vanilla access:** none yet. The game is on the owner's computer; this cloud container cannot see it.
  No computer is attached to the session (Remote Control lists no folders).
- **Git:** branch `main`, pushed to `origin` = GitHub `Monkevr689/hoi4-mod` (a **public** repository,
  the owner's choice on 2026-12-05). Push after every working session.

## MAKE IT REAL (owner's brief of 2026-12-07, second part; replaces the continuous build)

Goal: the map, history, research tree and interface the player sees become ours by **replacing** the
game's files (`replace_path` for every folder fully replaced, listed in `docs/REPLACED_PATHS.md`), not
by fixing them at game start. Nothing is "done" until its stage's check passes. The checklist is
`docs/LEAKAGE.md` (`tools/leakage_report.py`), re-run after every stage.

| Stage | Status (2026-12-07) |
|---|---|
| 0. Measure the leakage | **Tool done, game side not measured.** `tools/leakage_report.py` (6 tests) and `docs/LEAKAGE.md`. From the mod alone it proves: `common/national_focus` loads no game file (replaced); `history/states`, `history/units`, `common/technology_tags`, `common/countries` and `map` are wholly the game's; the rest are mixed. The counts of game files still loading need the game folder |
| 1. World and map data | **Blocked on the game files.** Every item needs real state IDs, province IDs, tags and file names. The check is ready: `tools/world_check.py` (5 tests; problems listed in `tools/README.md`) and map previews (world, Europe, Balkans). On the mod today it fails as it should: no history folder replaced, NATO not in history. Factions follow the bible (`docs/design/world_1954.md` §2), as the brief says: NATO from the start, no Soviet faction until the Warsaw Pact event of May 1955, the Balkan Pact scripted and not a faction |
| 2. Research tree | **Blocked on the game files**: the replacement must supply every technology, equipment and unit ID the remaining game files still name |
| 3. Interface | **Blocked on the game files** for overriding the game's `.gui` and `.gfx` by the same names. The generated `ui_style` textures and fonts could start without them |
| 4. Superevents | **Done, shipped as 0.8.0 (2026-12-08); untested in game.** `tools/gen_superevents.py` holds 34 superevents as data (the five already called by content keep their ids and texts; 29 more for the coming of age, the end of the monarchy, the civil war and its end, each of the 14 ideologies taking power, each Balkan war and the Soviet intervention starting and ending, and every ending). It writes the effects, the localisation and a debug decision per superevent (category visible only with `-debug`). The window has a context paragraph (1000 × 760); `preview_gui.py` finds no overflow at 1920×1080 and 2560×1440 with the longest texts. Pictures: 33 stamped placeholders labelled with their key, prompts in `docs/ART_PROMPTS.md`. Sound: `tools/gen_sound.py` makes an original 3.4 s sting, shipped as a WAV but **not played**: the sound definition format must be matched to a game file first (`SOUND_VERIFIED`). Proof: `python3 tools/gen_superevents.py --report` and `tests/test_superevents.py` (16 tests). The 29 new superevents are reachable only from the debug previews until the content that calls them exists |
| 5. Art pipeline | **Done, shipped as 0.9.0 (2026-12-08).** `tools/asset_register.py` writes `docs/ASSET_REGISTER.md`: 114 temporary, 141 owner's art, 22 original, 4 game sprites our content names (with where), the areas where the game's art still shows, and 4 missing images (Bulgarian ideology flags: no designs in the lore yet; the Pirin flag: no tag yet; the 1954 bookmark picture and loading screens: sizes need the game files). Each with file, size and format read from the file, status and licence; `--check` fails on an unregistered image, a missing file, a wrong size or an unknown licence. CREDITS.md is generated and shipped in the zip. Prompts: every picture has one, and the 14 ideology icons are now two 3 × 3 sheet prompts; every prompt says it is for a HOI4 mod and is marked REAL PLACE or FICTIONAL. Import: `tools/art_batch.py` classifies every file in `art_raw/`, slices 3 × 3 sheets, removes black by edge flood fill (dark detail inside icons kept, tested), writes DDS, registers sprites, rewrites prompts, register and credits, and draws `docs/art/CONTACT_SHEET.jpg`. No new art in `art_raw/` since 5 December, so nothing new was imported; the four photos without a known licence stay out. 13 tests (`tests/test_art_pipeline.py`) |

**Where to continue.** Stages 4 and 5 are done (0.8.0, 0.9.0). Stages 1–3 remain, and all three need the game
files. With them: turn the superevent sound on (`SOUND_VERIFIED`, `docs/design/systems.md` §6.4) and run
`asset_register.py --vanilla` for the game images' sizes. On each art upload: `tools/art_batch.py`.
In a Claude Code session on the laptop (or in this one once the laptop offers
the game folder to cloud sessions), from the repository:

```
python tools/leakage_report.py --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV" --out docs/LEAKAGE.md
python tools/world_check.py --vanilla "C:\Program Files (x86)\Steam\steamapps\common\Hearts of Iron IV" --out world_check.md --previews previews
```

Then Stage 1 from item 1: read `history/states`, `map/definition.csv`, `common/country_tags` and
the history file names, and generate the replacement files from `docs/WORLD_1954.md`.

## Continuous build (owner's brief of 2026-12-07; replaces the five-stage brief of 2026-12-06)

The owner no longer tests between steps: work through the stages in order, **ship a downloadable build
after each** (tests, validators, commit, push, `tools/publish_release.py`, RELEASE_NOTES.md, INSTALL.txt),
and stop only for what only the owner can provide (art to generate, game files). The writing voice of
`docs/STYLE_GUIDE.md` is **approved**: rewrite the rest of the lore and events to it and fix the deferred
contradictions. Never claim something works unless a check or the game's log confirms it.

| Stage | Done when | Status |
|---|---|---|
| 1. Stable | Every known error class fixed: equipment tokens, UI orientations, unknown tags, `recruit_character` outside history, on-action scope, vanilla history leaks | **Shipped as 0.4.0** (2026-12-07). Five classes fixed and guarded by `tools/checks/engine.py`; the history leaks are only partly fixed (characters now come from history files; the 1936/1939 armies, technologies, spirits and borders still load: Stage 2). Untested in game |
| Voice | Rest of the lore and events rewritten to the guide, deferred contradictions fixed, style tests passing | **Shipped as 0.5.0** (2026-12-07). The style test now reads every localisation entry, every lore file and the player's LORE.md and README.md |
| 2. Map | 1 January 1954 world replaces 1936 (WORLD_1954.md), leaders, Bulgaria and the Balkans in detail, preview PNGs | **Blocked** on the game files (state and province IDs, history file names, capitals). Remote Control lists the laptop's "Hearts of Iron IV" folder as `not_available` to cloud sessions (checked 2026-12-07) |
| 3. UI | Dark style on every screen the player sees, 1920×1080 and 2560×1440 | **Own windows done** (2026-12-07): top bar, Assembly, Caches, Bureau and superevent are dark and checked at both resolutions by `preview_gui.py --screen` (no window off screen or over the top bars; tested). **Vanilla screens blocked** (events, focus tree, decisions, politics, diplomacy, production, main menu): restyling them means overriding the game's `.gui`/`.gfx` files or textures at their exact paths and sizes, which needs the game files. Shipped with 0.6.0 |
| 4. Art | Every placeholder listed, prompts in `docs/ART_PROMPTS.md`, `art_raw/` import | **Done, waiting for the owner's pictures** (2026-12-07). `tools/art_prompts.py` writes 68 entries in batches of 10 (55 fictional, 7 real places, 6 real people who get a licensed-photo request instead of a prompt). A picture saved in `art_raw/` under its entry's name replaces the placeholder at the next `gen_art.py` run (drop-ins, tested). Until then the placeholders stay, stamped |
| 5. Gameplay | Cold War research tree, parliament and factions, AI, superevents, endings, Assembly Vote | **In progress.** The Assembly Vote **shipped as 0.6.0** (2026-12-07): six bills of 1954 as decisions, the count of `parliament.md` §6 with discipline and trust per party, bargain, whip, the Crown's appeal, bought votes, withdrawal, the AI's lobbying, result events and the scandal; balance on paper in §6.1. A test runs the generated script through an interpreter and checks it against the Python model; untested in game. **Next:** Regency endings and superevents, then faction mechanics and AI. **Research tree held back:** new technologies need modifier names for armour, air and naval units that could not be verified without the game files (the wiki serves a bot check; no other source had them). Only modifiers the mod already uses are safe until then. **0.7.0** (2026-12-07): the motion of no confidence (below Coalition Stability 31, held within 14 days, cannot be withdrawn) and three successor cabinets that change who is in government (§6.2, with its balance table); the Soviet crisis with a warning, a last chance, the security mission and the Soviet-occupation ending (`systems.md` §8.1). Interpreter tests cover the motion, the cabinets and the whole crisis chain; untested in game |

Facts used for Stage 1 (sources, since the game folder is unreachable):
- `recruit_character` is "Only usable in history files"; a recruitment on the last line of a block
  fails (modding wiki, Effect and Character pages, read through the context7 text mirror).
- `on_startup` "has a default scope of 'none'"; `on_monthly` "triggers each month for every country
  separately"; `on_monthly_TAG` runs for that country only (wiki, On actions page).
- Country tags: `tools/data/vanilla_tags.txt`, from two public tag lists (Wargamer, March 2024;
  NeonLightsMedia). By them `CEY` and `DNZ` do not exist; Ceylon is `SRL`; `WGR` (West Germany) and
  `DDR` exist, which matters for Stage 2.
- **Assumption, untested:** the game loads a second history file for a tag when its name differs from
  the game's own (`<TAG> - Iron Rose.txt`). `BUR_check_history` logs `[Iron Rose] ... did not load` to
  `game.log` for every country where that is false.

## Next pass: a proper 1954 world and professional lore (owner's brief of 2026-12-05)

Order set by the owner: first fix anything in `error.log` and screenshots (none received yet), then
Step 1 game files, Step 2 world bible (**stop for approval**), Step 3 the map in history files (not
patched by script at game start), Step 4 leaders, ministers and successions, Step 5 a style guide and
the rewritten opening (**stop for approval of the voice**). Minigames and new mechanics wait. Never
commit Paradox files or unlicensed images.

| Step | Status |
|---|---|
| 0. error.log and screenshots | None received. Nothing to fix yet |
| 1. Game files | **Blocked.** Remote Control lists no folders; see the instructions in the report of 2026-12-05 |
| 2. World bible | **Approved by the owner on 2026-12-05**, with all seven recommendations (Q-01–Q-07) written into the bible and lore: `docs/WORLD_1954.md` (87 entries, divergence chain D-00–D-18, open questions Q-01–Q-07, unverified list §6, canon tables §9). Spec corrected (Sharett, Ulbricht, Chaves, Mohamed Naguib, 1954 changes in date order) and leaders regenerated |
| 3. Map | Not started; needs Step 1 and approval of Step 2 |
| 4. Leaders | **4a done:** `docs/LEADERS_1954_1976.md`, successions 1954–1976 for USA, SOV, ENG, FRA, GER, ITA, PRC, JAP, GRE, TUR, ROM (72 changes of leader), start cabinets and commanders for these plus BUL, YUG, ALB; every date and birth year checked against Wikipedia on 2026-12-05; four new fictional Bulgarian officers added to `docs/lore/characters.md`. **4b done:** `tools/gen_leaders.py` writes 130 characters (62 successors, 56 ministers and service chiefs, 12 commanders), 72 succession events and 2 later-commander events (`events/BUR_world_succession.txt`, namespace `BUR_wsuc`), the start setup `BUR_setup_world_cabinets` (called from `BUR_on_startup`) and their localisation; 12 advisor traits (`common/country_leader/BUR_advisor_traits.txt`); Bulgaria's start cabinet and three commanders by hand; every leader described from the bible; 10 shared placeholder busts in large and small, 7 new Bulgarian portraits and 6 small Bulgarian advisor portraits, all marked and registered in `docs/ASSETS.md`. Leaders are set by a startup effect, not history files, until Step 3 can write those. **To check in game:** see *Step 4 items to check in game* below |
| 5. Style guide and opening | **Done, waiting for the owner's approval of the voice.** `docs/STYLE_GUIDE.md` (seven rules, voice sheets for the five main characters, a banned-phrase table, names and titles, text types). Rewritten to it: the timeline 1943–1954 (`docs/lore/timeline.md`), the entries for Boris III, Kantardzhiev, Danailov, Rusinova and Nedev (`docs/lore/characters.md`), and `BUR_prologue.1`–`.5` (keys and effects unchanged). Old and new side by side: `docs/review/opening_side_by_side.html`. The rest of the lore and events are rewritten only after approval |
| Checks | `tools/tests/test_world_bible.py` (18 tests): bible structure, spec ↔ bible, fictional people, canon dates and spellings in all docs and English localisation, planted errors. `tools/tests/test_leaders.py` (37 tests): every country's 1954 leader is defined with the spec's ideology and installed; every successor is defined with his ideology; the chain of predecessors, ruling ideologies, flags and scheduled days is unbroken; a player can leave the track and the AI cannot; every advisor and commander has the documented role, trait and skill; traits are defined and named; portraits exist and are registered placeholders; event numbers are never reused; planted errors. `tools/tests/test_style.py` (16 tests): the texts listed in the style guide's §10 contain no banned phrase (read from the guide's table), no one-line paragraph in an event description, no rhetorical question or exclamation mark in narration, no intensifier, -ize spelling or sentence over 40 words, no number of 10 or more in words outside speech and clock times, and no "joint session" or "Speaker"; planted errors. Still to add with Step 3: valid leader per country in history files, one owner per state, no 1936 history loads |

**Independent review (2026-12-05).** A fresh reviewer agent read the bible against the lore, design
and localisation. Fixed: 14 contradictions (Neuilly borders, ten months since Stalin, THORN given its
own cause D-18, the Rila Fund dated from 1948, Geneva → Zürich, the private Soviet promise on Pirin,
the Defence of the Realm Act against Article 9, the "1943 precedent", the majority arithmetic, and
smaller ones); four historical errors (Greek Rally 247 seats, Gheorghiu-Dej's title, Juliana 4
September 1948, Baudouin 17 July 1951); two label errors (Sweden is REAL; the German note names
D-11); three real-person rule breaks (Gichev no longer knows of the Fund payments; Truman is
paraphrased, not quoted; Zhivkov does not command the Battle Groups). Open: Q-07 (Queen Giovanna's
signature). **Deferred to Step 5 (the voice rewrite):** the generic writing the reviewer found in
`docs/lore/` — the one-line endings in `timeline.md` (lines 18, 85, 174, 220), vague quantities
("Hard currency flows; so do questions", "Smuggling … becomes an industry", "has not agreed on
anything important since 1950"), strings of three adjectives in `characters.md` and `world.md`,
paragraph endings that explain the mood in `factions.md`, `README.md` and `characters.md`, and the
mechanism missing from "lose its Western lifeline and its neutrality in a single week" (`secrets.md`).
**Fixed in 0.5.0:** all of the above. The one-line endings, vague quantities, adjective strings and the
missing mechanism are gone; the mechanical rules are now tested over every lore file.

**Independent review of Step 5 (2026-12-05).** A fresh reviewer agent read the rewritten opening
against the bible, `secrets.md`, the other lore and the later events. Fixed: 14 contradictions
(Grozdanov no longer a public witness in 1951; Rusinova typed 11 drafts, the twelfth is in the Tsar's
hand; the Varna lease extended to 1982, not "to match"; Kantardzhiev does not know of the missing fifth;
five Archive papers for Boris, not four; the regents are "named in the testament", which is produced on
9 January as in `BUR_succession.2`; the supplements, not Protocol VII, are secret; Boris's copies stay in
his safe; Belchev is officer of the guard in the guard room, not at the gate; the 1948 election moves to
7 March to fit Article 9; Soviet troops stay in the Varna district; Grozdanov knows of his own warning;
Bulgaria never declared war on Germany). Writing fixed: option `BUR_prologue.1.b` was the obvious choice
and now costs −3 Eastern standing with a tooltip; Boris's aphorism made logical; his two answers to Lomov
in his voice; numbers of 10 and above in figures; abbreviations spelled out on first use; claims without
a consequence given one or cut (the raids, Potsdam, Khrushchev, Truman); narrator verdicts and
foreshadowing cut. "Joint session" replaced by "special sitting" in every file, including texts not yet
rewritten (`BUR_prologue.7`, the bookmark, the Tsar's spirit and description, the release README and
LORE). Nedev still knows the Address, as the in-game description and `LORE.md` say; his fear is now
what it will do to him.
**Deferred to the full rewrite (after approval of the voice):** the Kresna gorge is still called Pirin's
"northern gate" in `WORLD_1954.md` and `geography.md`; `factions.md` "Chairman (Speaker)"; the bookmark
says "He has a week" (it is nine days); `BUR_prologue.7.d` says Danailov "could not keep a secret from
his face"; `BUR_prologue.9.d` "as on every evening" against "the doctor was early"; the gendarmerie in
`BUR_bulgaria_l_english.yml` against the troops of the timeline at Plovdiv; `eras.md` lists Lomov among
the audiences and an early or late envelope, where the events offer four audiences and home or safe;
`secrets.md` dates the hungry spring to 1947 (the timeline ends the famine in spring 1946), leaves the
Arsenal out of the Fund's sources, puts the testament in scare quotes and still says "a single week"
without the mechanism; `LORE.md` leaves Bulgaria out of the Danube Commission (the timeline makes it an
observer); the Tsonchev entry in `characters.md` has Soviet troops "back to Varna"; the partyless Prime
Minister of 1948–1952 has no name yet; 10 January 1954 is a Sunday, now noted in `BUR_prologue.4` only.
**Fixed in 0.5.0:** every item of this list except the Sunday, which stays a note in `BUR_prologue.4`.

Research access: the session now runs in the owner's `hoi4-mod` cloud environment, which allows
`en.wikipedia.org` and `www.worldstatesmen.org` (approved 2026-12-05). Wikipedia pages were read as raw
text; worldstatesmen.org answers some pages with a bot check, which was not bypassed. Most §6 items were
resolved this way; the rest are listed in the bible's §6.

## Overhaul pass (owner's brief of 2026-12-05)

The owner asked for an overhaul because the mod "still looks and feels like vanilla": an audit of
what is still vanilla, then four stages in order, a commit after each, and a stop for test results
after each: **Stage 1** a real 1954 world map (history files for every state and country),
**Stage 2** a dark interface in an original style (politics screen first, for approval; checked at
1920 × 1080 and 2560 × 1440), **Stage 3** a proper superevent system (15 or more, a sound cue, data
driven, a debug decision), **Stage 4** a new 1954–1976 research tree. Also: install the owner's icon
sheets, make a contact sheet, list what is still without an icon.

| Step | Status |
|---|---|
| Audit | **Done**: `docs/AUDIT.md` |
| Owner's icons | **Done**: 54 focus, 27 spirit and 54 technology icons cut from `art_raw/` (`tools/import_art.py`); all 42 focuses, 25 spirits and 9 technologies use them; the Iron Rose superevent uses the owner's crown collage. Nothing in the mod is without an icon (`python3 tools/import_art.py --missing`) |
| Stage 1 | **Blocked on the game files** (state history needs the installed province lists). `tools/state_report.py` is ready and tested; it runs the moment the game folder is reachable |
| Stage 2 | Not started. Our own windows can be restyled now; reskinning vanilla screens (politics, focus tree, research, main menu) needs the installed `.gui` files |
| Stage 3 | Not started. Can be built on our own superevent window without the game files |
| Stage 4 | Not started. Needs the game files (removing the vanilla tree safely) |

### Owner's icons: items to check in game

- Focus icons at **95 × 85** sit well in the focus frame (size marked *verify*); their `_shine`
  sprites (`interface/BUR_goals_shine.gfx`) follow the layout of the game's `goals_shine.gfx` as
  remembered, not as read: check `error.log` for `goals_shine`, and that a focus shines when it
  becomes available. The sweep texture is the game's own `gfx/interface/goals/shine_overlay.dds`.
- Spirit icons at **64 × 64** in the politics screen and in tooltips.
- Technology icons: our technologies are hidden, so their icons show only in tooltips and
  notifications; the sprite name `GFX_<tech>_medium` is to verify.
- The transparency of our uncompressed 32-bit DDS files (no dark box around icons).

### Step 5 items to check in game

1. **Length:** the descriptions of `BUR_prologue.1`–`.5` run from about 200 to 340 words. Check that
   each fits the event window or scrolls, and that the options stay visible.
2. **Characters:** curly quotes (“ ”), the en dash in "BANU–Pladne" and "1946–47" display in the
   event font.
3. **Tooltips:** the yellow tooltips of options 1.b, 2.a, 3.a, 4.e and 5.b show on hover, and 1.b
   shows the −3 Eastern standing of `BUR_east_down_3` beside its own tooltip.

### Step 4 items to check in game

Only the game can confirm these; the validator and tests cannot.

1. **Character syntax** (written without the vanilla files): `portraits` with `civilian`, `army` and
   `navy` slots, each with `large` and `small`; the `advisor` block (`slot`, `idea_token`, `ledger`,
   `allowed`, `traits`, `cost`, `ai_will_do`); `field_marshal`, `corps_commander` and `navy_leader`
   with their skill fields. Look for errors on `BUR_world_cabinets.txt` and `BUR_BUL_characters.txt`.
2. **Advisor traits** in `common/country_leader/BUR_advisor_traits.txt` and their modifier names:
   `opinion_gain_monthly_factor`, `consumer_goods_factor`, `production_speed_buildings_factor`,
   `political_power_factor`, `stability_factor`, `drift_defence_factor`, `war_support_factor`,
   `army_org_factor`, `army_defence_factor`, `naval_speed_factor`, `air_accidents_factor`,
   `research_speed_factor`.
3. **The start cabinets** appear in the hire lists of their countries (they are recruited, not hired;
   hiring them at start needs the `activate_advisor` syntax checked first).
4. **Successions** (observe mode, or `tag` to a country and wait): Malenkov → Khrushchev on
   8 February 1955, Churchill → Eden on 6 April 1955, Pflimlin → de Gaulle on 1 June 1958 (the ruling
   ideology changes to `natcon`). Each needs: the scheduled event fires on its day (delays up to about
   8,400 days), its trigger is checked when it fires, `promote_character` makes the new person leader
   after `set_politics` has changed the ruling party, `add_popularity` takes a fraction (0.06 = 6
   points), and the AI always takes the first option while a player sees both.
5. **Portraits**: the shared placeholder busts show in the leader, advisor and unit-leader slots at
   156 × 210 and 65 × 67.
6. **Text**: the en dash and Latin Extended-A letters (İnönü, Ürgüplü, Gürsel, Gošnjak) display in the
   game font; Romanian ș and ț are folded to s and t on purpose (`gen_world.display`).

## Rule 3 deviation (alphas 0.1 and 0.2)

On 2026-12-05 the owner asked for a downloadable mod with lore ("continue building it and give me the
finished mod link"). The game folder is not reachable from this container, so alpha 0.1 was written
**without checking the installed version and without vanilla files as syntax reference**
(CLAUDE.md rule 3). It was written against well-known 1.1x syntax, kept deliberately conservative,
and the owner was told. **The owner's first `error.log` is the version check:** milestone 1.1 resolves
it, and every item under *To verify in 1.1* below must be checked then. No further game script beyond
fixes should be written before 1.1.

On the same day the owner asked again ("continue building it: custom UI, portraits, special minigames,
art with superevents, dark and gritty, custom weapons for the time and research, deeper lore"). Alpha
0.2 was built under the same deviation, with the same care: our own standalone windows instead of
overrides of vanilla interface files, hidden technologies instead of a changed tech tree, and every new
engine assumption listed under *Alpha 0.2 items to check* below. The owner was told again that none
of it has run in the game. **The rule stands: after 0.2, fixes only until 1.1.**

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
| Art | `gfx/`, `thumbnail.png` | All placeholders (registered in `docs/ASSETS.md`); replaced by procedural art in 0.2 |

## Alpha 0.2 contents (decision D-018)

| Area | Files | Contents |
|---|---|---|
| Interface | `tools/gen_gui.py` → `interface/BUR_ui.gui`, `BUR_ui.gfx`, `BUR_ideas.gfx`, `common/scripted_guis/BUR_ui.txt`, `common/scripted_localisation/BUR_scripted_loc.txt`; `BUR_ui_l_english.yml` | Top bar with seven meters and three buttons; National Assembly window; superevent window. Layout checked by `tools/preview_gui.py` (worst-case texts, no overflow or overlap) |
| Superevents | `BUR_minigame_effects.txt`; events `BUR_succession.1`, `.4`, `BUR_caches.4` | The Iron Rose (start), The Tsar Is Dead, The Funeral of a Tsar, The Mountain Gives Something Back |
| Mountain Caches | `events/BUR_caches.txt`, generated effects and triggers, `BUR_caches_l_english.yml` | Six networks (41 depots): stock, suspicion, draw / disperse / seal; inspections announced three weeks ahead; guide the inspectors, Barinov, London; three rumour events; a find (superevent) and its three answers |
| Design Bureau | `events/BUR_bureau.txt`, `BUR_minigame_effects.txt`, generated effects and triggers, `BUR_bureau_l_english.yml`, `common/ideas/BUR_minigame_ideas.txt` | Eleven projects, funding 1–3 (ideas), AI picks, completion reports; the story events the Seventh Gallery (Grueva) and Three Hundred Gyroscopes |
| Cold War arms | `common/technologies/BUR_coldwar.txt`, `common/units/equipment/BUR_coldwar_equipment.txt`, `BUR_minigame_triggers.txt` | Nine hidden technologies and nine equipment variants; everyone else gets them by date in three tiers (`BUR_coldwar_tech_grants`, monthly) |
| Exposure | `BUR_meter_effects.txt`, `BUR_commission_scrutiny` idea | Armistice Exposure meter (top bar); scrutiny spirit above 60 |
| Art | `tools/gen_art.py` → 99 images | 14 anonymous portraits, idea and ideology icons, 19 event pictures, 4 superevent images, interface textures, thumbnail. Placeholders stamped PROVISIONAL |
| Lore | `docs/lore/arsenal_and_caches.md`, `characters.md`, `docs/release/LORE.md` | The Verification regime and its three inspectors, the six networks, the Arsenal and its Bureau, Teofilov and Grueva, the 1948 Pernik collapse |
| Tools | `gen_art.py`, `gen_gui.py`, `preview_gui.py`, `tests/test_generators.py` | 55 tests (the 7 generator tests need Pillow and numpy) |

### Known gaps in alpha 0.2 (also in `docs/release/README.md`)

- Everything under *Known gaps in alpha 0.1*, except that the Assembly now has a window (seats only:
  no votes, laws or elections yet).
- Cache armour cannot be drawn; the Bureau has no armour, air or naval projects; the Cold War
  generations cover infantry weapons, anti-tank, air defence and artillery only (the rest is 4.0).
- New equipment shows vanilla icons. The art is procedural and provisional; painted art is wanted for
  every `placeholder` row of `docs/ASSETS.md`.
- The generated textures are uncompressed DDS (about 23 MB). Review Git LFS or DXT compression before
  Phase 5, as CLAUDE.md §8 says.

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

### Alpha 0.2 items to check in the first `error.log`

Interface: `scripted_gui` with `context_type = player_context`, `window_name`, `visible`,
`properties = { <element> = { frame = <variable> } }`, `effects` keys `<element>_click`, `triggers` keys
`<element>_click_enabled` and `<element>_visible`; that a standalone `containerWindowType` with
orientation `CENTER_UP` / `CENTER` is placed as intended; fonts `hoi_16mbs`, `hoi_18mbs`,
`hoi_24header`, `hoi_36header`; `pdx_tooltip` on `iconType`; `shortcut = "ESCAPE"`; `noOfFrames`
strips with frame 1 first; our uncompressed B8G8R8A8 DDS files; scripted localisation
(`defined_text`) inside `instantTextBoxType` texts and event titles.
Script: `set_temp_variable_to_random`, `round_variable`, `clamp_variable`, country flags with `days`
and `value`, `random_list` inside an option, `every_country = { limit = { is_ai = no } }` for the
superevent flag, `on_monthly` as a global on-action, `add_equipment_to_stockpile` with vanilla
equipment names (`infantry_equipment_1`, `artillery_equipment_1`, ...), the modifier
`consumer_goods_factor`. Technology and equipment: technologies with no `folder` (hidden, granted by
`set_technology` with `popup = no`), `enable_equipments`, equipment variants with `archetype` and no
`parent`, and whether they need `picture` or icons of their own; country-specific equipment names
(`BUL_<equipment>` keys).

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

1. **The game files, for every stage of "MAKE IT REAL" from Stage 1 on** (before: Stage 2, the 1954 map,
   and the vanilla screens of Stage 3). Remote Control
   lists the laptop's "Hearts of Iron IV" folder, but as `not_available` to cloud sessions. Either
   update the Claude desktop app on the laptop and allow cloud sessions to use the folder (Settings →
   Claude Code → Remote Control), or run the Stage 2 task in a Claude Code session on the laptop.
   The files are read only and never committed.
2. **Art for Stage 4:** images generated from the prompts in `docs/ART_PROMPTS.md`, uploaded to
   `art_raw/` on `main` under the file names it gives; for the six real people, a licensed photograph
   and its source.
3. **Sources of four photographs** sent with the icon sheets (MiG-21, National Assembly, Shipka
   memorial, Alexander Nevsky Cathedral). Held back from the public repository until their licence is
   known (`art_raw/README.md`).
4. Optional: `error.log` and `game.log` after playing any build. Not needed to keep going.

## Next steps

1. Stage 5: faction mechanics (party trust and discipline outside votes, coalition crises, the
   election due by October 1956) and the AI's Bulgaria. Ship.
2. Stage 5: the other two early endings of D-016 (civil war, nuclear catastrophe), once the content
   that leads to them exists (the political paths; the 1960s), and the Archive's sealing summary.
3. Stage 5: the research tree, once modifier names can be checked against the game files.
4. Stage 2 and the vanilla screens of Stage 3 as soon as the game files are readable.
5. Import the owner's pictures as soon as they appear in `art_raw/` (`import_art.py --drops`, then
   `gen_art.py`, `gen_gui.py`, `art_prompts.py`).

## Known issues

- Alpha 0.1 is untested in game (see *Rule 3 deviation*). The validator has not yet been run against
  real vanilla files; 81 non-`BUR_` names are unchecked until `--vanilla` is available.
- Alpha 0.2's interface and minigames are untested in game (see *Alpha 0.2 items to check*).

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
| 2026-12-05 | 1 | Alpha 0.2 on the owner's request (D-018): custom UI and superevents, Mountain Caches and Design Bureau minigames, Cold War arms, procedural art, the Bureau's story, lore; 55 tests |
| 2026-12-05 | 1 | Overhaul pass: vanilla audit (`docs/AUDIT.md`); `state_report.py` for Stage 1 (blocked on game files); owner's icon sheets cut and installed (`import_art.py`): every focus, spirit and technology has an icon; 74 tests |
| 2026-12-05 | 1 | Next pass Step 4b: `gen_leaders.py` (successions 1954–1976, start cabinets, commanders, advisor traits), Bulgarian start cabinet, shared placeholder portraits, display fix for en dashes; 129 tests |
| 2026-12-06 | 2 | Owner's five-stage brief recorded; `install.py` and `errorlog.py` for Stage 1; blocked on access to the laptop |
| 2026-12-07 | 1 | "MAKE IT REAL" brief: Stage 0 tool `leakage_report.py` and `docs/LEAKAGE.md` (mod side only), Stage 1 check `world_check.py` with map previews, `docs/REPLACED_PATHS.md` as the `replace_path` register; Stages 1–3 blocked on the game files; 220 tests |
| 2026-12-08 | 1 | Stage 4: `gen_superevents.py` (34 superevents as data, context text, debug previews), `gen_sound.py` (sting, hook off until the format is checked), placeholders labelled by key; released as 0.8.0; 236 tests |
| 2026-12-08 | 1 | Stage 5: `asset_register.py` (ASSET_REGISTER.md, CREDITS.md), 3 × 3 sheet prompts and import, `art_batch.py` with contact sheet; released as 0.9.0; 249 tests |
| 2026-12-07 | 1 | Motion of no confidence, three successor cabinets, the Soviet crisis and the Soviet-occupation ending with superevent 5, shipped as 0.7.0; motion wording in the window; `gen_art.py --only` register fix; 209 tests |
| 2026-12-07 | 1 | Stage 3 (windows at both resolutions), Stage 4 (`art_prompts.py`, drop-in import) and the Assembly Vote (`gen_assembly.py`, `test_assembly.py` with a script interpreter) shipped as 0.6.0; 197 tests |
| 2026-12-07 | 1 | Voice shipped as 0.5.0: about 150 style fixes in localisation and lore, deferred contradictions fixed, succession descriptions restructured, `test_style.py` covers every text |
| 2026-12-07 | 1 | Continuous-build brief. Stage 1 shipped as 0.4.0: `gen_history.py` (84 history files), `checks/engine.py` (8 codes), tag list, technologies as modifiers, top bar anchor, on-actions; INSTALL.txt, RELEASE_NOTES.md, `publish_release.py`; 164 tests |
| 2026-12-06 | 1 | Stage 1 test build: alpha 0.3.0 published on `release` with a test checklist; owner tests locally; 159 tests |
| 2026-12-05 | 1 | Next pass Step 5: `docs/STYLE_GUIDE.md`; timeline 1943–1954, five main characters and `BUR_prologue.1`–`.5` rewritten; `test_style.py`; side-by-side review page; reviewer's 14 contradictions and writing faults fixed; 145 tests. Stopped for approval of the voice |
