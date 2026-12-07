# Iron Rose 0.6.0 — The Assembly Votes

## What changed
- **The Assembly Vote.** After the Tsar's death, **Decisions → The National Assembly** lists six bills
  of 1954: the budget, the Army Estimates, the Amnesty Act (if you chose to put Kostov's release to the
  Assembly), the Press Act, the Cooperative Act and the Arsenal Export Act. Tabling a bill costs 25
  political power and opens the Assembly window on the count.
- **The count is shown before the vote:** how each party will vote, how many of its deputies break
  ranks, and whether the bill passes. Between 0 and 4 deputies are absent on the day.
- **Five tools in the window:** bargain with a party, whip the government benches, ask the Crown, buy
  two votes (a scandal may follow) and withdraw the bill. Each changes the count at once.
- **Each bill does something:** meters, flags, popularity and three new national spirits. A failed
  budget leaves the state on provisional twelfths until a budget passes.
- **Balance on paper:** the budget fails without help and is a coin toss with the whip alone. The
  amnesty needs two bargains. Details in `docs/design/parliament.md` §6.1.
- **Windows checked at 1920×1080 and 2560×1440** (Stage 3): every window of the mod fits both screens
  below the top bars.
- **Art prompts for every placeholder** (Stage 4): `docs/ART_PROMPTS.md`. A picture saved in `art_raw/`
  under its entry's name replaces the placeholder in the next build.

## Untested
- Nothing in this build has been run in the game. A test runs the vote's script through our own small
  interpreter and checks it against the design; the game's own handling of it is unchecked.
- Whether the game hides and shows **text boxes and buttons** by a scripted GUI's `_visible` rule. The
  Assembly window depends on it to switch between the seats and the count.
- Whether multiplying a variable by another variable and `round_variable` behave as the wiki describes.
- The AI's Bulgaria tables bills and votes at once; untested.
- The 0.5.0 notes still apply: the extra history files, the event window lengths and the 64-pixel
  height assumed for the game's top bar.

## What I need from you
- Nothing to keep going. If something looks wrong when you play, send `error.log` and `game.log`.
- **For the 1954 map (Stage 2) and the game's own screens (Stage 3)** I need to read the game's files.
  Your laptop lists the "Hearts of Iron IV" folder for Remote Control, but does not offer it to cloud
  sessions. Update the Claude desktop app on the laptop and allow cloud sessions to use the folder
  (Settings → Claude Code → Remote Control). Or start a Claude Code session on the laptop and give it
  the Stage 2 task. The files are only read, never copied into the mod.
- **Pictures (Stage 4):** generate the images in `docs/ART_PROMPTS.md` and upload them to `art_raw/` on
  `main` under the file names given there. For the six real people, a photograph whose licence allows
  use, with its source.
- **The sources of the four photographs** sent with the icon sheets (MiG-21, National Assembly, Shipka
  memorial, Alexander Nevsky Cathedral). They stay out of the public repository until their licence is
  known.
