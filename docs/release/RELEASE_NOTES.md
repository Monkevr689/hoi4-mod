# Iron Rose 0.7.0 — No Confidence

## What changed
- **Motion of no confidence.** After the Tsar's death, while Coalition Stability is below 31 and no bill
  is before the Assembly, the opposition may table a motion (a 50% chance each month). It opens the
  Assembly window on the count. The window counts the motion as votes **for the government**: parties
  are marked "Supports" or "Opposes". Your tools work as for a bill, but a motion cannot be withdrawn.
  The vote is held when you hold it, or after 14 days. After a motion, none comes for 180 days.
- **Three successor cabinets.** If the motion passes, choose the next government: Hadzhiev's second
  cabinet (the same five parties), a cabinet of the centre under Mihail Gendov (without the Crown
  Bloc, with the Social Democrats and Zveno), or Petkov's Agrarian Concord. The parties in government,
  the government's seats and each party's trust change, and every later vote is counted with the new
  government.
- **The Soviet crisis.** When Eastern Influence is above 74 and either Public Unrest is above 69 or Army
  Loyalty is below 26, the Soviet Embassy demands a Soviet security mission. Accept it, ask the
  Armistice Commission to examine the claim (60 days), or refuse (30 days). If the pretext still holds
  then, a final note follows; if not, Moscow lets the matter drop for a year.
- **The first early ending: Soviet occupation.** Refusing the final note ends the campaign: Soviet
  troops land at Varna, a superevent shows it, and an epilogue tells what became of the Regency and of
  the investigation of the Tsar's death. You may play on as a sandbox. The ending is announced in the
  tooltips of both notes before you choose.
- **Balance on paper:** the first cabinet survives a motion three times in four without help and is
  safe with the whip. The cabinet of the centre falls without the whip. Details in
  `docs/design/parliament.md` §6.2.

## Untested
- Nothing in this build has been run in the game. Tests run the motion, the cabinets and the whole
  Soviet crisis through our own small interpreter; the game's own handling is unchecked.
- **Hidden events** (`hidden = yes`): the motion's vote after 14 days and Moscow's second look both
  depend on them.
- Whether `SOV = { puppet = BUL }` makes Bulgaria a Soviet puppet as intended, and whether
  `country_exists` works on a tag that is not yet set up by the 1954 map.
- Flags with a duration (`days = 180` and `days = 365`) for the cooldowns.
- **Superevent 5** ("The Ships at Varna") uses the same window as superevents 1–4, which are also
  untested in game.
- How often Coalition Stability actually falls below 31, and Eastern Influence rises above 74, in a
  real game. The balance above is on paper only.
- The 0.6.0 notes still apply: the scripted GUI `_visible` rules, variable arithmetic and the AI's
  lobbying.

## What I need from you
- Nothing to keep going. If something looks wrong when you play, send `error.log` and `game.log`.
- **For the 1954 map (Stage 2) and the game's own screens (Stage 3)** I need to read the game's files.
  Your laptop lists the "Hearts of Iron IV" folder for Remote Control, but does not offer it to cloud
  sessions. Update the Claude desktop app on the laptop and allow cloud sessions to use the folder
  (Settings → Claude Code → Remote Control). Or start a Claude Code session on the laptop and give it
  the Stage 2 task. The files are only read, never copied into the mod.
- **Pictures (Stage 4):** generate the images in `docs/ART_PROMPTS.md` and upload them to `art_raw/` on
  `main` under the file names given there. For the six real people, a photograph whose licence allows
  use, with its source. The new superevent picture, `BUR_super_varna_ships`, is in the list.
- **The sources of the four photographs** sent with the icon sheets (MiG-21, National Assembly, Shipka
  memorial, Alexander Nevsky Cathedral). They stay out of the public repository until their licence is
  known.
