# Iron Rose — alpha 0.1 ("The Tsar's Last Week")

An original alternate-history total conversion for **Hearts of Iron IV**, centred on the Kingdom of
Bulgaria from **1 January 1954** to **31 December 1976**.

> In 1943 Tsar Boris III survives the illness that killed him in our history. In 1944 he breaks with
> the Axis and lets no foreign army into Bulgaria: not the German, not the Soviet, not the British.
> For two and a half years his army holds the Balkan range, Rila and the Rhodopes against both sides,
> until the Rila Armistice of 1947 freezes the war. On 7 January 1954 the Tsar dies suddenly. His son
> Simeon II is sixteen. The game starts one week earlier.

The full story so far is in **[LORE.md](LORE.md)**.

## What this version is (please read)

This is an **early alpha**, not the finished mod. It is the first playable slice:

- the **1954 bookmark**, with Bulgaria first;
- **fourteen new ideologies** (royalists, constitutionalists, liberals, social democrats, agrarians,
  Marxists, national communists, libertarian socialists, Christian democrats, the army junta,
  national conservatives, fascists, technocrats, federalists) with 55 sub-ideologies;
- **1954 governments for 86 countries**: the right leaders, ruling ideologies, popularities, NATO as a
  faction and the Soviet bloc held together by guarantees;
- **Bulgaria's opening chapter**: a cast of fourteen political leaders, six national meters (coalition
  stability, army loyalty, crown prestige, Soviet pressure, Western pressure, unrest) that turn into
  national spirits when they go too far, the Tsar's last week (nine events), his death and the
  succession crisis (thirteen events), the first two events of the investigation into his death,
  a **Regency focus tree** of 32 focuses in seven branches, and five Regency Council decisions;
- a generic 1954 focus tree for every other country.

**It has not yet been tested in the game.** It was written without access to the game files, so expect
some errors in `error.log`, and possibly things that do not work. Reporting them is the most useful
thing you can do (see *Reporting problems*).

**Art is placeholder.** Every icon and portrait is a marked magenta "PLACEHOLDER" image.

## Installing

1. Download the zip: <https://github.com/Monkevr689/hoi4-mod/archive/refs/heads/release.zip>
2. Unzip it. Inside the folder `hoi4-mod-release` you will find a folder **`iron_rose`** and a file
   **`iron_rose.mod`**.
3. Copy **both** into your Hearts of Iron IV `mod` folder:
   - Windows: `Documents\Paradox Interactive\Hearts of Iron IV\mod\`
   - macOS: `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/`
   - Linux: `~/.local/share/Paradox Interactive/Hearts of Iron IV/mod/`

   You should end up with `mod/iron_rose/descriptor.mod` and `mod/iron_rose.mod`.
4. Open the Paradox launcher, create a playset with **Iron Rose** only (no other mods), and play.
5. Choose the only bookmark, **The Iron Rose**, and pick **Bulgaria**.

No DLC is required.

## How to play the opening

- **1–7 January 1954:** the Tsar's last week. He is preparing a speech to a joint session of the
  National Assembly on 10 January, and almost no one knows what it will say. A Soviet colonel is in
  Sofia with a deadline. Your choices in these events matter later.
- **7–8 January:** the succession. Choose how the regency is formed (by the late Tsar's testament, by
  an act of the Assembly, or by a Grand National Assembly), then live with the consequences through the
  funeral, the Soviet deadline of 1 February and the first months of the Regency.
- **The Regency focus tree** opens when the Tsar dies. Its branches are the Crown, the Assembly, the
  Army, Public Order, Reconstruction, the Great Powers and the Truth. The Truth branch opens only as the
  investigation into the Tsar's death climbs.
- **Decisions → The Regency Council** shows the six national meters, the investigation, and the seats of
  all twelve parties in the 240-seat National Assembly.
- This alpha's story ends in **spring 1954**. After that the game runs on as a sandbox.

## Known gaps in alpha 0.1

- The map is vanilla's late-1930s map, corrected by script at game start (Austria, Czechoslovakia,
  Albania and many Asian and Middle Eastern states restored; the Baltic states in the USSR; the
  People's Republic on the Chinese mainland). **Not yet done:** the division of Germany, Korea and
  Vietnam, the Republic of China on Taiwan, Poland's post-war borders, the Free Territory of Pirin and
  the Soviet naval district at Varna.
- Armies, navies, air forces and technology are vanilla's, not 1954's.
- Other countries have correct 1954 governments but no content of their own yet.
- The National Assembly is shown as numbers; the parliament screen, votes and elections come later.
- Some vanilla events may still fire where their conditions happen to be met.

## Reporting problems

Please send the file **`error.log`**, plus your game version (shown at the bottom left of the main
menu) and screenshots of anything that looks wrong. The log is in:

- Windows: `Documents\Paradox Interactive\Hearts of Iron IV\logs\error.log`
- macOS: `~/Documents/Paradox Interactive/Hearts of Iron IV/logs/error.log`
- Linux: `~/.local/share/Paradox Interactive/Hearts of Iron IV/logs/error.log`

## Content note

Iron Rose is a serious political drama. It acknowledges the crimes of the 1940s honestly, including
the deportation of the Jews of Bulgarian-occupied Thrace and Macedonia in 1943 and the atrocities
committed by every side in the War of the Two Fronts, including the royal army. It never turns them
into mechanics. Real people appear only in their public roles; their words are summarised, not
invented. The one exception is Tsar Boris III, whose letters and notes in the game are fiction.

## Credits

Iron Rose is original work. It contains no code, text or art from other mods. Hearts of Iron IV is
© Paradox Interactive; this is an unofficial fan modification.
