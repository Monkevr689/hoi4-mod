# Style Guide

How Iron Rose is written, sentence by sentence. `docs/WRITING_GUIDE.md` covers the formats and
lengths, the real-person rules, transliteration and the glossary; this guide covers the prose itself.
Where the two differ, this guide wins.

**Status:** written for the owner's approval together with the rewritten opening (Step 5 of the 1954
world pass). The texts in §10 follow it. Everything else is rewritten to it only after approval.

---

## 1. The reader and the register

The reader is an adult who plays a political game for its politics. They know roughly what the Cold
War was and nothing about Bulgaria in 1954. Write for that reader the way a good historian writes for
a general audience: exact, unhurried, without showing off.

- The narrator reports. The narrator does not judge, foreshadow or set a mood. Judgement belongs to
  the characters, and the reader is trusted to draw their own conclusions.
- Facts carry the weight. A massacre is described by who gave the order, where, how many died and
  what was filed afterwards, not by adjectives.
- Restraint is not coldness. A specific detail (the tray that came back untouched) carries more
  feeling than any adjective for grief.

## 2. Rule one: every claim has a cause and a consequence

A sentence that says something happened must also let the reader find out **why** it happened and
**what it changed**. Both may be in the same sentence, in the next one, or in a referenced document,
but both must exist.

**Test.** For each claim, ask "why?" and "so what?". If the text cannot answer, add the answer or cut
the claim. A historical event that changes nothing in this story does not belong in the timeline.

| Before | After |
|---|---|
| Dec [A] Local ceasefire at Kresna. Smuggling across the lines becomes an industry. | Dec [A] The two divisional commanders at Kresna agree a local ceasefire, because neither can supply forward posts through the winter. The crossing points they open for the exchange of wounded become the route by which cigarettes, salt and penicillin pass between the British zone and the Redoubt, and in 1948 the route by which cached rifles reach the Greek Democratic Army. |
| Jul [H] Korean armistice. Arsenal sales slump. | 27 Jul [H] The Korean armistice ends the demand for old weapons. The Kazanlak Arsenal's export sales, which have paid into the Rila Fund since 1950, fall by more than half in six months. |

## 3. Rule two: be specific

Use dates, places, institutions, numbers and names. Prefer the specific word at every level.

| Vague | Specific |
|---|---|
| the authorities | the Directorate of Public Security; the Second Bureau; the Sofia city prosecutor |
| many people were arrested | about 400 people were arrested |
| a senior officer | Major General Nikifor Dryanovski, commander of the Sofia garrison |
| recently | on 28 December |
| the mountains | Rila; the Shipka Pass; the Western Rhodopes |
| a large sum | about CHF 40 million |
| some deputies | the 44 deputies of BANU–Pladne |

- **Numbers.** Figures for 10 and above, for every measurement, money, percentage and date; words for
  one to nine in running prose ("four hours", "41 villagers", "65,000 men", "14 per cent").
- **Dates.** "7 January 1954". In the timeline the year heads the section and entries start "7 Jan".
- **Times.** The 24-hour clock in the timeline, documents and the Archive ("18:40"); words in event
  narration and dialogue ("twenty to seven").
- **When a number is not known**, say so in the world's terms ("the Commission never agreed a
  figure") rather than hiding it behind "many".

## 4. Rule three: no side is simply good or evil

Every faction, state and person in Iron Rose has something it wants, something it fears, something it
has done that it would rather hide, and something it would sacrifice (`CLAUDE.md` §4). The text gives
each of those its reason.

- **Give the act and its reason in the same place.** Danailov ordered the Zhelezen Dol reprisal after
  an ambush killed 11 of his soldiers; 41 villagers were shot. Both facts, always together, and no
  adjective that tells the reader which one matters more.
- **No narrator verdicts.** Not "London calls it occupation. It is." but what the occupation consisted
  of, and who called it what.
- **The same standard for every side.** The People's Courts of the Ruse Government, the martial-law
  courts of the Redoubt and the Greek reprisals of 1945 are described with the same kind of facts.
- **Victims are named or counted, never used.** A death is not a plot device or a twist.
- **Fascism** (`CLAUDE.md` §4): its people are shown through what they did and what it cost others.
  Their rhetoric is quoted only when the scene needs it, and never left without its consequence.

## 5. Rule four: characters sound distinct

A reader should know who is speaking without the name. Each main character has a voice sheet: how
long their sentences are, what words they reach for, what they notice, and what they never say.
Voices belong in dialogue, letters and documents; the narrator keeps the house register throughout.

| Character | Sentences | Reaches for | Notices | Never |
|---|---|---|---|---|
| Boris III | Long, with a turn at the end; ironic about himself | Bookkeeping and gardening words; "one", "a man" | What a decision will cost, and who will pay | Speaks of glory or destiny |
| Stoyan Kantardzhiev | Even, subordinate clauses, conditionals | Legal and diplomatic terms; "the state", "the Crown", "one might" | Who has signed what, and who has seen it | Raises his voice; says "I want" |
| Boyan Danailov | Short declaratives; orders | Units, places, distances, times | Who is loyal and who is lying to his face | Uses an adjective he can avoid; mentions his sons |
| Nadezhda Rusinova | Precise, often a question | Documents: drafts, carbons, file numbers, keys | Who handled which paper, and when | Gives an opinion she has not been asked for |
| Kalin Nedev | Measured, with numbers and margins of error | Tonnes, grades, per cents, "within ten per cent" | What the figures leave out | Claims more certainty than the data allow |

Sample lines, in voice (original):

- Boris: *"I have kept two sets of books for seven years, Stoyan. A grocer who did that would be in
  Sliven by now, and the grocer would at least have known which set was true."*
- Kantardzhiev: *"If His Majesty reads that page on the tenth, the Russians will be in Burgas by the
  end of the month, and one would prefer to have the protocols in a safe rather than in the
  newspapers."*
- Danailov: *"Who has the key to the Bistritsa galleries tonight? His name and rank. Now."*
- Rusinova: *"This is the eleventh draft. The tenth had a page about Varna. Who took it out?"*
- Nedev: *"One hundred and eighty tonnes, within ten per cent. I did not put the margin in the report.
  His Majesty did not ask for one."*

Real people other than Boris III are never given invented words (`docs/WRITING_GUIDE.md` §3). Their
positions are summarised in narration, so they have no voice sheet.

## 6. Rule five: cut the filler

**Phrases.** The phrases in the table below are banned in every text written to this guide.
`tools/tests/test_style.py` reads the table and fails if one appears in a text listed in §10.

| Phrase (regular expression) | Write instead |
|---|---|
| `dark forces` | Name the service, party or person |
| `at a crossroads` | Say what the choice is and between whom |
| `[Ll]ittle did (he\|she\|they\|anyone\|we) know` | Nothing; or say who knew, and when |
| `would never be the same` | Say what changed |
| `[Ee]verything (changed\|shifted)` | Say what changed |
| `stage (is\|was) set` | Cut |
| `storm (is\|was) (brewing\|gathering)\|gathering storm` | Name the conflict |
| `in the shadows\|from the shadows\|shadowy` | Name who acted, and how it was hidden |
| `\bdestiny\b` | Cut |
| `[Ii]t was not to be` | Say what happened instead |
| `[Oo]nly time (will\|would) tell` | Cut |
| `shockwaves?` | Say who reacted, and how |
| `held (its\|their) breath` | Cut |
| `powder ?keg` | Name the conflict and its cause |
| `winds of change\|new dawn` | Cut |
| `\b(ominous\|ominously\|sinister\|chilling\|eerie)\b` | Give the fact that makes it threatening |
| `hung (heavy )?in the air\|hangs in the air` | Cut |
| `against all odds` | Give the odds |
| `\b(optics\|deep state\|game[- ]changer)\b` | Anachronisms; use 1950s words |

**Patterns.** These cannot be caught by a search, so the reviewer looks for them:

- **The dramatic one-liner.** A short sentence on its own at the end of a paragraph, written to sound
  ominous: "Athens never forgives it." "The Agrarians never forget." Either give the consequence as
  a fact ("Greek delegates raise it at every Commission session") or cut it. The style test flags any
  paragraph of an event description that is a single sentence of fewer than eight words.
- **Strings of adjectives.** Three adjectives in a row ("neutral, poor, proud and watched") are a
  list, not a description. Keep the one that carries a fact and turn it into a sentence with a number
  or a cause ("Bulgaria has been neutral since 14 March 1947 because the Armistice requires it").
- **The mood-explaining ending.** A last sentence that tells the reader how to feel about what they
  have just read ("The Tsar had not slept well since." "It was a cold day."). End on the fact or on
  the choice in front of the player.
- **Rhetorical questions in narration.** Characters may ask questions; the narrator does not.
- **Intensifiers** (very, deeply, utterly, truly, incredibly). Replace them with a fact or cut them.
- **Explaining the subtext** ("which was somehow worse"). If the scene shows it, the sentence is not
  needed; if it does not, rewrite the scene.

## 7. Rule six: plain, restrained English

- British spelling with -ise ("organise", "neutralise", "per cent", "programme", "defence").
- Active voice, unless the actor is unknown or is the point being withheld.
- One idea per sentence. Most sentences under 25 words; none over 40.
- **Tense.** The timeline and character entries in the present ("Boris dismisses Filov"); event
  narration in the past ("Lomov came to Vrana").
- **Figures of speech:** at most one per event, and only one a person of 1954 could have used.
- No exclamation marks in narration. No italics for emphasis (italics mark titles, foreign words and
  fictional names on first mention in lore documents).
- Abbreviations: spell out on first use in each text ("the Bulgarian Agrarian National Union
  (BANU)"); the party wings are always "BANU–Pladne" and "BANU–Vrabcha", with an en dash.
- Dialogue tags are "said" and "asked". People do not hiss, growl or breathe their words.

## 8. Rule seven: correct Bulgarian names and titles

Transliteration follows `docs/WRITING_GUIDE.md` §5 (the Streamlined System, with the conventional
English forms Sofia, Tsar and Exarch). Titles and forms of address in English text:

| Person or office | Write | Address | Bulgarian | Notes |
|---|---|---|---|---|
| Boris III | Tsar Boris III; the Tsar | Your Majesty | Цар Борис III | Title: Tsar of the Bulgarians (Цар на българите), not "King of Bulgaria". Foreign newspapers in-world may say "King Boris", as the British and American press did |
| Simeon II | Simeon, Prince of Tarnovo (to 7 January 1954); Tsar Simeon II | Your Royal Highness; then Your Majesty | Княз Търновски; Цар Симеон II | Born 16 June 1937. Public acts only |
| Queen Giovanna | Queen Giovanna; the Queen; from 7 January the Queen Mother | Your Majesty | Царица Йоанна | Public role only (Q-07) |
| Prince Kiril | Prince Kiril; Prince Kiril of Preslav | Your Royal Highness | Княз Кирил Преславски | Public role only |
| Exarch Stefan I | the Exarch; Exarch Stefan | Your Beatitude | Екзарх Стефан I | Head of the Bulgarian Exarchate in this timeline (he resigned in 1948 in ours) |
| Prime Minister | the Prime Minister; Prime Minister Hadzhiev | Mr Prime Minister | министър-председател | Chairs the Council of Ministers |
| Chairman of the National Assembly | the Chairman of the Assembly; Chairman Peshev | Mr Chairman | председател на Народното събрание | Not "Speaker". The Assembly has one chamber: it holds sittings, never a "joint session" |
| Chief of the Privy Chancery | the Chief of the Chancery | Mr Kantardzhiev | началник на Личната канцелария на царя | The Chancery is the Tsar's private office, not a ministry |
| Army ranks | General, Lieutenant General, Major General, Colonel | General; Colonel | генерал, генерал-лейтенант, генерал-майор, полковник | |
| Navy ranks | Captain First Rank | Captain | капитан I ранг | Not "Captain (navy)" |

- **Women's surnames** take the feminine ending: Rusinova, Mavrodieva, Kirova, Grueva, Doseva. A
  couple are "the Kirovs", a woman alone "Rada Kirova".
- **Patronymics** appear only in documents and formal address ("Stoyan Petrov Kantardzhiev"); never in
  narration.
- **Place names** are the 1954 names of this timeline (`docs/lore/geography.md`): Gorna Dzhumaya,
  Nevrokop, Shumen, Ferdinand, Tsaribrod.
- **Institutions** are named as Bulgarians named them, translated: the National Assembly, the Council
  of Ministers, the Holy Synod, the Bulgarian Telegraphic Agency, the Directorate of Public Security,
  the Second Bureau of the General Staff.
- **Spellings** in `docs/WORLD_1954.md` §9.2 are canon and are checked by
  `tools/tests/test_world_bible.py`.

## 9. Text types

**Timeline entry.** Date, the label ([H], [A] or [H*]), what happened, why, and what it changed. Two
to four sentences. A label [A] entry that changes nothing later is cut.

**Character entry.** One line of identity (name, label, office, age on 1 January 1954), then: the
record (what they did, with dates and causes), what they want, what they fear, what they hide, what
they would sacrifice, their relationships (each with its cause), their voice (from the sheet in §5)
and the arcs the game can give them. Historical people get the record and their public positions only.

**Event.** One scene or one development. Open on a specific time and place. Every paragraph adds a
fact the player needs for the choice. End on the situation that forces the choice, never on a mood.
Options are things a person does, in that person's voice where the option is a line of speech, and
no option is obviously right. Tooltips state the mechanical consequence plainly.

## 10. Texts already written to this guide

The style test (`tools/tests/test_style.py`) checks these texts. The first three rows were the
approved sample; since release 0.5 the last row covers everything else, so a new text is checked the
moment it is added.

| Text | Where |
|---|---|
| The timeline 1943–1954 | `docs/lore/timeline.md` |
| The five main characters: Boris III, Stoyan Kantardzhiev, Boyan Danailov, Nadezhda Rusinova, Kalin Nedev | `docs/lore/characters.md` |
| The first five events: `BUR_prologue.1` to `BUR_prologue.5` | `localisation/english/BUR_prologue_l_english.yml` |
| Every other text: all localisation, the lore bible, the player's `LORE.md` and `README.md` | `localisation/english/*.yml`, `docs/lore/*.md`, `docs/release/LORE.md`, `docs/release/README.md` |

## 11. Checklist before committing a text

1. Every claim: can the reader find why, and what followed?
2. Every vague word (many, some, the authorities, recently): replaced by a number, a name or a date?
3. Every side: is its reason given, and its cost?
4. Every speaker: recognisable without the name? Real people summarised, not quoted (Boris excepted)?
5. No banned phrase, no one-liner ending, no string of three adjectives, no mood-explaining ending?
6. Names, titles and spellings as in §8 and the bible's §9.2? Dates as in the bible's §9.1?
7. `python3 -m unittest discover -s tools/tests -t tools` passes.
