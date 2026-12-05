# Writing Guide

How Iron Rose sounds, and the rules every text follows. Read before writing any player-facing text.

## 1. Voice

**`docs/STYLE_GUIDE.md` sets the prose rules** (cause and consequence, specifics, distinct voices, the
banned filler, names and titles). Where it and this section differ, the style guide wins. This guide
keeps the formats, the real-person rules, transliteration and the glossary.

- **A political thriller told by adults.** Concrete, dry, precise. Let facts carry the weight.
- **Specific over general.** Not "the people are angry" but "In Pernik the night shift did not go
  down. The day shift sat on the pithead steps and waited to see who would come."
- **Every side gets its best argument.** The reader should understand why decent people join the
  Military League, the United Labour Front or the Crown Bloc, and what each has done.
- **No heroes, no cartoons.** Virtue and guilt live in the same people.
- **1950s idiom.** No modern slang, no anachronistic concepts ("narrative", "optics", "deep state").
  Ranks, offices and forms of address as a 1950s Bulgarian would use them.
- **Humour** is allowed, dry and in characters' mouths, never at the expense of victims.

## 2. Formats

| Text | Length | Notes |
|---|---|---|
| Event title | 2–6 words | Evocative, not a summary ("The Nineteenth Hour") |
| Event body (ordinary) | 120–250 words | One scene or one development; end on the choice |
| Event body (major) | 250–450 words | Two or three paragraphs; a quotation from a fictional character allowed |
| Event options | 2–4 | Each a real political choice with a voice ("Let Peshev read the law aloud"); effects in tooltips; no obviously correct option |
| News event | 80–180 words | Written as the world's press would write it, which may be wrong |
| Focus description | 40–100 words | In-world; what this means and who wants it |
| Decision description | 30–80 words | What it does in the world; the cost in plain words |
| National spirit | 20–60 words | In-world |
| Leader biography | 80–200 words | Public record for historical people; fuller for fictional ones |
| Archive document | 150–900 words | Typed as the real document would be: headers, reference numbers, dates, signatures |
| Loading tip | 1–2 sentences | Fictional voices or timeline facts |
| Superevent | 60–120 words plus a title line | Short; the image and music do the rest |

## 3. Real people

(From `CLAUDE.md` §4, repeated because it matters most.)
- Historical figures appear in their altered public roles: offices, decisions, elections, exile.
- Their positions are **summarised in narration**: "Petkov moved that the Assembly reject the
  testament." Never invent a direct quotation in quotation marks for them.
- No invented private lives, illnesses, affairs, vices or secret crimes for them. Secrets, diaries,
  confessions and private dialogue belong to fictional characters.
- Real quotations may be used only if documented and in context; when in doubt, paraphrase.
- Simeon II is living: public acts only; dignity always; never killed or humiliated.
- **Boris III is the one exception (decision D-014).** He may speak in quotation marks, write letters
  and notes, and his draft Address may be given in full. Write him as a tired, intelligent, guarded man
  who knows he has done something unforgivable for good reasons; never as a saint, never as a villain.
  Still no invented private scandals (affairs, vices, crimes of private life). His secret dealings with
  Moscow and London are acts of state and are fair game.
- **Queen Giovanna and the Rila Fund (owner decision Q-07).** She is the second signatory of the Fund
  until Simeon's majority and does not know what the account is. She never knowingly authorises a
  payment, and no event blames her for one. If she is told, her only public act is to refuse further
  signatures.

## 4. Sensitive material

- Violence is shown through consequences and witnesses, not spectacle.
- Historical crimes (1941 Drama, 1943 deportations, the Winter of the Gallows, the People's Courts,
  Greek reprisals of 1945, IMRO killings) are named honestly when the story touches them.
- Repression chosen by the player is shown from the victims' side as well as the government's.
- Fascist characters and texts are never written as admirable; their rhetoric appears only where the
  story needs it, framed by consequence.
- National questions (Macedonian, Thracian, Dobrujan, Turkish and Pomak identities) are voiced by
  characters with different views. The narrator does not settle them.

## 5. Names and transliteration

- English text uses the conventional English names where they exist (Sofia, Plovdiv, Tsar, Exarch,
  National Assembly). "Sabranie" may appear for colour.
- Otherwise transliterate Bulgarian with the Streamlined System: ж zh, ц ts, ч ch, ш sh, щ sht,
  ъ a, ю yu, я ya, й y; final -ия as -iya.
- 1954 place names of this timeline (see `docs/lore/geography.md`): Gorna Dzhumaya, Nevrokop, Sveti
  Vrach, Shumen, Ferdinand, Chepino, Tsaribrod.
- Currency: leva (lev, singular). Dates: "7 January 1954".

## 6. Localisation rules (Bulgarian-ready)

- Every visible string is a localisation key. No hard-coded text in scripts or GUI files.
- **Never assemble a sentence from fragments** (Bulgarian definite articles and agreement break it).
  Use complete sentences per key; use scripted localisation to choose between whole sentences.
- Avoid embedding numbers in sentences where Bulgarian would need plural forms; prefer "Seats: 44".
- Keep names in one place (character name keys) so translators change them once.

## 7. Glossary (for translators)

| English | Bulgarian | Note |
|---|---|---|
| National Assembly | Народно събрание | Narodno sabranie |
| Grand National Assembly | Велико народно събрание | Veliko narodno sabranie |
| Tsar | Цар | |
| Regency Council | Регентски съвет | |
| Privy Chancery | Личната канцелария на царя | "the Tsar's private chancery" |
| Agrarian Union (BANU) | Български земеделски народен съюз (БЗНС) | |
| Pladne / Vrabcha | „Пладне" / „Врабча" | Wings of BANU |
| Military League | Военен съюз | Voenen sayuz |
| Legion | Съюз на българските национални легиони | |
| Labour Service | Трудова повинност | |
| Second Bureau | Второ бюро | |
| Directorate of Public Security | Дирекция на обществената сигурност | |
| Iron Rose | Желязната роза | Zhelyaznata roza |
| Rila Armistice | Рилското примирие | |
| Free Territory of Pirin | Свободна територия Пирин | |
| Mountain Caches | Планинските скривалища | |
| Rose Reserve | Розовият резерв | |
| Svobodno Slovo | „Свободно слово" | Newspaper |
| Zhelezen Dol | Железен дол | Fictional village |

## 8. Example (tone reference; original text)

> **The Nineteenth Hour**
>
> The bulletin was pinned to the gate of Vrana at two in the afternoon. By three, the crowd on the
> Tsarigradsko road was a thousand strong and nobody was speaking. By four, someone had worked it out.
>
> "The doctor's car was at that gate at twenty to seven last night," said Elena Mavrodieva, to no one
> in particular. "They told us at two. That is nineteen hours. What were they doing for nineteen hours?"
>
> In the Chancery, Stoyan Kantardzhiev signed the last of the notices to foreign legations, capped his
> pen, and asked his secretary to have the stove in his office lit. It was a cold day. He had papers to
> keep warm by.
>
> *Option A:* "The Tsar is dead. Long live the Tsar." (Proceed with the testament.)
> *Option B:* "Ask Peshev what the constitution requires." (Open the regency question.)
