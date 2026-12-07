# Iron Rose 0.4.0 — Stage 1: Stable

## What changed
- **Characters** are recruited where the game allows it: in history files. Each country with Iron
  Rose characters has `history/countries/<TAG> - Iron Rose.txt`, loaded beside the game's own file.
  The 1954 leader, ministers, generals and every later leader (to 1976) are recruited at game start.
  Successions now *promote* the next leader instead of recruiting him.
- **Country tags**: three tags that the game does not define (Pirin `PIR`, North Korea `NKR`, North
  Vietnam `DRV`) are no longer named in script. They return with Stage 2, defined by the mod. Ceylon
  uses the game's tag `SRL`, and the Danzig annexation is gone (the game has no Danzig tag).
- **Equipment**: the nine Cold War weapons are no longer custom equipment. The Bureau's technologies
  now give infantry and army bonuses instead. Mountain Caches hand out equipment by type, and the
  game gives the best model you have unlocked.
- **Interface**: the meter strip under the top bar no longer uses the `CENTER_UP` orientation.
- **On-actions**: the monthly Cold War weapons grants run once a month from Bulgaria, instead of once
  per country.
- **Validator**: a new check (`tools/checks/engine.py`) fails the build on any of these six errors.

## Untested (nothing in this build has been run in the game)
- Whether the game loads two history files for one country. If it does not, the leaders do not appear.
  At game start the mod writes a line to `logs/game.log` for each country whose Iron Rose file did not
  load (search for `[Iron Rose]`). The last of those lines is `history check done`.
- Later generals and admirals are available from 1954, not from their historical dates.
- The game's own 1936/1939 history still loads beneath the 1954 changes: armies, technologies, national
  spirits and some borders. That is Stage 2, and it needs the game files.

## What I need from you
- Nothing to keep going. When you play: send `error.log` and `game.log` from
  `Documents\Paradox Interactive\Hearts of Iron IV\logs` if anything looks wrong.
- For Stage 2 (the 1954 map), the game files: see the end of README.md.
