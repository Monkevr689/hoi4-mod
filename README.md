# Iron Rose — alpha 0.9.0 ("Art Pipeline")

An original alternate-history total conversion for **Hearts of Iron IV**, centred on the Kingdom of
Bulgaria from **1 January 1954** to **31 December 1976**.

> In 1943 Tsar Boris III survives the illness that killed him in our history. In 1944 he breaks with
> the Axis and lets no foreign army into Bulgaria: not the German, not the Soviet, not the British.
> For two and a half years his army holds the Balkan range, Rila and the Rhodopes against both sides.
> The Rila Armistice of 1947 freezes the war. On 7 January 1954 the Tsar dies suddenly. His son
> Simeon II is 16. The game starts one week earlier.

The full story so far is in **[LORE.md](LORE.md)**.

## What this version is

This is an **early alpha**, not the finished mod. What changed, what is still untested and what is
needed next are in **[RELEASE_NOTES.md](RELEASE_NOTES.md)**. Installing takes three steps:
**[INSTALL.txt](INSTALL.txt)**.

### New in 0.9
- **Credits and an asset register.** `CREDITS.md` in the download says who made every picture. No
  picture in the game changed in this version.

### New in 0.8
- **Superevents with context.** Every superevent now explains what happened and what it starts. There
  are 34 written; five appear in play so far, and all can be previewed in a game started with `-debug`.

### New in 0.7
- **Governments can fall.** When Coalition Stability drops below 31, the opposition tables a motion of
  no confidence. If it passes, the Regency Council appoints one of three new cabinets, and the parties
  in government change with it.
- **The Soviet crisis and the first early ending.** If Eastern Influence climbs too high while the
  country looks ungovernable, Moscow demands a Soviet security mission. Refusing its final note ends
  the campaign. You are warned twice before that choice.

### New in 0.6
- **The Assembly votes.** Six bills of 1954 can be tabled from the decisions: the budget, the Army
  Estimates, an amnesty, a press law, cooperative credit and the Arsenal's exports. The Assembly window
  shows the count before the vote, party by party. Bargain, whip, ask the Crown or buy votes, then hold
  the vote. Every result has consequences, and bought deputies can talk.
- **Every window of the mod checked** at 1920×1080 and 2560×1440.

### New in 0.5
- **Every text rewritten to the style guide.** All events, tooltips, national spirits, focuses,
  decisions, character biographies and the lore follow one set of rules: a reason for every claim,
  figures instead of vague words, no filler. A test checks every line of text in the mod.
- **Contradictions fixed** between the lore and the events. They concern where the Kresna gorge
  divides Pirin, how the Rila Fund was paid for and what follows if the uranium secret comes out. They
  also concern the Tsar's audiences on 4 January, the royal physician's motive and the name of the 1948
  Prime Minister.

### New in 0.4
- Characters are recruited in history files, the only place the game allows it; successions promote
  them later.
- No script names a country tag the game does not define. Pirin, North Korea and North Vietnam wait for
  the map stage; Ceylon uses the game's tag.
- The Cold War weapons are technologies with bonuses, not custom equipment.

### Earlier versions
- **0.3:** the world's leaders to 1976. 14 countries start with their real heads of government,
  ministers and commanders, and 72 changes of leader follow on their historical dates. Each one is an
  event: follow history, or keep the present government and leave the historical track.
- **0.2:** a dark top bar with seven national meters and three windows: the National Assembly, the
  Mountain Caches minigame and the Kazanlak Design Bureau. It also brought superevents, 13 events
  around the caches and the Bureau, portraits and event pictures stamped **PROVISIONAL**, and 135
  hand-made icons.
- **0.1:** the 1954 bookmark with Bulgaria first, 14 ideologies with 55 sub-ideologies and 1954
  governments for 86 countries. Bulgaria's opening chapter has the Tsar's last week, the succession
  crisis and the first events of the investigation into his death. It also has a Regency focus tree of
  32 focuses and five Regency Council decisions.

## How to play the opening

Choose the only bookmark, **The Iron Rose**, and pick **Bulgaria**.

- **1–7 January 1954:** the Tsar's last week. He is preparing a speech to a special sitting of the
  National Assembly on 10 January, and almost no one knows what it will say. A Soviet colonel is in
  Sofia with a deadline. Your choices in these events matter later.
- **7–8 January:** the succession. The regency can be formed by the late Tsar's testament, by an act
  of the Assembly, or by a Grand National Assembly. You then live with the choice through the funeral,
  the Soviet deadline of 1 February and the first months of the Regency.
- **The Regency focus tree** opens when the Tsar dies. Its branches are the Crown, the Assembly, the
  Army, Public Order, Reconstruction, the Great Powers and the Truth. The Truth branch opens only as
  the investigation into the Tsar's death climbs.
- **Decisions → The Regency Council** shows the national meters, the investigation, and the seats of
  all 12 parties in the 240-seat National Assembly.
- **Decisions → The National Assembly** lists the bills you can table. A tabled bill opens the
  Assembly window on the count: how each party votes and how many of its deputies break ranks. The
  budget needs 121 votes for; every other bill needs more votes for than against. Between 0 and 4
  deputies are absent on the day, so a bill with no votes to spare can still fail.
- **A motion of no confidence** comes when Coalition Stability falls below 31. The window counts it as
  votes for the government, and the vote is held within 14 days. A motion cannot be withdrawn. If it
  passes, choose the next cabinet: Hadzhiev again, a cabinet of the centre, or Petkov's Agrarian
  Concord.
- **Watch Eastern Influence.** Above 74, with Public Unrest above 69 or Army Loyalty below 26, the
  Soviet Embassy sends a note. You can accept a Soviet security mission, ask the Armistice Commission
  to examine the claim, or refuse. Refusing the final note ends the campaign, and its tooltip says so.
- **The top bar** (under the game's own) has buttons for the **Assembly**, the **Caches** and the
  **Bureau**. Each window closes with its × or with Escape. Hover over anything for an explanation.
- **The Bureau** is introduced at the end of January, **the Caches** in mid-February. Draw on the
  caches when you need weapons more than you need deniability, and watch the Inspectorate.
- This alpha's story ends in **spring 1954**. After that the game runs on as a sandbox.

## Known gaps

- The map is the game's late-1930s map, corrected by script at game start. **Not yet done:** the
  division of Germany, Korea and Vietnam, the Republic of China on Taiwan, Poland's post-war borders,
  the Free Territory of Pirin and the Soviet naval district at Varna. This needs the game's own files
  (see RELEASE_NOTES.md).
- Armies, navies, air forces and technology are the game's 1936 ones, not 1954's.
- Other countries have 1954 governments but no content of their own yet.
- The Assembly votes on six bills of 1954, and a lost motion of no confidence changes the cabinet.
  More bills, elections, ministries and the investiture vote come later.
- Of the three early endings in the design, only the Soviet occupation exists so far.
- The armour in the caches cannot be drawn yet.

## Reporting problems

Send **`error.log`** and **`game.log`**, your game version (bottom left of the main menu) and
screenshots of anything that looks wrong. Where the logs are is in INSTALL.txt. The game rewrites the
logs every time it starts, so copy them as soon as you have quit.

## Content note

Iron Rose is a serious political drama. It acknowledges the crimes of the 1940s honestly, including
the deportation of the Jews of Bulgarian-occupied Thrace and Macedonia in 1943 and the atrocities
committed by every side in the War of the Two Fronts, including the royal army. It never turns them
into mechanics. Real people appear only in their public roles; their words are summarised, not
invented. The one exception is Tsar Boris III, whose letters and notes in the game are fiction.

## Credits

Iron Rose is original work. It contains no code, text or art from other mods. Hearts of Iron IV is
© Paradox Interactive; this is an unofficial fan modification.
