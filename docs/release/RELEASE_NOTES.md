# Iron Rose 0.8.0 — Superevents

## What changed
- **34 superevents in one window.** Every superevent now shows a picture, a headline, the place and
  date, a short quote, and a new **context paragraph** that says what happened and what it starts. The
  window is 20 pixels taller to fit it.
- **Five are in play now**, as before: the opening, the death of the Tsar, the funeral, the first cache
  found and the ships at Varna. Their texts are unchanged.
- **29 are written ahead of the content that will show them:** the Tsar comes of age, the end of the
  monarchy, the civil war and its end, each of the 14 ideologies taking power, the start and end of the
  wars over Macedonia, Thrace and Dobruja, a Soviet intervention and withdrawal, the end of the royal
  state, the nuclear catastrophe and the sealing of the Archive in 1976. Until that content exists, you
  can see them only through the debug previews below.
- **Debug previews.** Start the game with `-debug` (see INSTALL.txt). The Decisions screen then shows a
  category "Debug: Superevents" with one decision per superevent. Each shows its window to you and
  changes nothing else. Without `-debug` the category is hidden.
- **Pictures.** All but the opening are provisional pictures, stamped "PROVISIONAL" and labelled with
  the superevent's name, because several share a scene. Each has a prompt in `docs/ART_PROMPTS.md` for
  the final image.
- **A sound cue, not yet heard.** The mod now ships an original 3.4-second sting
  (`sound/BUR_superevent_sting.wav`), made by our own script. The game does not play it yet: a sound
  needs a definition file whose exact format must first be checked against a file of the game.

## Untested
- Nothing in this build has been run in the game.
- **The debug category and decisions**: whether `is_debug = yes` hides the category in a normal game and
  shows it with `-debug`, and whether a decision with no cost can be taken at once.
- **The context paragraph** and the taller window: the layout was checked with our own preview at
  1920 × 1080 and 2560 × 1440 using the longest texts, not in the game's fonts.
- Everything still untested from 0.7.0 and 0.6.0 (the window itself, hidden events, the motion, the
  Soviet crisis).

## Three things to look at in game
1. **Start with `-debug`**, open Decisions → "Debug: Superevents", and take three previews: no. 2 (The
   Tsar Is Dead), no. 11 (The Catastrophe) and no. 34 (The Archive Is Sealed). Check that the picture,
   the quote and the context paragraph all show, nothing is cut off, and "Continue" closes the window.
2. **Start without `-debug`** and check that the debug category is **not** in the Decisions screen,
   and that superevent no. 1 (The Iron Rose) appears at the start with its new context paragraph.
3. **error.log**: any line naming `BUR_debug_decisions.txt`, `BUR_debug_categories.txt`,
   `BUR_superevent_effects.txt`, `BUR_superevents_l_english.yml` or `is_debug`.

## What I need from you
- Nothing to keep going. If something looks wrong, send `error.log` and `game.log`.
- **To turn the sound on**, one game file: a text file from the game's `sound` folder that defines
  sounds (not an audio file). I only read its format; nothing is copied.
- **The game files** for Stages 1–3 (the 1954 map, the research tree, the game's own screens): see
  0.7.0. The laptop's "Hearts of Iron IV" folder is still not offered to cloud sessions.
- **Pictures:** the prompts in `docs/ART_PROMPTS.md`, now including 29 more superevents. Save them in
  `art_raw/` under the file names given there.
