# Iron Rose 0.5.0 — Voice

## What changed
- **Every text follows the style guide.** Events, tooltips, spirits, focuses, biographies, the lore
  and these documents were checked against `docs/STYLE_GUIDE.md`. About 150 fixes: figures for numbers
  of 10 and above, long sentences split, intensifiers and strings of adjectives replaced by facts.
- **A test now reads every line of text** in the mod (all localisation, the lore, LORE.md and
  README.md), so new text is checked the moment it is written.
- **Contradictions between the lore and the events fixed:**
  - Kresna divides the Free Territory of Pirin.
  - The Rila Fund was paid partly by the Arsenal's rifle sales abroad.
  - The uranium secret has a stated consequence: Western credits stop and the Armistice is open to
    revision.
  - The Tsar's audiences on 4 January and the envelope's two hiding places now match the events.
  - The royal physician's motive is given.
  - The 1948 Prime Minister has a name.
  - The Plovdiv shootings of 1949 were troops, not gendarmes.
  - Bulgaria is an observer on the Danube Commission.
- **Leader changes abroad** (the 72 succession events) open with what happened; the date moved into
  the details under it.

## Untested
- Nothing in this build has been run in the game. The 0.4.0 notes still apply. The biggest unknown is
  whether the game loads the extra history files that hold the leaders; `game.log` will say, with lines
  starting `[Iron Rose]`.
- Some event texts are longer or shorter than before. Whether they fit the event window without
  scrolling is untested.

## What I need from you
- Nothing to keep going. If something looks wrong when you play, send `error.log` and `game.log`.
- **For the 1954 map (Stage 2)** I need to read the game's own files. Your laptop lists the "Hearts of
  Iron IV" folder for Remote Control, but does not offer it to cloud sessions. To fix that, update the
  Claude desktop app on the laptop and allow cloud sessions to use the folder (Settings → Claude Code →
  Remote Control). Or start a Claude Code session on the laptop itself and give it the Stage 2 task.
  The files are only read, never copied into the mod.
