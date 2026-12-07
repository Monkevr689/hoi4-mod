# The World on 1 January 1954 — World Bible

**Status: draft for the owner's approval (NEXT PASS, Step 2).** Nothing in the game is built from
this file until the owner approves it.

This file records the facts of the game's start date: every country's borders, offices, ruling party,
ideology, alliances and conflicts on **1 January 1954**. It is the factual source. It differs from
`docs/design/world_1954.md`, which maps those facts onto game keys (leaders, ideology popularity,
blocs) and is checked against this file by `tools/tests/test_world_bible.py`.

## How to read this file

**Labels.**
- **REAL**: borders, offices, governing parties, alliances and conflicts are those of our history on
  1 January 1954. A REAL entry may note how a country *regards Bulgaria* differently. Each such note
  names its cause.
- **DIVERGED**: at least one of borders, offices, parties, alliances, treaty obligations or conflicts
  differs from our history. Every difference names a cause from §1, and every cause leads back to the
  point of divergence (D-00). Where no cause reaches a country, it keeps real history.

**Sources.** Facts were checked on 5 December 2026 by web search, because this environment cannot load
Wikipedia or worldstatesmen.org directly. Each entry links the pages the search returned: official
government and parliament sites, the US State Department's *Foreign Relations of the United States*
(FRUS), Britannica, national archives and Wikipedia. Where sources disagree, the entry says so and
gives both dates. Facts that no search confirmed are listed in §6 and marked *(unverified)* in place.

**Fictional people** are marked *(fictional)*. Every other person named here is historical and
appears in an office they really held, or (for Bulgaria and Pirin) in an office this timeline gives
them. The real-person rules of `CLAUDE.md` §4 apply.

**Field order** in every entry: Borders, Head of state, Head of government, Ruling party, Ideology,
Alliances, Conflicts, then optionally Later in 1954, Cause (DIVERGED only), Sources. "Ideology" gives
the game keys from `docs/design/world_1954.md` (ruling ideology / leader's sub-ideology).

---

## 1. The point of divergence and the chain of causes

Every divergence in this file traces back through this table. Dates and terms are canon and match
`docs/lore/timeline.md`.

| ID | Date | What happened | Caused by |
|---|---|---|---|
| D-00 | 28 August 1943 | **Point of divergence.** Boris III survives the illness that killed him in our history. *Dr Lazar Tsonchev (fictional)* persuades the court at Vrana to stop the German specialists' treatment. The Tsar's heart never fully recovers | — |
| D-01 | 2–7 September 1944 | Muraviev's government proclaims "armed neutrality": no foreign army will cross Bulgarian soil. On 7 September Boris orders **Plan Iron Rose**: the army leaves the Danubian plain and the coast without fighting and falls back to the Balkan range, Rila and the Rhodopes | D-00: a living Tsar can refuse both blocs, which a regency could not |
| D-02 | 9 September 1944 | The Fatherland Front coup in Sofia **fails**. The Palace Guard and the Sofia garrison retake the War Ministry. Kimon Georgiev and Damyan Velchev escape to the Soviet lines | D-01: the army is concentrated around Sofia and loyal to a Tsar who is present |
| D-03 | September 1944 – March 1947 | **The War of the Two Fronts.** The Red Army occupies the north and the coast; Soviet assaults on the passes fail (Battle of the Passes, 12 October – 20 November 1944). British and Greek forces land at Kavala and Alexandroupolis (Operation Hesperus, 28 January 1945) and fight up the Struma and into the Eastern Rhodopes. Approximate dead: Bulgarian military 110,000, Bulgarian civilians 140,000, Soviet 46,000, British and Commonwealth 9,000, Romanian 7,000, Greek 6,500, Yugoslav 5,000 | D-01, D-02: neither bloc accepts a neutral Bulgaria that has not surrendered |
| D-04 | 26 October 1944 | Kimon Georgiev proclaims the Provisional Government of the Fatherland Front (the **Ruse Government**) in Soviet-occupied Ruse. Its People's Courts pass over 1,400 death sentences by early 1946 | D-02, D-03 |
| D-05 | 14 March 1947 | **The Armistice of Rila Monastery**, signed by Bulgaria, the USSR, the United Kingdom and the United States. Yugoslavia, Greece, Romania and Turkey sign accession protocols. It replaces, for Bulgaria, the Paris peace treaty of our history (10 February 1947) | D-03: a military stalemate in the mountains |
| D-06 | 14 March 1947 (Article 3) | **Southern Dobruja to Romania** on the 1913–1940 border, without a population exchange | D-05; Romania fought beside the Red Army in Dobruja and northern Bulgaria (D-03) |
| D-07 | 14 March 1947 (Article 4) | **Varna Naval District leased to the USSR for 25 years** (to 14 March 1972): the bay, the port, Euxinograd palace and the Galata headland | D-05 |
| D-08 | 14 March 1947 (Article 5) | **Free Territory of Pirin** under a Neutral Administrator and a Tripartite Commission (USSR, UK, USA); plebiscite no later than 14 March 1957. The administrator since November 1947 is the Swedish diplomat *Gustaf Ekström (fictional)* | D-05 |
| D-09 | 14 March 1947 (Articles 2, 6, 7, 9, 10) | Bulgaria's **permanent neutrality**; the **Rhodope demilitarised zone** under Commission observers; an **army ceiling of 65,000** (no bombers, no submarines, no artillery above 155 mm, at most 90 combat aircraft and 120 tanks); all parties legal except fascist organisations; the Ruse Government dissolved, its members amnestied. Most of its leaders, with Georgiev, go to Moscow | D-05 |
| D-10 | 14 March 1947 (secret) | Secret supplements **VII-M** (Bulgarian uranium from Buhovo to the USSR, expiring 14 March 1957) and **VII-L** (a British stay-behind network, later called HEATHER, endorsed by the United States). Known to about twelve people (`docs/lore/secrets.md`) | D-05; the atomic bomb makes Buhovo ore valuable (August 1945) |
| D-11 | 1948–1952 | Bulgaria stays outside **Comecon** (founded January 1949) and **NATO** (April 1949). Bulgarian arms from the Mountain Caches reach the Greek Democratic Army through Pirin in 1948. The Plovdiv shootings (11 November 1949) | D-09 (neutrality, hidden weapons) |
| D-12 | 1946 and 1950 | The **Edirne lifeline** (American and Swiss relief through Turkey, winter 1946) and the **Edirne Protocol** (1950) on trade, transit and minority rights | D-03: Turkey prefers a neutral Bulgaria to a Soviet one |
| D-13 | February 1951 | After the **Kazanlak Plot** the Assembly passes the Defence of the Realm Act, which bans the Bulgarian Communist Party as an armed conspiracy rather than as a party, so that the government can claim Article 9 still holds; about 400 arrests; Traicho Kostov sentenced to twelve years in Sliven prison. The party's leadership abroad, under Valko Chervenkov, lives in Moscow. The Soviet member of the Tripartite Commission calls the ban a breach of Article 9; the British and American members block a ruling | D-02, D-09 |
| D-14 | 1950–1951 (absence) | **No expulsion of Bulgarian Turks.** In our history the communist government drove about 154,000 Turks into Turkey in two waves from 10 August 1950. Here there is no communist government to do it, so the Turkish minority remains in Bulgaria | D-02 |
| D-15 | 1947–1948 | Moscow promises in March 1947, as an unwritten part of Supplement VII-M, not to support Yugoslavia's claim to Pirin, but backs Tito in public until the Cominform expels Yugoslavia (28 June 1948). Tito keeps making the claim alone. The 1947 Bulgarian–Yugoslav federation talks of our history never happen. The Yugoslav rail corridor through Tsaribrod reopens to Bulgarian trade | D-02, D-08 |
| D-16 | 1948–1953 | The **Rila Fund**, opened in 1948 at a Zürich bank and controlled by the Privy Chancery, receives British Swiss-franc payments under VII-L and Soviet gold under VII-M. From 1950 the **Kazanlak Arsenal** adds the proceeds of refurbished German and captured Soviet weapons sold through Swiss and Lebanese intermediaries | D-09, D-10 |
| D-17 | 28 December 1953 | *Colonel Arkady Lomov (fictional)* of Soviet state security arrives in Sofia under diplomatic cover, carrying Beria's Bulgarian file (Beria executed 23 December 1953) | D-10 |
| D-18 | 1949–1953 | The CIA's Bulgarian programme, **Project THORN**, opened in 1949, funds newspapers, émigré radio and promising politicians. A neutral Bulgaria with legal parties (Article 9) and no Western garrison is open to this kind of influence, and Washington has no other means of it | D-09, D-11 |

---

## 2. The world in brief

On 1 January 1954 the Cold War is ten months past Stalin's death and five months past the Korean
armistice. Moscow is ruled collectively: Malenkov chairs the Council of Ministers, Khrushchev has led
the party since September 1953, Voroshilov is head of state. Eisenhower has been President for a year.
Churchill, 79, is in his third ministry. France is losing in Indochina; Dien Bien Phu will fall on
7 May. Germany is two states; Austria and Trieste are occupied; the Saar is a French protectorate.

Our divergence is strong in the Balkans and fades with distance. Bulgaria is a neutral kingdom bound
by the Rila Armistice, with Southern Dobruja in Romania, Pirin under international administration and
a Soviet naval base at Varna. Everywhere else the offices and borders are those of our history; what
changes is how capitals think about Bulgaria.

---

## 3. Alliances, blocs and treaty regimes

| Name | Members on 1 January 1954 | Dates | Label | Sources |
|---|---|---|---|---|
| North Atlantic Treaty Organization | USA, United Kingdom, France, Canada, Italy, Belgium, Netherlands, Luxembourg, Denmark, Norway, Iceland, Portugal, Greece, Turkey (14) | Founded 4 April 1949; Greece and Turkey acceded 18 February 1952. West Germany joins 9 May 1955 | REAL | [NATO](https://www.nato.int/cps/en/natohq/news_84445.htm) |
| Balkan Pact (Treaty of Friendship and Cooperation, Ankara) | Greece, Turkey, Yugoslavia | Signed 28 February 1953, no military clauses. The military alliance follows at Bled on 9 August 1954 (in force 21 May 1955) | REAL. In Sofia it reads as an encirclement treaty (D-05, D-15) | [FRUS 1952–54 VIII](https://history.state.gov/historicaldocuments/frus1952-54v08/ch3sub1), [Wikipedia](https://en.wikipedia.org/wiki/Balkan_Pact_(1953)) |
| Council for Mutual Economic Assistance (Comecon) | USSR, Poland, Czechoslovakia, Hungary, Romania, Albania, German Democratic Republic | Founded in Moscow 5–8 January 1949 (announced 25 January); Albania February 1949; GDR September 1950 | **DIVERGED**: Bulgaria, a founding member in our history, is absent (D-11) | [Britannica](https://www.britannica.com/topic/Comecon), [Wikipedia](https://en.wikipedia.org/wiki/Comecon) |
| Communist Information Bureau (Cominform) | Communist parties of the USSR, Poland, Czechoslovakia, Hungary, Romania, France, Italy; the Bulgarian Communist Party, a founder, in exile since its ban of February 1951 and represented by Valko Chervenkov (Q-03) | Founded at Szklarska Poręba, 22–27 September 1947; Yugoslavia expelled 28 June 1948 | **DIVERGED** (D-13: the Bulgarian member party is in exile) | [Wikipedia](https://en.wikipedia.org/wiki/Cominform) |
| Armistice of Rila Monastery and the Tripartite Commission | Signatories: Bulgaria, USSR, United Kingdom, USA. Accession protocols: Yugoslavia, Greece, Romania, Turkey | 14 March 1947; Pirin plebiscite due by 14 March 1957; Varna lease to 14 March 1972 | **DIVERGED** (D-05 to D-09) | `docs/lore/timeline.md` |
| Edirne Protocol (Bulgaria–Turkey) | Bulgaria, Turkey | 1950: trade, transit, minority rights | **DIVERGED** (D-12) | `docs/lore/timeline.md` |
| Sino-Soviet Treaty of Friendship, Alliance and Mutual Assistance | USSR, People's Republic of China | Concluded 14 February 1950 | REAL | [Wilson Center](https://wilsoncenter.org/blog-post/sino-soviet-alliance-70-years-later) |
| ANZUS | Australia, New Zealand, USA | Signed 1 September 1951, San Francisco | REAL | [Office of the Historian](https://history.state.gov/milestones/1945-1952/anzus) |
| US–Japan Security Treaty | USA, Japan | Signed at San Francisco on 8 September 1951; in force 28 April 1952 ([Wikipedia](https://en.wikipedia.org/wiki/Security_Treaty_Between_the_United_States_and_Japan)) | REAL | [Presidio Trust](https://presidio.gov/explore/blog/the-signing-of-the-pacific-security-treaties-in-the-presidio) |
| US–Republic of Korea Mutual Defense Treaty | USA, South Korea | Signed 1 October 1953; in force from 18 November 1954 | REAL | [Wikipedia](https://en.wikipedia.org/wiki/Mutual_Defense_Treaty_(United_States%E2%80%93South_Korea)) |
| Inter-American Treaty of Reciprocal Assistance (Rio Pact) | USA and the Latin American republics | Signed 1947 | REAL | [Stimson Center](https://stimson.org/2025/the-quiet-demise-of-the-rio-treaty/) |
| League of Arab States | Egypt, Iraq, Jordan, Lebanon, Saudi Arabia, Syria, Yemen; Libya (joined 1953) | Founded 1945 | REAL | [Britannica](https://www.britannica.com/topic/Arab-League), [Wikipedia](https://en.wikipedia.org/wiki/Member_states_of_the_Arab_League) |

Not yet founded on 1 January 1954: SEATO (8 September 1954), the Western European Union (Paris
Agreements, 23 October 1954), the Baghdad Pact (1955), the Warsaw Pact (14 May 1955).

## 4. Conflicts on 1 January 1954

| Conflict | Sides | State on 1 January 1954 | Label | Sources |
|---|---|---|---|---|
| First Indochina War | France, the State of Vietnam, Laos and Cambodia against the Viet Minh (Democratic Republic of Vietnam) | Open war. Dien Bien Phu is under construction as a French base; it falls on 7 May 1954 after 56 days of siege. Geneva Accords 21 July 1954 | REAL | [Chemins de mémoire](https://www.cheminsdememoire.gouv.fr/en/node/7042), [FRUS 1952–54 XIII](https://history.state.gov/historicaldocuments/frus1952-54v13p2/persons) |
| Malayan Emergency | British and Commonwealth forces against the Malayan National Liberation Army | Declared June 1948; ends 1960 | REAL | [National Army Museum](https://www.nam.ac.uk/explore/malayan-emergency), [IWM](https://www.iwm.org.uk/history/cold-war/end-of-empire/malayan-emergency) |
| Mau Mau uprising | British colonial government of Kenya against the Kenya Land and Freedom Army | State of emergency since 20 October 1952 | REAL | [Wikipedia: Mau Mau rebellion](https://en.wikipedia.org/wiki/Mau_Mau_rebellion) |
| Korean War | — | **Not a war on 1 January 1954**: armistice of 27 July 1953 | REAL | `docs/lore/timeline.md` |
| Chinese Civil War, unended | People's Republic of China against the Republic of China (Taiwan) | No peace; offshore islands contested. First Taiwan Strait Crisis from September 1954 | REAL | [Papers Past, 24 September 1954](https://paperspast.natlib.govt.nz/newspapers/CHP19540924.2.101) |
| Algerian War | — | **Not yet**: begins 1 November 1954 | REAL | — |
| The Pirin line | Yugoslav border troops, IMRO bands, Commission gendarmerie | No war; a gunfight in October 1953 left seven dead | **DIVERGED** (D-08, D-15) | `docs/lore/timeline.md` |
| Bulgaria's banned communists | Royal government against the underground Bulgarian Communist Party and its legal front, the United Labour Front | Political struggle, no armed rising | **DIVERGED** (D-13) | `docs/lore/timeline.md` |

---

## 5. Countries

Order: Bulgaria and its neighbours, the great powers, Western Europe, the Soviet bloc, the Middle East
and North Africa, Africa, South Asia, East and South-East Asia, the Americas, Oceania, then
microstates and territories without a game tag.

### 5.1 Bulgaria and the Balkans

### BUL · Kingdom of Bulgaria · DIVERGED
- **Borders:** the frontiers of the Treaty of Neuilly (1919), less Pirin, which is the Free Territory
  (D-08). Southern Dobruja, regained by the Treaty of Craiova on 7 September 1940, is Romanian again,
  on the 1913–1940 line (D-06). The Western Outlands (Tsaribrod,
  Bosilegrad) remain Yugoslav, as since 1919. The Varna Naval District is Bulgarian land leased to the
  USSR until 14 March 1972 (D-07). A demilitarised strip runs along the Rhodope frontier with Greece
  (D-09). Population about 6.6 million, of whom about 560,000 are Turks (Q-05).
- **Head of state:** Tsar Boris III. Heir: Simeon, Prince of Tarnovo, aged 16 (born 16 June 1937).
- **Head of government:** *Ivan Hadzhiev (fictional)*, a partyless career diplomat, Prime Minister of
  the Government of National Concord since November 1952. Deputy Prime Minister: Dimitar Gichev
  (BANU–Vrabcha).
- **Ruling party:** none formally; the Prime Minister is partyless. The coalition holds 122 of the
  240 seats elected on 12 October 1952: BANU–Vrabcha 34, Crown Bloc 28, Democratic Party 26, Tarnovo
  Constitutional Union 24, Christian Democratic Union 10. Opposition 118: BANU–Pladne 44 (Nikola
  Petkov), Social Democratic Party 22, National Union 20, United Labour Front 18, Zveno Circle 6,
  Balkan Union 4, Union for Rights and Equality 4.
- **Ideology:** `royalist` / `partyless_regime`. A constitutional monarchy in which the Tsar picks a
  partyless Prime Minister; elections under Commission observation.
- **Alliances:** none. Permanent neutrality under Article 2 of the Rila Armistice. Not a member of
  NATO, Comecon or the Balkan Pact. Edirne Protocol with Turkey (1950). Obligations to the Tripartite
  Commission.
- **Conflicts:** no war. The Communist Party has been banned since February 1951 (D-13). IMRO and
  Yugoslav agents work across the Pirin line. Soviet pressure through Varna and Supplement VII-M
  (D-10, D-17). Army ceiling 65,000 men; the weapons the Armistice forbids are hidden in the Mountain
  Caches (D-09).
- **Later in 1954:** Boris III dies at Vrana shortly before 19:00 on 7 January; the palace announces
  his death at 14:00 on 8 January. Simeon II reigns under a Regency Council chaired by Prince Kiril
  until he comes of age on 16 June 1955.
- **Real people whose lives differ:** Prince Kiril, Nikola Petkov and Traicho Kostov are alive. In our
  history the People's Court had Kiril shot on 1 February 1945, Petkov was hanged on 23 September 1947
  and Kostov was executed on 16 December 1949. Here there was no communist government to try them
  (D-02); Kostov is in Sliven prison (D-13). Dimitar Peshev, tried by the People's Court in our
  history, is Chairman of the National Assembly. Dimitar Gichev leads BANU–Vrabcha and is Deputy
  Prime Minister, and Kosta Lulchev chairs the Social Democratic Party; both were persecuted by the
  communist government in our history *(their sentences unverified)*. Kimon Georgiev, Prime Minister
  in Sofia from 1944 to 1946 in our history, lives in Moscow (D-09). Exarch Stefan I, forced to resign
  on 6 September 1948 and interned in our history, is still Exarch. Valko Chervenkov, Prime Minister in our history, leads the
  banned party from Moscow (D-13). Todor Zhivkov, who became First Secretary on 4 March 1954 in our
  history, is an underground organiser in Sofia. Georgi Damyanov, our history's head of state
  (Chairman of the Presidium of the National Assembly, 1950–1958), holds no office.
- **Cause:** D-00 through D-18.
- **Sources (our history, for comparison):** [Georgi Damyanov](https://en.wikipedia.org/wiki/Georgi_Damyanov),
  [Todor Zhivkov](https://en.wikipedia.org/wiki/Todor_Zhivkov),
  [Valko Chervenkov](https://en.wikipedia.org/wiki/Valko_Chervenkov). This timeline:
  `docs/lore/timeline.md`, `docs/lore/factions.md`, `docs/design/parliament.md`.
  Checked 5 December 2026: [Prince Kiril](https://en.wikipedia.org/wiki/Prince_Kiril_of_Bulgaria), [Nikola Petkov](https://en.wikipedia.org/wiki/Nikola_Petkov), [Traicho Kostov](https://en.wikipedia.org/wiki/Traicho_Kostov).
  Checked 5 December 2026: [Dimitar Peshev](https://en.wikipedia.org/wiki/Dimitar_Peshev), [Kimon Georgiev](https://en.wikipedia.org/wiki/Kimon_Georgiev), [Stefan I of Bulgaria](https://en.wikipedia.org/wiki/Stefan_I_of_Bulgaria).

### PIR · Free Territory of Pirin · DIVERGED
- **Borders:** Pirin Macedonia: Gorna Dzhumaya, Razlog, Bansko, Nevrokop, Sveti Vrach, Petrich,
  Melnik. The Kresna gorge divides it: the British zone of 1945 lay south of the gorge, and Gorna Dzhumaya,
  Razlog and Bansko to the north were added in 1947. It borders Bulgaria to the north and east, Yugoslavia
  to the west and Greece to the south. About 290,000 people.
- **Head of state:** none of its own. Sovereign authority rests with the Tripartite Commission (USSR,
  United Kingdom, USA).
- **Head of government:** *Gustaf Ekström (fictional)*, Swedish diplomat, Neutral Administrator since
  November 1947. A local Council has advisory powers only.
- **Ruling party:** none; no elections.
- **Ideology:** `liberal` / `social_liberalism` (the administration). Most inhabitants call themselves
  Bulgarians, a minority Macedonians, and many say "Macedonian Bulgarian" and mean different things.
- **Alliances:** none; demilitarised, gendarmerie only.
- **Conflicts:** IMRO (Mihailovist) bands strong around Petrich and Nevrokop; Yugoslav-backed
  Macedonian activists around Gorna Dzhumaya; an autonomist current. A gunfight on the Yugoslav line
  in October 1953 left seven dead. The Commission has not agreed on the plebiscite question, the
  electoral roll or who counts as a resident.
- **Later in 1954:** nothing fixed. The plebiscite is due no later than 14 March 1957.
- **Cause:** D-08 (creation), D-15 (the Yugoslav claim).
- **Sources:** `docs/lore/world.md`, `docs/lore/geography.md`.

### YUG · Federal People's Republic of Yugoslavia · DIVERGED
- **Borders:** as in our history: the 1947 frontier with Italy (Istria, Fiume, Zara and the islands
  Yugoslav), the Western Outlands since 1919, Vardar Macedonia. Zone B of the Free Territory of
  Trieste is under Yugoslav military administration.
- **Head of state:** Josip Broz Tito, President of the Republic since 14 January 1953 (one source
  gives 13 January).
- **Head of government:** Tito, also President of the Federal Executive Council.
- **Ruling party:** League of Communists of Yugoslavia.
- **Ideology:** `natcom` / `independent_socialism`.
- **Alliances:** Balkan Pact (28 February 1953). Western military and economic aid. Expelled from the
  Cominform on 28 June 1948. Accession protocol to the Rila Armistice (D-05).
- **Conflicts:** the Trieste dispute with Italy (settled by the London Memorandum, 5 October 1954).
  The claim to Pirin and incidents on the Pirin line (D-15).
- **Cause:** D-05 (accession protocol); D-15 (the Pirin claim; no Bulgarian–Yugoslav federation talks
  in 1947; the Tsaribrod rail corridor open to Bulgarian trade since 1948); D-03 (about 5,000
  Yugoslav dead fighting the Bulgarian Long Retreat of 1944).
- **Sources:** [President of Yugoslavia](https://en.wikipedia.org/wiki/President_of_Yugoslavia),
  [Encyclopedia.com: Tito](https://www.encyclopedia.com/people/history/yugoslavian-history-biographies/marshal-tito),
  [History Today](https://www.historytoday.com/archive/tito-elected-president-yugoslavia),
  [Free Territory of Trieste](https://en.wikipedia.org/wiki/Free_Territory_of_Trieste).

### GRE · Kingdom of Greece · DIVERGED
- **Borders:** as in our history, including the Dodecanese (from Italy, 1947). The Rhodope
  demilitarised zone lies on the Bulgarian side of the frontier; Commission observers watch it (D-09).
- **Head of state:** King Paul, King of the Hellenes since 1 April 1947.
- **Head of government:** Field Marshal Alexandros Papagos, Prime Minister since 19 November 1952
  (dies in office 4 October 1955).
- **Ruling party:** Greek Rally, 247 of 300 seats in the election of 16 November 1952.
- **Ideology:** `natcon` / `paternal_conservatism`.
- **Alliances:** NATO (since 18 February 1952). Balkan Pact. Accession protocol to the Rila
  Armistice (D-05).
- **Conflicts:** none; the civil war ended in 1949. No diplomatic relations with Bulgaria; contact runs
  through the Tripartite Commission. In our history relations were restored by a joint declaration on
  22 May 1954; here that is left to play (Q-04).
- **Cause:** D-03 (Greek and British troops fought Bulgaria in Thrace, the Struma valley and the
  Rhodopes in 1945; about 6,500 Greek soldiers died, and civilians on both sides were killed in
  reprisals); D-05 and D-09 (Greece acceded to the Armistice and got the demilitarised zone, not the
  border "rectification" Athens demanded); D-11 (Bulgarian arms reached the Greek Democratic Army in
  1948).
- **Sources:** [Britannica: Papagos](https://www.britannica.com/biography/Alexandros-Papagos),
  [1952 Greek election](https://en.wikipedia.org/wiki/1952_Greek_parliamentary_election),
  [NATO](https://www.nato.int/cps/en/natohq/news_84445.htm).
  Checked 5 December 2026: [Paul of Greece](https://en.wikipedia.org/wiki/Paul_of_Greece).
  Checked 5 December 2026: [1952 Greek legislative election](https://en.wikipedia.org/wiki/1952_Greek_legislative_election).

### TUR · Republic of Turkey · DIVERGED
- **Borders:** as in our history.
- **Head of state:** Celal Bayar, President (re-elected by the Assembly on 14 May 1954).
- **Head of government:** Adnan Menderes, Prime Minister.
- **Ruling party:** Democrat Party. In the election of 2 May 1954 it wins 503 of 541 seats.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** NATO (since 18 February 1952). Balkan Pact. Edirne Protocol with Bulgaria (D-12).
  Accession protocol to the Rila Armistice (D-05).
- **Conflicts:** none (Korean War veteran).
- **Cause:** D-03 (Soviet troops stood at Burgas from 1944 to 1947, which made the 1946 Straits crisis
  sharper than in our history); D-12 (the Edirne lifeline and Protocol); D-14 (Turkey never had to
  absorb the 154,000 Turks expelled from Bulgaria in 1950–51; that minority is still in Bulgaria, and
  Ankara watches how Sofia treats it).
- **Sources:** [1954 Turkish general election](https://en.wikipedia.org/wiki/1954_Turkish_general_election),
  [1954 Turkish presidential election](https://en.wikipedia.org/wiki/1954_Turkish_presidential_election),
  [Exodus of Turks from Bulgaria (1950–1951)](https://en.wikipedia.org/wiki/Exodus_of_Turks_from_Bulgaria_(1950%E2%80%931951)),
  [Akça (DergiPark)](https://dergipark.org.tr/en/download/article-file/408006).

### ROM · Romanian People's Republic · DIVERGED
- **Borders:** the Paris frontiers of 10 February 1947 (Northern Transylvania restored; Bessarabia and
  Northern Bukovina Soviet) **plus Southern Dobruja** on the 1913–1940 line: Bazargic (Dobrich), Balcic
  (Balchik), Silistra, Tutrakan, Kavarna (D-06). The region's Bulgarian majority stayed; there was no
  population exchange.
- **Head of state:** Petru Groza, President of the Presidium of the Great National Assembly since 12
  June 1952.
- **Head of government:** Gheorghe Gheorghiu-Dej, Chairman of the Council of Ministers since 2 June
  1952 and General Secretary of the Romanian Workers' Party (since 1944; the post is abolished on 19
  April 1954).
- **Ruling party:** Romanian Workers' Party.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon; Cominform; Soviet troops stationed (until 1958). Accession protocol to the
  Rila Armistice (D-05).
- **Conflicts:** none.
- **Later in 1954:** Gheorghe Apostol becomes First Secretary on 19 April; Gheorghiu-Dej stays Prime
  Minister.
- **Cause:** D-03 (Romania, on the Soviet side from 23 August 1944, fought in Dobruja and northern
  Bulgaria and lost about 7,000 dead); D-05 and D-06 (Article 3). See Q-01: Romania's real Paris
  treaty fixed its frontiers as of 1 January 1941, which excludes Southern Dobruja.
- **Sources:** [Petru Groza](https://en.wikipedia.org/wiki/Petru_Groza),
  [Gheorghe Gheorghiu-Dej](https://en.wikipedia.org/wiki/Gheorghe_Gheorghiu-Dej),
  [Gheorghe Apostol](https://en.wikipedia.org/wiki/Gheorghe_Apostol),
  [Treaty of Peace with Romania (Avalon)](https://avalon.law.yale.edu/20th_century/usmu012.asp),
  [FRUS 1946 IV](https://history.state.gov/historicaldocuments/frus1946v04/d3).
  Checked 5 December 2026: [Gheorghe Gheorghiu-Dej](https://en.wikipedia.org/wiki/Gheorghe_Gheorghiu-Dej), [Gheorghe Apostol](https://en.wikipedia.org/wiki/Gheorghe_Apostol).

### ALB · People's Republic of Albania · REAL
- **Borders:** the 1939 frontiers.
- **Head of state:** Haxhi Lleshi, Chairman of the Presidium of the People's Assembly since 1 August
  1953.
- **Head of government:** Enver Hoxha, Prime Minister and First Secretary of the Party of Labour.
- **Ruling party:** Party of Labour of Albania.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon (since February 1949); aligned with Moscow.
- **Conflicts:** none; hostile to Yugoslavia and Greece.
- **Later in 1954:** Mehmet Shehu becomes Prime Minister on 20 July; Hoxha keeps the party.
- **Sources:** [Haxhi Lleshi](https://en.wikipedia.org/wiki/Haxhi_Lleshi),
  [1954 in Albania](https://en.wikipedia.org/wiki/1954_in_Albania),
  [Britannica: Mehmet Shehu](https://www.britannica.com/biography/Mehmet-Shehu).

### 5.2 The great powers

### SOV · Union of Soviet Socialist Republics · DIVERGED
- **Borders:** as in our history (the Baltic states, eastern Poland, Bessarabia and Northern Bukovina,
  Carpathian Ruthenia, the Finnish cessions, northern East Prussia, Tuva, southern Sakhalin, the
  Kurils). Leased or held abroad: the Varna Naval District (D-07), Porkkala in Finland, Port Arthur in
  China.
- **Head of state:** Kliment Voroshilov, Chairman of the Presidium of the Supreme Soviet since
  15 March 1953.
- **Head of government:** Georgy Malenkov, Chairman of the Council of Ministers since 6 March 1953.
- **Ruling party:** Communist Party of the Soviet Union; Nikita Khrushchev First Secretary since
  September 1953 (plenum of 7 September, announced 12 September).
- **Ideology:** `marxist` / `thaw_leninism`.
- **Alliances:** Comecon; Cominform; Treaty of Friendship with China (14 February 1950); bilateral
  treaties with the satellites. Signatory of the Rila Armistice and member of the Tripartite
  Commission (D-05, D-08).
- **Conflicts:** none open.
- **Cause:** D-03 (about 46,000 Soviet dead in Bulgaria; officers speak of the "Balkan lesson"); D-07
  (the Varna lease; Euxinograd palace is the district's headquarters); D-10 (Supplement VII-M, uranium
  from Buhovo, expiring 14 March 1957); D-11 (Comecon without Bulgaria); D-13 (the banned Bulgarian
  Communist Party's leaders in Moscow under Chervenkov, with Kimon Georgiev); D-17 (Beria's file and
  Colonel Lomov).
- **Sources:** [Kliment Voroshilov](https://en.wikipedia.org/wiki/Kliment_Voroshilov),
  [Archontology: Voroshilov](https://archontology.org/nations/ussr/ussr_state2/voroshilov.php),
  [Malenkov's second government](https://en.wikipedia.org/wiki/Malenkov%27s_second_government),
  [Britannica: Khrushchev](https://www.britannica.com/biography/Nikita-Sergeyevich-Khrushchev/Leadership-of-the-Soviet-Union),
  [History.com, 12 September 1953](https://www.history.com/this-day-in-history/september-12/khrushchev-elected-soviet-leader).

### USA · United States of America · DIVERGED
- **Borders:** as in our history. Administers Okinawa and the Ryukyus.
- **Head of state and government:** Dwight D. Eisenhower, President since 20 January 1953; Vice
  President Richard Nixon.
- **Ruling party:** Republican Party; the 83rd Congress (1953–1955) has Republican majorities in both
  houses, narrow in the Senate.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** NATO (leader), ANZUS, the Rio Pact, the US–Japan Security Treaty, the treaty with
  South Korea. Signatory of the Rila Armistice and member of the Tripartite Commission (D-05, D-08).
- **Conflicts:** none open; supports France in Indochina with money and equipment.
- **Cause:** D-03 (American air power supported the 1945 Rhodope campaign; no American ground troops
  fought in Bulgaria); D-05 and D-10 (Washington endorsed Supplement VII-L by an exchange of letters);
  D-18 (the CIA's Bulgarian programme, Project THORN, funds newspapers, émigré radio and politicians).
- **Sources:** [Senate inaugural history](https://www.inaugural.senate.gov/42nd-inaugural-ceremonies),
  [Eisenhower Library](https://www.eisenhowerlibrary.gov/eisenhowers-presidential-years/inaugurations),
  [83rd Congress](https://en.wikipedia.org/wiki/83rd_United_States_Congress).

### ENG · United Kingdom of Great Britain and Northern Ireland · DIVERGED
- **Borders:** as in our history, with the colonial empire of 1954 (§5.12).
- **Head of state:** Queen Elizabeth II, reigning since 6 February 1952 (crowned 2 June 1953).
- **Head of government:** Sir Winston Churchill, Prime Minister of his third ministry since 26 October
  1951 (retires 5 April 1955). Anthony Eden is Foreign Secretary.
- **Ruling party:** Conservative Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** NATO. Signatory of the Rila Armistice and member of the Tripartite Commission (D-05,
  D-08).
- **Conflicts:** the Malayan Emergency; the Mau Mau uprising in Kenya.
- **Cause:** D-03 (about 9,000 British and Commonwealth dead in the 1945 Rhodope campaign, which has
  its own veterans' associations); D-10 (MI6 runs the HEATHER network under Supplement VII-L, handled
  by *Major Jocelyn Tarrant (fictional)*); D-16 (British Swiss-franc payments helped fill the Rila
  Fund).
- **Sources:** [Third Churchill ministry](https://en.wikipedia.org/wiki/Third_Churchill_ministry),
  [Hansard 1954](https://api.parliament.uk/historic-hansard/people/mr-winston-churchill/1954).
  Checked 5 December 2026: [Elizabeth II](https://en.wikipedia.org/wiki/Elizabeth_II).

### FRA · French Republic · REAL
- **Borders:** metropolitan France with the colonial empire of 1954 (§5.12). The Saar is a French
  protectorate (§5.13).
- **Head of state:** Vincent Auriol, President of the Republic. René Coty, elected on 23 December 1953
  at the 13th ballot, takes office on 16 January 1954.
- **Head of government:** Joseph Laniel, President of the Council since 28 June 1953.
- **Ruling party:** a centre-right coalition led by the Independents and Peasants (Laniel's party)
  *(coalition composition unverified)*.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** NATO.
- **Conflicts:** the First Indochina War. Algeria from 1 November 1954.
- **Later in 1954:** Pierre Mendès France becomes President of the Council on 18 June (sources give
  18 or 19 June).
- **On Bulgaria:** French buyers take Arsenal weapons, and Bulgarian guns reach both sides in Algeria
  from 1954 (D-16).
- **Sources:** [Élysée: Vincent Auriol](https://www.elysee.fr/en/vincent-auriol),
  [Élysée: René Coty](https://www.elysee.fr/en/rene-coty),
  [Joseph Laniel](https://en.wikipedia.org/wiki/Joseph_Laniel).

### PRC · People's Republic of China · REAL
- **Borders:** mainland China including Manchuria, Inner Mongolia, Xinjiang and Tibet. The Soviet
  Union keeps Port Arthur (until May 1955).
- **Head of state:** Mao Zedong, Chairman of the Central People's Government.
- **Head of government:** Zhou Enlai, Premier of the Government Administration Council.
- **Ruling party:** Communist Party of China.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Treaty of Friendship with the USSR (14 February 1950).
- **Conflicts:** the unended civil war with the Republic of China; supplies the Viet Minh.
- **Later in 1954:** the Constitution of 20 September makes Mao Chairman of the People's Republic and
  Zhou Premier of the State Council.
- **Sources:** [1954 Constitution of China](https://en.wikipedia.org/wiki/1954_Constitution_of_China),
  [1954 in China](https://en.wikipedia.org/wiki/1954_in_China).

### 5.3 Western Europe

### GER · Federal Republic of Germany · REAL
- **Borders:** the former British, American and French zones, without the Saar (§5.13). West Berlin
  is under the three Western powers.
- **Head of state:** Theodor Heuss, Federal President since 12 September 1949 (re-elected 17 July
  1954).
- **Head of government:** Konrad Adenauer, Chancellor; his second cabinet since 20 October 1953.
- **Ruling party:** CDU/CSU in coalition with the FDP, the German Party and the GB/BHE. Bundestag
  seats after the 1953 election: CDU/CSU 243, SPD 151, FDP 48, GB/BHE 27, DP 15, Centre 3.
- **Ideology:** `chrdem` / `conservative_chrdem`.
- **Alliances:** none yet; under the Occupation Statute. The Paris Agreements (23 October 1954) end
  the occupation; NATO membership follows on 9 May 1955.
- **Conflicts:** none.
- **On Bulgaria:** West Germany is again the main buyer of Bulgarian tobacco, a trade route that does
  not pass through Washington. Cause: D-11 (outside Comecon, Bulgaria sells its tobacco west, as it
  did before the war).
- **Sources:** [Second Adenauer cabinet](https://en.wikipedia.org/wiki/Second_Adenauer_cabinet),
  [bpb: 20 October 1953](https://www.bpb.de/themen/zeit-kulturgeschichte/deutschland-chronik/131310/20-oktober-1953/),
  [Bundestag: Federal Convention 1954](https://www.bundestag.de/dokumente/textarchiv/1954-07-17-bundesversammlung-650874),
  [1953 federal election](https://en.wikipedia.org/wiki/1953_West_German_federal_election).

### ITA · Italian Republic · REAL
- **Borders:** the Paris frontiers of 1947 (Istria, Fiume and Zara lost to Yugoslavia, the Dodecanese
  to Greece). Zone A of Trieste is under Allied Military Government (§5.13). Administers Somalia as a
  UN trust territory.
- **Head of state:** Luigi Einaudi, President of the Republic.
- **Head of government:** Giuseppe Pella, President of the Council since 17 August 1953, leading a
  Christian Democrat minority government. He resigns on 5 January 1954.
- **Ruling party:** Christian Democracy.
- **Ideology:** `chrdem` / `conservative_chrdem`.
- **Alliances:** NATO.
- **Conflicts:** the Trieste dispute with Yugoslavia.
- **Later in 1954:** Amintore Fanfani's first government (sworn in 19 January, defeated
  30 January); Mario Scelba's government of Christian Democrats, Social Democrats and Liberals from
  10 February. London Memorandum on Trieste, 5 October.
- **On Bulgaria:** Queen Giovanna is a princess of the House of Savoy. Italian Christian Democrats fund
  Bulgaria's Christian Democratic Union (a party that exists because the Armistice legalised parties,
  D-09).
- **Sources:** [Pella government](https://en.wikipedia.org/wiki/Pella_government),
  [FRUS 1952–54 VI, doc. 763](https://history.state.gov/historicaldocuments/frus1952-54v06p2/d763),
  [Scelba government](https://en.wikipedia.org/wiki/Scelba_government).

### AUS · Republic of Austria · REAL
- **Borders:** the 1937 frontiers. Occupied by the four powers in four zones until the State Treaty
  (15 May 1955).
- **Head of state:** Theodor Körner, Federal President (1951–1957).
- **Head of government:** Julius Raab, Federal Chancellor since 2 April 1953; Vice-Chancellor Adolf
  Schärf.
- **Ruling party:** grand coalition of the Austrian People's Party (ÖVP) and the Socialist Party (SPÖ).
- **Ideology:** `chrdem` / `conservative_chrdem`.
- **Alliances:** none; occupied.
- **Conflicts:** none.
- **On Bulgaria:** Western diplomats cite the Rila Armistice when they discuss Austrian neutrality,
  both as a warning and as a precedent (D-05).
- **Sources:** [Julius Raab](https://en.wikipedia.org/wiki/Julius_Raab),
  [Theodor Körner](https://en.wikipedia.org/wiki/Theodor_K%C3%B6rner_(Austrian_politician)),
  [Britannica: Second Republic](https://www.britannica.com/place/Austria/Second-Republic).

### SWI · Swiss Confederation · REAL
- **Borders:** as in our history.
- **Head of state:** the Federal Council collectively; Rodolphe Rubattel is President of the
  Confederation for 1954.
- **Head of government:** the Federal Council.
- **Ruling party:** the Federal Council: four Radicals (Free Democrats: Rubattel, Petitpierre, Kobelt,
  Streuli), two Catholic Conservatives (Etter, Escher) and one Farmers' Party member (Feldmann). The
  Social Democrats have had no seat since Max Weber resigned in December 1953.
- **Ideology:** `liberal` / `classical_liberalism`.
- **Alliances:** none; permanent neutrality.
- **Conflicts:** none.
- **On Bulgaria:** the Rila Fund (about CHF 40 million) sits at *Bank Haldimann & Cie (fictional)* in
  Zürich, and Swiss intermediaries handle Arsenal payments (D-16). These are private dealings; the
  Swiss state is not a party, so the entry stays REAL. Swiss relief reached the Redoubt through Turkey
  in 1946 (D-12).
- **Sources:** [Rodolphe Rubattel](https://en.wikipedia.org/wiki/Rodolphe_Rubattel).
  Checked 5 December 2026: [List of members of the Swiss Federal Council](https://en.wikipedia.org/wiki/List_of_members_of_the_Swiss_Federal_Council).

### BEL · Kingdom of Belgium · REAL
- **Borders:** as in our history; colonies: the Belgian Congo; trust territory: Ruanda-Urundi.
- **Head of state:** King Baudouin, since 17 July 1951 (his father Leopold III abdicated on 16 July).
- **Head of government:** Jean Van Houtte, Prime Minister since 15 January 1952.
- **Ruling party:** Christian Social Party (CVP–PSC).
- **Ideology:** `chrdem` / `christian_social`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Later in 1954:** Achille Van Acker (Socialist) forms a Socialist–Liberal government on 23 April
  after the election.
- **Sources:** [1954 in Belgium](https://en.wikipedia.org/wiki/1954_in_Belgium),
  [Jean Van Houtte](https://www.wikiwand.com/en/Jean_Van_Houtte),
  [Royalty accessions](https://royaltymonarchy.com/royfacts/accessions.html).
  Checked 5 December 2026: [Baudouin of Belgium](https://en.wikipedia.org/wiki/Baudouin_of_Belgium).

### HOL · Kingdom of the Netherlands · REAL
- **Borders:** as in our history; Suriname, the Netherlands Antilles and Netherlands New Guinea.
- **Head of state:** Queen Juliana, since 4 September 1948 (inaugurated 6 September).
- **Head of government:** Willem Drees (Labour Party), Prime Minister; second Drees cabinet since
  2 September 1952.
- **Ruling party:** Labour Party (PvdA) with the Catholic People's Party, the Anti-Revolutionary Party
  and the Christian Historical Union.
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Rijksoverheid: Drees II](https://www.rijksoverheid.nl/regering/over-de-regering/kabinetten-sinds-1945/kabinet-drees-ii),
  [Parlement.com: Drees III](https://www.parlement.com/id/vh8lnhronvwh),
  [Royalty accessions](https://royaltymonarchy.com/royfacts/accessions.html).
  Checked 5 December 2026: [Juliana of the Netherlands](https://en.wikipedia.org/wiki/Juliana_of_the_Netherlands).

### LUX · Grand Duchy of Luxembourg · REAL
- **Borders:** as in our history.
- **Head of state:** Grand Duchess Charlotte, since 14 January 1919.
- **Head of government:** Joseph Bech, Prime Minister since 29 December 1953, after Pierre Dupong died
  on 23 December.
- **Ruling party:** Christian Social People's Party (CSV) in coalition with the Socialist Workers'
  Party (LSAP).
- **Ideology:** `chrdem` / `christian_social`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Bech–Bodson Government](https://en.wikipedia.org/wiki/Bech-Bodson_Government),
  [Government bulletin, December 1953](https://sip.gouvernement.lu/dam-assets/publications/bulletin/1953/BID_1953_12/BID_1953_12.pdf).

### DEN · Kingdom of Denmark · REAL
- **Borders:** as in our history, with the Faroe Islands and Greenland.
- **Head of state:** King Frederik IX, since 20 April 1947.
- **Head of government:** Hans Hedtoft, Prime Minister since 30 September 1953 (dies 29 January 1955).
- **Ruling party:** Social Democrats.
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Britannica: Hans Hedtoft](https://www.britannica.com/biography/Hans-Hedtoft),
  [Lex.dk: governments 1953–1968](https://lex.dk/Danske_regeringer_1953-1968),
  [Frederik IX](https://en.wikipedia.org/wiki/Frederik_IX).

### NOR · Kingdom of Norway · REAL
- **Borders:** as in our history, with Svalbard.
- **Head of state:** King Haakon VII, since 1905.
- **Head of government:** Oscar Torp, Prime Minister from 19 November 1951 to 22 January 1955.
- **Ruling party:** Labour Party.
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Government of Norway: Oscar Torp](https://www.regjeringen.no/en/the-government/previous-governments/ministries-and-offices/offices/prime-minister-since-1814/oscar-fredrik-torp/id463390/).

### SWE · Kingdom of Sweden · REAL
- **Borders:** as in our history.
- **Head of state:** King Gustaf VI Adolf, since 29 October 1950.
- **Head of government:** Tage Erlander, Prime Minister.
- **Ruling party:** Social Democrats in coalition with the Farmers' League (1951–1957).
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** none; neutral.
- **Conflicts:** none.
- **On Bulgaria:** at the Tripartite Commission's request a Swedish diplomat, *Gustaf Ekström
  (fictional)*, has served as Neutral Administrator of Pirin since November 1947 (D-08). He is on
  leave from the Swedish foreign service and answers to the Commission. Stockholm can end his leave,
  and so recall him, but cannot instruct him.
- **Sources:** [Riksdagen: governments](https://riksdagen.se/en/how-the-riksdag-works/democracy/forming-a-government/previous-formations-of-government-and-prime-ministers),
  [Tage Erlander](https://en.wikipedia.org/wiki/Tage_Erlander),
  [Gustaf VI Adolf](https://en.wikipedia.org/wiki/Gustaf_VI_Adolf).

### FIN · Republic of Finland · REAL
- **Borders:** the 1947 frontiers, after the cessions of 1940 and 1944. Porkkala is leased to the USSR
  (until January 1956).
- **Head of state:** J. K. Paasikivi, President.
- **Head of government:** Sakari Tuomioja, Prime Minister of a caretaker government from 17 November
  1953 to 5 May 1954. (Not Urho Kekkonen, whose government had fallen.)
- **Ruling party:** none; a caretaker cabinet.
- **Ideology:** `liberal` / `conservative_liberalism` (Paasikivi).
- **Alliances:** none; the Treaty of Friendship, Cooperation and Mutual Assistance with the USSR,
  signed 6 April 1948.
- **Conflicts:** none.
- **Later in 1954:** Ralf Törngren's government from 5 May *(later changes unverified)*.
- **Sources:** [Finnish Government: Tuomioja](https://valtioneuvosto.fi/en/governments-and-ministers/governments/-/gov/tuomioja),
  [Tuomioja cabinet](https://en.wikipedia.org/wiki/Tuomioja_cabinet).
  Checked 5 December 2026: [Finno-Soviet Treaty of 1948](https://en.wikipedia.org/wiki/Finno-Soviet_Treaty_of_1948).

### ICE · Republic of Iceland · REAL
- **Borders:** as in our history.
- **Head of state:** Ásgeir Ásgeirsson, President.
- **Head of government:** Ólafur Thors, Prime Minister since 11 September 1953.
- **Ruling party:** Independence Party, in coalition with the Progressive Party *(partner unverified)*.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Britannica: Ólafur Thors](https://www.britannica.com/biography/Olafur-Thors).
  Checked 5 December 2026: [Ólafur Thors](https://en.wikipedia.org/wiki/%C3%93lafur_Thors).

### IRE · Ireland · REAL
- **Borders:** as in our history.
- **Head of state:** Seán T. O'Kelly, President.
- **Head of government:** Éamon de Valera, Taoiseach since 13 June 1951.
- **Ruling party:** Fianna Fáil (single-party government).
- **Ideology:** `liberal` / `liberal_republicanism`.
- **Alliances:** none; neutral, outside NATO.
- **Conflicts:** none.
- **Later in 1954:** John A. Costello's inter-party government (Fine Gael, Labour, Clann na Talmhan)
  from 2 June.
- **Sources:** [Government of the 14th Dáil](https://en.wikipedia.org/wiki/Government_of_the_14th_D%C3%A1il),
  [Oireachtas, 2 June 1954](https://www.oireachtas.ie/en/debates/debate/dail/1954-06-02/4),
  [Gov.ie: former Taoisigh](https://www.gov.ie/en/publication/9feb2a-former-taoisigh).

### SPR · Spanish State · REAL
- **Borders:** as in our history; Spanish Morocco (protectorate), Ifni, Spanish Sahara and Spanish
  Guinea.
- **Head of state:** Francisco Franco, Head of State.
- **Head of government:** Franco, also President of the Government (since 30 January 1938).
- **Ruling party:** the National Movement, the only legal party *(unverified)*.
- **Ideology:** `natcon` / `authoritarian_nationalism`.
- **Alliances:** the Pacts of Madrid with the United States, three executive agreements signed on 23
  September 1953;
  outside NATO.
- **Conflicts:** none.
- **Sources:** [Britannica: Franco](https://www.britannica.com/biography/Francisco-Franco),
  [Archontology: Franco](https://archontology.org/nations/spain/spain_1936s/franco.php).
  Checked 5 December 2026: [Pact of Madrid](https://en.wikipedia.org/wiki/Pact_of_Madrid).

### POR · Portuguese Republic · REAL
- **Borders:** as in our history; Angola, Mozambique, Portuguese Guinea, Cape Verde, São Tomé and
  Príncipe, Portuguese India (Goa, Daman, Diu), Macau and Timor.
- **Head of state:** Francisco Craveiro Lopes, President (1951–1958).
- **Head of government:** António de Oliveira Salazar, President of the Council since 5 July 1932.
- **Ruling party:** National Union.
- **Ideology:** `natcon` / `paternal_conservatism`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Francisco Craveiro Lopes](https://en.wikipedia.org/wiki/Francisco_Craveiro_Lopes).

### 5.4 The Soviet bloc

### DDR · German Democratic Republic · REAL
- **Borders:** the former Soviet zone, with East Berlin; the Oder–Neisse line to Poland.
- **Head of state:** Wilhelm Pieck, President (re-elected October 1953).
- **Head of government:** Otto Grotewohl, Minister-President.
- **Ruling party:** Socialist Unity Party (SED), led by Walter Ulbricht, First Secretary of the
  Central Committee. He was elected General Secretary on 25 July 1950; the office was renamed First
  Secretary in 1953, after the June uprising. (One German source found by search dates the renaming
  to the IV Party Congress in 1954; see §6.)
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon (since September 1950); Soviet troops stationed.
- **Conflicts:** none; the uprising of 17 June 1953 was crushed.
- **Later in 1954:** the USSR declares the GDR sovereign on 25 March.
- **Sources:** [Wilhelm Pieck](https://en.wikipedia.org/wiki/Wilhelm_Pieck),
  [Walter Ulbricht](https://en.wikipedia.org/wiki/Walter_Ulbricht),
  [bpb: building a socialist state](https://www.bpb.de/izpb/10128/aufbau-eines-sozialistischen-staates?p=2),
  [bpb: 1949–1961](https://www.bpb.de/izpb/48519/der-ausbau-des-neuen-systems-1949-bis-1961).

### POL · Polish People's Republic · REAL
- **Borders:** the post-war frontiers: the Oder–Neisse line in the west; the eastern lands Soviet.
- **Head of state:** Aleksander Zawadzki, Chairman of the Council of State since 20 November 1952.
- **Head of government:** Bolesław Bierut, Chairman of the Council of Ministers since 21 November 1952
  (until 18 March 1954), and leader of the Polish United Workers' Party since 22 December 1948. His
  party title is given as Chairman of the Central Committee in most accounts and as General Secretary
  in English Wikipedia's summary; it becomes First Secretary in March 1954.
- **Ruling party:** Polish United Workers' Party.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon; Cominform; Soviet troops stationed.
- **Conflicts:** none.
- **Later in 1954:** Józef Cyrankiewicz becomes Prime Minister on 18 March; Bierut keeps the party.
- **Sources:** [Aleksander Zawadzki](https://en.wikipedia.org/wiki/Aleksander_Zawadzki),
  [Bolesław Bierut](https://en.wikipedia.org/wiki/Boles%C5%82aw_Bierut),
  [Józef Cyrankiewicz](https://en.wikipedia.org/wiki/J%C3%B3zef_Cyrankiewicz).
  Checked 5 December 2026: [Bolesław Bierut](https://en.wikipedia.org/wiki/Boles%C5%82aw_Bierut).

### CZE · Czechoslovak Republic · REAL
- **Borders:** the pre-Munich frontiers without Carpathian Ruthenia (Soviet), plus the three villages
  near Bratislava ceded by Hungary in 1947.
- **Head of state:** Antonín Zápotocký, President since 21 March 1953.
- **Head of government:** Viliam Široký, Prime Minister since 21 March 1953.
- **Ruling party:** Communist Party of Czechoslovakia; Antonín Novotný First Secretary since
  September 1953.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon; Cominform.
- **Conflicts:** none.
- **Sources:** [Prague Castle: Antonín Novotný](https://www.hrad.cz/en/president-of-the-cr/former-presidents/antonin-novotny),
  [Antonín Zápotocký](https://en.wikipedia.org/wiki/Anton%C3%ADn_Z%C3%A1potock%C3%BD),
  [Viliam Široký](https://en.wikipedia.org/wiki/Viliam_%C5%A0irok%C3%BD).

### HUN · Hungarian People's Republic · REAL
- **Borders:** the Trianon frontiers less the three villages ceded to Czechoslovakia in 1947.
- **Head of state:** István Dobi, Chairman of the Presidential Council since 14 August 1952.
- **Head of government:** Imre Nagy, Chairman of the Council of Ministers since 4 July 1953.
- **Ruling party:** Hungarian Working People's Party; Mátyás Rákosi First Secretary.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** Comecon; Cominform; Soviet troops stationed.
- **Conflicts:** none.
- **Sources:** [István Dobi](https://en.wikipedia.org/wiki/Istv%C3%A1n_Dobi),
  [Imre Nagy](https://en.wikipedia.org/wiki/Imre_Nagy).

### 5.5 The Middle East and North Africa

### ISR · State of Israel · REAL
- **Borders:** the 1949 armistice lines.
- **Head of state:** Yitzhak Ben-Zvi, President.
- **Head of government:** Moshe Sharett, **acting** Prime Minister since 7 December 1953. David
  Ben-Gurion resigned on 6 or 7 December 1953 and moved to the Negev kibbutz of Sde Boker. Sharett
  becomes Prime Minister in full on 26 January 1954.
- **Ruling party:** Mapai, in coalition with the General Zionists, Mizrachi and Hapoel HaMizrachi.
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** none.
- **Conflicts:** armistice regimes with Egypt, Jordan, Lebanon and Syria; no peace treaties.
- **On Bulgaria:** see Q-02 (the emigration of Bulgaria's Jews in 1948–49).
- **Sources:** [Fourth government of Israel](https://en.wikipedia.org/wiki/Fourth_government_of_Israel),
  [JTA, December 1953](https://www.jta.org/archive/ben-gurion-submits-resignation-today-cabinet-grants-him-vacation),
  [IsraelEd: 26 January 1954](https://israeled.org/timeline/moshe-sharett-becomes-prime-minister-of-israel).

### EGY · Republic of Egypt · REAL
- **Borders:** Egypt, with the Gaza Strip under Egyptian administration. Sudan is an Anglo-Egyptian
  condominium (§5.13). British forces hold the Suez Canal Zone.
- **Head of state:** Mohamed Naguib, President (the republic was proclaimed 18 June 1953) and chairman
  of the Revolutionary Command Council.
- **Head of government:** Naguib, also Prime Minister since 7 September 1952. Gamal Abdel Nasser is
  Deputy Prime Minister and Minister of the Interior (since 18 June 1953) and vice-chairman of the
  council.
- **Ruling party:** none; rule by the Revolutionary Command Council *(the status of the old parties
  unverified)*.
- **Ideology:** `junta` / `caretaker_junta`.
- **Alliances:** Arab League.
- **Conflicts:** armistice with Israel; the dispute with Britain over the Canal Zone.
- **Later in 1954:** the crisis of 25–27 February (Nasser briefly Prime Minister, Naguib restored);
  Nasser Prime Minister from 18 April; Naguib removed from the presidency on 14 November.
- **Sources:** [First Naguib Cabinet](https://en.wikipedia.org/wiki/First_Naguib_Cabinet),
  [Revolutionary Command Council](https://en.wikipedia.org/wiki/Egyptian_Revolutionary_Command_Council),
  [FRUS 1952–54 IX, doc. 1191](https://history.state.gov/historicaldocuments/frus1952-54v09p2/d1191).

### PER · Imperial State of Iran · REAL
- **Borders:** as in our history.
- **Head of state:** Mohammad Reza Pahlavi, Shah.
- **Head of government:** General Fazlollah Zahedi, Prime Minister since 19 August 1953, after the
  coup against Mohammad Mosaddegh.
- **Ruling party:** none; a royal government.
- **Ideology:** `royalist` / `partyless_regime`.
- **Alliances:** none yet (the Baghdad Pact comes in 1955).
- **Conflicts:** none open.
- **Sources:** [Britannica: Fazlollah Zahedi](https://www.britannica.com/biography/Fazlollah-Zahedi),
  [Fazlollah Zahedi](https://en.wikipedia.org/wiki/Fazlollah_Zahedi).

### IRQ · Kingdom of Iraq · REAL
- **Borders:** as in our history.
- **Head of state:** King Faisal II.
- **Head of government:** Muhammad Fadhel al-Jamali, Prime Minister since 17 September 1953.
- **Ruling party:** no single party; a royal cabinet *(party alignments unverified)*.
- **Ideology:** `constitutionalist` / `conservative_monarchism`.
- **Alliances:** Arab League.
- **Conflicts:** none.
- **Later in 1954:** Arshad al-Umari succeeds al-Jamali on 29 April.
- **Sources:** [Muhammad Fadhel al-Jamali](https://en.wikipedia.org/wiki/Muhammad_Fadhel_al-Jamali),
  [List of prime ministers of Iraq](https://en.wikipedia.org/wiki/List_of_prime_ministers_of_Iraq).

### SYR · Syrian Republic · REAL
- **Borders:** as in our history.
- **Head of state:** Adib Shishakli, President (military ruler since his coup of 1951, president from
  1953).
- **Head of government:** Shishakli.
- **Ruling party:** Arab Liberation Movement, Shishakli's party.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Arab League.
- **Conflicts:** armistice with Israel.
- **Later in 1954:** Shishakli is overthrown on 25 February (sources give 23–26 February); Hashim
  al-Atassi returns as President on 28 February.
- **Sources:** [1954 Syrian coup](https://en.wikipedia.org/wiki/1954_Syrian_coup_d%27%C3%A9tat),
  [CIA, 25 February 1954](https://www.cia.gov/readingroom/document/cia-rdp80r01443r000200160002-2),
  [Arab Liberation Movement](https://en.wikipedia.org/wiki/Arab_Liberation_Movement).

### LEB · Lebanese Republic · REAL
- **Borders:** as in our history.
- **Head of state:** Camille Chamoun, President.
- **Head of government:** Abdallah El-Yafi, Prime Minister since 16 August 1953 (until 16 September
  1954, then Sami Solh).
- **Ruling party:** none; confessional cabinets.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** Arab League.
- **Conflicts:** armistice with Israel.
- **On Bulgaria:** Lebanese intermediaries handle part of the Arsenal's trade (D-16); private dealings,
  so the entry stays REAL.
- **Sources:** [List of prime ministers of Lebanon](https://en.wikipedia.org/wiki/List_of_prime_ministers_of_Lebanon),
  [Abdallah El-Yafi](https://en.wikipedia.org/wiki/Abdallah_El-Yafi).

### JOR · Hashemite Kingdom of Jordan · REAL
- **Borders:** the East Bank with the West Bank and East Jerusalem.
- **Head of state:** King Hussein, since 11 August 1952 (crowned 2 May 1953).
- **Head of government:** Fawzi al-Mulki, Prime Minister since 5 May 1953.
- **Ruling party:** none; royal cabinets.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** Arab League.
- **Conflicts:** armistice with Israel.
- **Later in 1954:** Tawfiq Abu al-Huda becomes Prime Minister on 4 May.
- **Sources:** [FRUS 1952–54 IX, list of persons](https://history.state.gov/historicaldocuments/frus1952-54v09p1/persons).
  Checked 5 December 2026: [Hussein of Jordan](https://en.wikipedia.org/wiki/Hussein_of_Jordan).

### SAU · Kingdom of Saudi Arabia · REAL
- **Borders:** as in our history.
- **Head of state:** King Saud, since 9 November 1953.
- **Head of government:** the King. A Council of Ministers was created by decree on 9 October 1953; it
  first meets on 7 March 1954. Crown Prince Faisal is Foreign Minister and becomes Prime Minister on
  16 August 1954.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** Arab League.
- **Conflicts:** none open.
- **Sources:** [Prime Minister of Saudi Arabia](https://en.wikipedia.org/wiki/Prime_Minister_of_Saudi_Arabia),
  [Britannica: Saud](https://www.britannica.com/biography/Saud),
  [Saudipedia: Council of Ministers](https://saudipedia.com/en/saudi-arabia%22s-council-of-ministers).

### YEM · Mutawakkilite Kingdom of Yemen · REAL
- **Borders:** as in our history; Aden and its protectorates are British.
- **Head of state:** Imam Ahmad bin Yahya, King-Imam since 1948.
- **Head of government:** the Imam.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** Arab League.
- **Conflicts:** none open.
- **Sources:** [Kingdom of Yemen](https://en.wikipedia.org/wiki/Kingdom_of_Yemen).

### OMA · Sultanate of Muscat and Oman · REAL
- **Borders:** as in our history.
- **Head of state:** Sultan Said bin Taimur, since 10 February 1932, when his father Taimur bin
  Feisal abdicated.
- **Head of government:** the Sultan.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** treaty relations with Britain *(unverified)*.
- **Conflicts:** none open.
- **Sources:** [Cambridge, *A History of Modern Oman*: "Sultanate as nation, 1932–1959"](https://cambridge.org/core/books/abs/history-of-modern-oman/sultanate-as-nation-19321959/9C17A20B10BB74D2AFD6B9D268CADD33),
  [Qatar Digital Library: the abdication of Taimur bin Faisal and accession of Said bin Taimur](https://www.qdl.qa/en/archive/81055/vdc_100023513985.0x000002),
  [Said bin Taimur](https://en.wikipedia.org/wiki/Said_bin_Taimur).

### AFG · Kingdom of Afghanistan · REAL
- **Borders:** as in our history.
- **Head of state:** King Mohammad Zahir Shah.
- **Head of government:** Mohammad Daoud Khan, Prime Minister since 7 September 1953, the King's
  cousin and brother-in-law.
- **Ruling party:** none.
- **Ideology:** `royalist` / `partyless_regime`.
- **Alliances:** none.
- **Conflicts:** none open.
- **Sources:** [Mohammad Daoud Khan](https://en.wikipedia.org/wiki/Mohammad_Daoud_Khan),
  [Country Studies: Daoud as Prime Minister](https://countrystudies.us/afghanistan/26.htm).

### LBA · United Kingdom of Libya · REAL
- **Borders:** Tripolitania, Cyrenaica and Fezzan.
- **Head of state:** King Idris.
- **Head of government:** Mahmud al-Muntasir, Prime Minister.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** Arab League *(accession date not confirmed)*.
- **Conflicts:** none.
- **Later in 1954:** al-Muntasir resigns on 15 February; Muhammad Sakizli is Prime Minister from 18 or
  19 February to 11 April; Mustafa Ben Halim from 12 April.
- **Sources:** [1954 in Libya](https://en.wikipedia.org/wiki/1954_in_Libya),
  [University of Central Arkansas: Libya](https://uca.edu/politicalscience/dadm-project/middle-eastnorth-africapersian-gulf-region/libya-1951-present).

### 5.6 Africa

### ETH · Ethiopian Empire · REAL
- **Borders:** Ethiopia, with Eritrea federated under the Ethiopian Crown since 11 September 1952
  (UN General Assembly resolution 390 A (V), 2 December 1950).
- **Head of state:** Emperor Haile Selassie, reigning since 2 April 1930 (in exile 1936–1941, restored
  in Addis Ababa on 5 May 1941).
- **Head of government:** Ras Bitwoded Makonnen Endalkachew, Prime Minister since 14 May 1942.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** none.
- **Conflicts:** none.
- **Sources:** [Federation of Ethiopia and Eritrea](https://en.wikipedia.org/wiki/Federation_of_Ethiopia_and_Eritrea),
  [Britannica: Eritrea](https://www.britannica.com/place/Eritrea/Federation-with-Ethiopia).
  Checked 5 December 2026: [Haile Selassie](https://en.wikipedia.org/wiki/Haile_Selassie), [worldstatesmen: Ethiopia](https://www.worldstatesmen.org/Ethiopia.html).

### LIB · Republic of Liberia · REAL
- **Borders:** as in our history.
- **Head of state and government:** William Tubman, President since 3 January 1944; re-elected
  unopposed in 1951.
- **Ruling party:** True Whig Party.
- **Ideology:** `natcon` / `paternal_conservatism`.
- **Alliances:** none.
- **Conflicts:** none.
- **Sources:** [1951 Liberian election](https://en.wikipedia.org/wiki/1951_Liberian_general_election),
  [Britannica: Tubman](https://www.britannica.com/biography/William-V-S-Tubman).

### SAF · Union of South Africa · REAL
- **Borders:** as in our history; administers South West Africa.
- **Head of state:** Queen Elizabeth II, represented by the Governor-General, Ernest George Jansen
  (since 1 January 1951).
- **Head of government:** D. F. Malan, Prime Minister since 1948.
- **Ruling party:** National Party.
- **Ideology:** `natcon` / `authoritarian_nationalism`.
- **Alliances:** none.
- **Conflicts:** none.
- **Later in 1954:** J. G. Strijdom succeeds Malan on 30 November (Britannica: 3 December).
- **Sources:** [Second cabinet of D. F. Malan](https://en.wikipedia.org/wiki/Second_cabinet_of_D._F._Malan),
  [SAHO: Malan retires](https://sahistory.org.za/dated-event/df-malan-retires-prime-minister),
  [Britannica: Strijdom](https://www.britannica.com/biography/Johannes-Gerhardus-Strijdom).
  Checked 5 December 2026: [worldstatesmen: South Africa](https://www.worldstatesmen.org/South_Africa.html).

### 5.7 South Asia

### RAJ · Republic of India · REAL
- **Borders:** India with its part of Kashmir behind the 1949 ceasefire line. French Pondicherry
  (until November 1954) and Portuguese Goa remain foreign enclaves.
- **Head of state:** Rajendra Prasad, President.
- **Head of government:** Jawaharlal Nehru, Prime Minister.
- **Ruling party:** Indian National Congress.
- **Ideology:** `socdem` / `democratic_socialism`.
- **Alliances:** none; non-aligned.
- **Conflicts:** the Kashmir dispute with Pakistan (ceasefire).
- **Sources:** [Lok Sabha: President's address, 15 February 1954](https://eparlib.sansad.in/bitstream/123456789/4025/1/prasad_15_02_1954.pdf).

### PAK · Dominion of Pakistan · REAL
- **Borders:** West and East Pakistan, with its part of Kashmir.
- **Head of state:** Queen Elizabeth II, represented by Governor-General Ghulam Muhammad.
- **Head of government:** Mohammad Ali Bogra, Prime Minister since 17 April 1953.
- **Ruling party:** Muslim League.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** none on 1 January 1954.
- **Conflicts:** the Kashmir dispute with India (ceasefire).
- **Later in 1954:** Bogra forms a new cabinet on 24 October.
- **Sources:** [Mohammad Ali Bogra](https://en.wikipedia.org/wiki/Mohammad_Ali_Bogra),
  [1954 in Pakistan](https://en.wikipedia.org/wiki/1954_in_Pakistan).

### SRL · Dominion of Ceylon · REAL
- **Borders:** as in our history.
- **Head of state:** Queen Elizabeth II, represented by the Governor-General, Lord Soulbury (since 6
  July 1949; succeeded by Sir Oliver Goonetilleke on 17 July 1954).
- **Head of government:** Sir John Kotelawala, Prime Minister since 12 October 1953.
- **Ruling party:** United National Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** none.
- **Conflicts:** none.
- **Sources:** [Kotelawala cabinet](https://en.wikipedia.org/wiki/Kotelawala_cabinet).
  Checked 5 December 2026: [worldstatesmen: Sri Lanka](https://www.worldstatesmen.org/Sri_Lanka.html).

### BRM · Union of Burma · REAL
- **Borders:** as in our history.
- **Head of state:** Ba U, President from 16 March 1952 to 13 March 1957.
- **Head of government:** U Nu, Prime Minister.
- **Ruling party:** Anti-Fascist People's Freedom League.
- **Ideology:** `socdem` / `democratic_socialism`.
- **Alliances:** none; neutral.
- **Conflicts:** internal insurgencies since 1948 *(details unverified)*.
- **Sources:** [Heads of state of Myanmar](https://en.wikipedia.org/wiki/List_of_heads_of_state_of_Myanmar_since_1948),
  [The Irrawaddy](https://www.irrawaddy.com/specials/on-this-day/post-independent-myanmars-second-president-takes-oath-office.html),
  [FRUS 1952–54 XVI, doc. 383](https://history.state.gov/historicaldocuments/frus1952-54v16/d383).

### NEP · Kingdom of Nepal · REAL
- **Borders:** as in our history.
- **Head of state:** King Tribhuvan.
- **Head of government:** Matrika Prasad Koirala, Prime Minister (second term) since 15 June 1953.
- **Ruling party:** Koirala's government. Koirala had left the Nepali Congress after a split with his
  half-brother B. P. Koirala *(the name of his own party unverified)*.
- **Ideology:** `constitutionalist` / `conservative_monarchism`.
- **Alliances:** none.
- **Conflicts:** none.
- **Sources:** [Second Matrika Prasad Koirala cabinet](https://en.wikipedia.org/wiki/Second_Matrika_Prasad_Koirala_cabinet),
  [List of prime ministers of Nepal](https://en.wikipedia.org/wiki/List_of_prime_ministers_of_Nepal).
  Checked 5 December 2026: [Matrika Prasad Koirala](https://en.wikipedia.org/wiki/Matrika_Prasad_Koirala).

### BHU · Kingdom of Bhutan · REAL
- **Borders:** as in our history.
- **Head of state and government:** King Jigme Dorji Wangchuck, the third Druk Gyalpo, since his
  father's death on 30 March 1952 (one source gives 24 March); crowned at Punakha Dzong on 27 October
  1952.
- **Ruling party:** none.
- **Ideology:** `royalist` / `paternal_monarchy`.
- **Alliances:** foreign relations guided by India *(unverified)*.
- **Conflicts:** none.
- **Sources:** [Britannica: Jigme Dorji Wangchuk](https://www.britannica.com/biography/Jigme-Dorji-Wangchuk),
  [Jigme Dorji Wangchuck](https://en.wikipedia.org/wiki/Jigme_Dorji_Wangchuck),
  [*Time*, 1952: the coronation](https://time.com/archive/6619525/bhutan-twos-a-coronation-crowd).
  Checked 5 December 2026: [worldstatesmen: Bhutan](https://www.worldstatesmen.org/Bhutan.html).

### 5.8 East and South-East Asia

### JAP · Japan · REAL
- **Borders:** the home islands. Okinawa and the Ryukyus are under US administration.
- **Head of state:** Emperor Hirohito, reigning since 25 December 1926.
- **Head of government:** Shigeru Yoshida, Prime Minister; fifth Yoshida cabinet since 21 May 1953.
- **Ruling party:** Liberal Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** US–Japan Security Treaty (1951).
- **Conflicts:** none.
- **Later in 1954:** the Japan Democratic Party splits from the Liberals in November; Ichirō Hatoyama
  replaces Yoshida on 10 December (the cabinet resigned on 7 December).
- **Sources:** [Fifth Yoshida cabinet](https://en.wikipedia.org/wiki/Fifth_Yoshida_cabinet),
  [Britannica: Yoshida](https://www.britannica.com/biography/Yoshida-Shigeru).
  Checked 5 December 2026: [Hirohito](https://en.wikipedia.org/wiki/Hirohito).

### CHI · Republic of China · REAL
- **Borders:** Taiwan, the Pescadores, Kinmen, Matsu and other offshore islands.
- **Head of state:** Chiang Kai-shek, President (re-elected by the National Assembly in Taipei on
  22 March 1954).
- **Head of government:** Chen Cheng, Premier since 7 March 1950.
- **Ruling party:** Kuomintang.
- **Ideology:** `natcon` / `authoritarian_nationalism`.
- **Alliances:** no treaty with the USA yet (December 1954).
- **Conflicts:** the unended civil war with the People's Republic.
- **Later in 1954:** Chen Cheng becomes Vice President on 20 May; O. K. Yui (Yu Hung-chun) Premier
  from 7 June.
- **Sources:** [Chen Cheng](https://en.wikipedia.org/wiki/Chen_Cheng),
  [Yu Hung-chun](https://en.wikipedia.org/wiki/Yu_Hung-chun),
  [1954 presidential election](https://en.wikipedia.org/wiki/1954_Taiwanese_presidential_election).

### KOR · Republic of Korea · REAL
- **Borders:** south of the armistice line of 27 July 1953.
- **Head of state:** Syngman Rhee, President.
- **Head of government:** Paik Too-chin, Prime Minister (confirmed by the National Assembly on
  24 April 1953; serves until June 1954).
- **Ruling party:** Liberal Party, founded by Rhee's supporters on 17 December 1951.
- **Ideology:** `natcon` / `authoritarian_nationalism`.
- **Alliances:** the Mutual Defense Treaty with the USA, signed in October 1953.
- **Conflicts:** armistice with North Korea and China; no peace.
- **Sources:** [Paik Too-chin](https://en.wikipedia.org/wiki/Paik_Too-chin).
  Checked 5 December 2026: [Liberal Party (South Korea)](https://en.wikipedia.org/wiki/Liberal_Party_(South_Korea)).

### NKR · Democratic People's Republic of Korea · REAL
- **Borders:** north of the armistice line.
- **Head of state:** Kim Tu-bong, Chairman of the Presidium of the Supreme People's Assembly
  (1948–1957).
- **Head of government:** Kim Il-sung, Premier since 9 September 1948.
- **Ruling party:** Workers' Party of Korea, chaired by Kim Il-sung.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** aligned with the USSR and China.
- **Conflicts:** armistice with South Korea and the UN Command; no peace.
- **Sources:** [1st Cabinet of North Korea](https://en.wikipedia.org/wiki/1st_Cabinet_of_North_Korea),
  [Kim Tu-bong](https://en.wikipedia.org/wiki/Kim_Tu-bong),
  [Wilson Center: Kim Du-bong](https://digitalarchive.wilsoncenter.org/resource/modern-korean-history-portal/kim-du-bong).

### MON · Mongolian People's Republic · REAL
- **Borders:** as in our history.
- **Head of state:** Sükhbaataryn Yanjmaa, acting Chairman of the Presidium of the Great People's
  Khural since 23 September 1953, after Gonchigiin Bumtsend's death.
- **Head of government:** Yumjaagiin Tsedenbal, Chairman of the Council of Ministers since 1952 and
  party leader.
- **Ruling party:** Mongolian People's Revolutionary Party.
- **Ideology:** `marxist` / `stalinism`.
- **Alliances:** aligned with the USSR.
- **Conflicts:** none.
- **Later in 1954:** Jamsrangiin Sambuu becomes head of state on 7 July.
- **Sources:** [Gonchigiin Bumtsend](https://en.wikipedia.org/wiki/Gonchigiin_Bumtsend),
  [Sükhbaataryn Yanjmaa](https://en.wikipedia.org/wiki/S%C3%BCkhbaataryn_Yanjmaa),
  [Jamsrangiin Sambuu](https://en.wikipedia.org/wiki/Jamsrangiin_Sambuu),
  [GlobalSecurity: Tsedenbal](https://www.globalsecurity.org/military/world/mongolia/history-6-7.htm).

### SIA · Kingdom of Thailand · REAL
- **Borders:** as in our history.
- **Head of state:** King Bhumibol Adulyadej, reigning since 9 June 1946 (crowned 5 May 1950).
- **Head of government:** Field Marshal Plaek Phibunsongkhram, Prime Minister since 1948.
- **Ruling party:** none; a military-backed government. Phibun founds the Seri Manangkhasila Party
  only in 1955.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** none yet (SEATO, September 1954).
- **Conflicts:** none.
- **Sources:** [Britannica: Phibunsongkhram](https://www.britannica.com/biography/Luang-Phibunsongkhram),
  [Bhumibol Adulyadej](https://en.wikipedia.org/wiki/Bhumibol_Adulyadej),
  [Country Studies: Thailand](https://countrystudies.us/thailand/25.htm).
  Checked 5 December 2026: [Plaek Phibunsongkhram](https://en.wikipedia.org/wiki/Plaek_Phibunsongkhram).

### INS · Republic of Indonesia · REAL
- **Borders:** the former Netherlands East Indies without West New Guinea (Dutch).
- **Head of state:** Sukarno, President.
- **Head of government:** Ali Sastroamidjojo, Prime Minister since 1 August 1953 (decree of 30 July).
- **Ruling party:** a coalition led by the Indonesian National Party (PNI).
- **Ideology:** `liberal` / `liberal_republicanism`.
- **Alliances:** none.
- **Conflicts:** internal rebellions *(details unverified)*.
- **Sources:** [First Ali Sastroamidjojo Cabinet](https://en.wikipedia.org/wiki/First_Ali_Sastroamidjojo_Cabinet).

### PHI · Republic of the Philippines · REAL
- **Borders:** as in our history.
- **Head of state and government:** Ramon Magsaysay, President, inaugurated on 30 December 1953;
  Vice President Carlos P. Garcia.
- **Ruling party:** Nacionalista Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** Mutual Defense Treaty with the USA, signed 30 August 1951.
- **Conflicts:** the Hukbalahap insurgency, much weakened since 1951 *(its state on 1 January 1954
  unverified)*.
- **Sources:** [Inauguration of Ramon Magsaysay](https://en.wikipedia.org/wiki/Inauguration_of_Ramon_Magsaysay),
  [Inquirer: 10 November 1953](https://usa.inquirer.net/160039/november-10-1953-election-of-ramon-magsaysay-as-president).
  Checked 5 December 2026: [Mutual Defense Treaty (United States–Philippines)](https://en.wikipedia.org/wiki/Mutual_Defense_Treaty_(United_States%E2%80%93Philippines)).

### CAM · Kingdom of Cambodia · REAL
- **Borders:** as in our history.
- **Head of state:** King Norodom Sihanouk.
- **Head of government:** Chan Nak, Prime Minister since 23 November 1953 (until 7 April 1954).
- **Ruling party:** none dominant.
- **Ideology:** `royalist` / `partyless_regime`.
- **Alliances:** none.
- **Conflicts:** Viet Minh forces on its territory.
- **Later in 1954:** Sihanouk himself is Prime Minister from 7 to 18 April, then Penn Nouth.
- **Sources:** [1954 in Cambodia](https://en.wikipedia.org/wiki/1954_in_Cambodia).
  Checked 5 December 2026: [Chan Nak](https://en.wikipedia.org/wiki/Chan_Nak).

### LAO · Kingdom of Laos · REAL
- **Borders:** as in our history.
- **Head of state:** King Sisavang Vong.
- **Head of government:** Prince Souvanna Phouma, Prime Minister since 21 November 1951.
- **Ruling party:** none dominant.
- **Ideology:** `constitutionalist` / `conservative_monarchism`.
- **Alliances:** the French Union.
- **Conflicts:** the Indochina War; Viet Minh and Pathet Lao forces.
- **Later in 1954:** Katay Don Sasorith becomes Prime Minister in October (20 or 25 October).
- **Sources:** [1954 in Laos](https://en.wikipedia.org/wiki/1954_in_Laos),
  [Souvanna Phouma](https://en.wikipedia.org/wiki/Souvanna_Phouma).

### VIN · State of Vietnam · REAL
- **Borders:** claims all Vietnam; holds the cities and much of the south.
- **Head of state:** Bảo Đại, Chief of State.
- **Head of government:** Prince Bửu Lộc, Prime Minister since 17 December 1953 (his cabinet is
  approved on 11 January 1954; in office until 16 June 1954).
- **Ruling party:** none.
- **Ideology:** `royalist` / `partyless_regime`.
- **Alliances:** the French Union.
- **Conflicts:** the Indochina War against the Viet Minh.
- **Later in 1954:** Bảo Đại asks Ngô Đình Diệm to be Prime Minister on 16 June; Diệm forms his
  government on 7 July. Geneva
  Accords 21 July, partition at the 17th parallel.
- **Sources:** [FRUS 1952–54 XIII, list of persons](https://history.state.gov/historicaldocuments/frus1952-54v13p2/persons).
  Checked 5 December 2026: [Ngo Dinh Diem](https://en.wikipedia.org/wiki/Ngo_Dinh_Diem).

### DRV · Democratic Republic of Vietnam · REAL
- **Borders:** no recognised borders; the Viet Minh holds the northern highlands and large rural
  areas.
- **Head of state:** Hồ Chí Minh, President.
- **Head of government:** Hồ Chí Minh; Phạm Văn Đồng is Vice-Chairman of the Council of Ministers and
  acting Foreign Minister (he leads the delegation at Geneva).
- **Ruling party:** Workers' Party of Vietnam *(unverified)*.
- **Ideology:** `marxist` / `vanguardism`.
- **Alliances:** supplied by China and the USSR.
- **Conflicts:** the Indochina War against France and the State of Vietnam.
- **Sources:** [FRUS 1952–54 XVI, list of persons](https://history.state.gov/historicaldocuments/frus1952-54v16/persons).

### 5.9 North and Central America and the Caribbean

### CAN · Canada · REAL
- **Borders:** as in our history.
- **Head of state:** Queen Elizabeth II, represented by Governor General Vincent Massey (since
  28 February 1952).
- **Head of government:** Louis St. Laurent, Prime Minister since 15 November 1948.
- **Ruling party:** Liberal Party.
- **Ideology:** `liberal` / `social_liberalism`.
- **Alliances:** NATO.
- **Conflicts:** none.
- **Sources:** [Governor General: Vincent Massey](https://www.gg.ca/en/node/72),
  [Library and Archives Canada: St. Laurent](https://epe.lac-bac.gc.ca/100/200/301/ic/can_digital_collections/discourspm/anglais/lssl/bio.html).

### MEX · United Mexican States · REAL
- **Borders:** as in our history.
- **Head of state and government:** Adolfo Ruiz Cortines, President (1952–1958).
- **Ruling party:** Institutional Revolutionary Party (PRI).
- **Ideology:** `liberal` / `liberal_republicanism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Adolfo Ruiz Cortines](https://en.wikipedia.org/wiki/Adolfo_Ruiz_Cortines),
  [GlobalSecurity](https://www.globalsecurity.org/military/world/mexico/president-ruiz.htm).

### GUA · Republic of Guatemala · REAL
- **Borders:** as in our history.
- **Head of state and government:** Jacobo Árbenz, President since 15 March 1951.
- **Ruling party:** a coalition of revolutionary parties *(unverified)*.
- **Ideology:** `socdem` / `democratic_socialism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none on 1 January 1954.
- **Later in 1954:** a CIA-organised invasion; Árbenz leaves office on 27 June; Carlos Castillo Armas
  takes power.
- **Sources:** [1954 Guatemalan coup](https://en.wikipedia.org/wiki/1954_Guatemalan_coup_d%27%C3%A9tat),
  [FRUS 1952–54 IV, editorial note](https://history.state.gov/historicaldocuments/frus1952-54v04/d215).

### HON · Republic of Honduras · REAL
- **Borders:** as in our history.
- **Head of state and government:** Juan Manuel Gálvez, President since 1949.
- **Ruling party:** National Party.
- **Ideology:** `natcon` / `paternal_conservatism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Later in 1954:** Vice President Julio Lozano Díaz takes over on 16 November and declares himself
  head of state in December after an inconclusive election.
- **Sources:** [Juan Manuel Gálvez](https://en.wikipedia.org/wiki/Juan_Manuel_G%C3%A1lvez),
  [Georgetown PDBA: Honduras](https://pdba.georgetown.edu/Executive/Honduras/pres.html),
  [Country Studies: Honduras](https://countrystudies.us/honduras/20.htm).

### ELS · Republic of El Salvador · REAL
- **Borders:** as in our history.
- **Head of state and government:** Óscar Osorio, President from 14 September 1950 to 14 September
  1956.
- **Ruling party:** the Revolutionary Party of Democratic Unification (PRUD), the army's party.
- **Ideology:** `junta` / `modernising_junta`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Óscar Osorio](https://en.wikipedia.org/wiki/Oscar_Osorio).
  Checked 5 December 2026: [Revolutionary Party of Democratic Unification](https://en.wikipedia.org/wiki/Revolutionary_Party_of_Democratic_Unification).

### NIC · Republic of Nicaragua · REAL
- **Borders:** as in our history.
- **Head of state and government:** Anastasio Somoza García, President.
- **Ruling party:** Somoza's Nationalist Liberal Party *(unverified)*.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [FRUS 1952–54 IV, doc. 407](https://history.state.gov/historicaldocuments/frus1952-54v04/d407).

### COS · Republic of Costa Rica · REAL
- **Borders:** as in our history.
- **Head of state and government:** José Figueres Ferrer, President since 8 November 1953.
- **Ruling party:** National Liberation Party *(unverified)*.
- **Ideology:** `socdem` / `reformist_socdem`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [José Figueres Ferrer](https://en.wikipedia.org/wiki/Jos%C3%A9_Figueres_Ferrer),
  [Georgetown PDBA: 1953 election](https://pdba.georgetown.edu/Elecdata/CR/costpres53.htm).

### PAN · Republic of Panama · REAL
- **Borders:** as in our history; the Canal Zone is under the United States.
- **Head of state and government:** José Antonio Remón Cantera, President since 1 October 1952
  (assassinated 2 January 1955).
- **Ruling party:** the National Patriotic Coalition (CPN), founded in 1952 to elect Remón and
  reorganised as a single party in 1953.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [José Antonio Remón Cantera](https://en.wikipedia.org/wiki/Jos%C3%A9_Antonio_Rem%C3%B3n_Cantera),
  [American Presidency Project](https://www.presidency.ucsb.edu/documents/statement-the-president-the-death-president-remon-panama).
  Checked 5 December 2026: [National Patriotic Coalition](https://en.wikipedia.org/wiki/National_Patriotic_Coalition).

### CUB · Republic of Cuba · REAL
- **Borders:** as in our history; the US base at Guantánamo.
- **Head of state:** Fulgencio Batista, President since the coup of 10 March 1952.
- **Head of government:** Batista. The office of Prime Minister has been vacant since 4 April 1952
  (Batista held it himself for the first weeks after the coup); Jorge García Montes fills it on 24
  February 1955.
- **Ruling party:** Batista's Progressive Action Party (founded in 1948 as the Unitary Action Party)
  and allies.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none open; the attack on the Moncada Barracks in Santiago de Cuba on 26 July 1953
  failed, and Fidel Castro is in prison.
- **Later in 1954:** Batista steps aside on 14 August to stand for election; Andrés Domingo y Morales
  del Castillo is acting President; Batista is inaugurated for a new term on 24 February 1955.
- **Sources:** [Fulgencio Batista](https://en.wikipedia.org/wiki/Fulgencio_Batista).
  Checked 5 December 2026: [worldstatesmen: Cuba](https://www.worldstatesmen.org/Cuba.html), [Progressive Action Party](https://en.wikipedia.org/wiki/Progressive_Action_Party), [Moncada Barracks](https://en.wikipedia.org/wiki/Moncada_Barracks).

### HAI · Republic of Haiti · REAL
- **Borders:** as in our history.
- **Head of state and government:** Paul Magloire, President from 6 December 1950 to 12 December 1956.
- **Ruling party:** none; army-backed rule.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Paul Magloire](https://en.wikipedia.org/wiki/Paul_Magloire),
  [GlobalSecurity: Haiti](https://www.globalsecurity.org/military/world/haiti/history-15.htm).

### DOM · Dominican Republic · REAL
- **Borders:** as in our history.
- **Head of state and government:** Héctor Trujillo, President from 16 August 1952 to 3 August 1960,
  elected unopposed. Real power belongs to his brother Rafael Trujillo, Generalissimo since 1934.
- **Ruling party:** Dominican Party *(unverified)*.
- **Ideology:** `junta` / `colonels_regime`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Héctor Trujillo](https://en.wikipedia.org/wiki/H%C3%A9ctor_Trujillo),
  [1952 Dominican election](https://en.wikipedia.org/wiki/1952_Dominican_Republic_general_election),
  [Rafael Trujillo](https://en.wikipedia.org/wiki/Rafael_Trujillo).

### 5.10 South America

### COL · Republic of Colombia · REAL
- **Borders:** as in our history.
- **Head of state and government:** General Gustavo Rojas Pinilla, President since his coup against
  Laureano Gómez on 13 June 1953.
- **Ruling party:** none; military government.
- **Ideology:** `junta` / `caretaker_junta`.
- **Alliances:** Rio Pact.
- **Conflicts:** the rural violence of *La Violencia* continues *(unverified)*.
- **Sources:** [1953 Colombian coup](https://en.wikipedia.org/wiki/1953_Colombian_coup_d%27%C3%A9tat),
  [Gustavo Rojas Pinilla](https://en.wikipedia.org/wiki/Gustavo_Rojas_Pinilla).

### VEN · Republic of Venezuela · REAL
- **Borders:** as in our history.
- **Head of state and government:** Marcos Pérez Jiménez, President: provisional from December 1952,
  elected by the Constituent Assembly in April 1953 (17 or 19 April) for 1953–1958.
- **Ruling party:** none; military government.
- **Ideology:** `junta` / `colonels_regime`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Marcos Pérez Jiménez](https://en.wikipedia.org/wiki/Marcos_P%C3%A9rez_Jim%C3%A9nez),
  [Britannica](https://www.britannica.com/biography/Marcos-Perez-Jimenez).

### ECU · Republic of Ecuador · REAL
- **Borders:** as in our history.
- **Head of state and government:** José María Velasco Ibarra, President (third term, 1952–1956).
- **Ruling party:** Velasquista movement *(unverified)*.
- **Ideology:** `natcon` / `national_populism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [History of Ecuador (1944–1960)](https://en.wikipedia.org/wiki/History_of_Ecuador_(1944%E2%80%9360)).

### PRU · Republic of Peru · REAL
- **Borders:** as in our history.
- **Head of state and government:** General Manuel A. Odría, President since 28 July 1950, elected as
  the only candidate.
- **Ruling party:** none; military-backed rule.
- **Ideology:** `junta` / `praetorianism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Manuel A. Odría](https://en.wikipedia.org/wiki/Manuel_A._Odr%C3%ADa).

### BOL · Republic of Bolivia · REAL
- **Borders:** as in our history.
- **Head of state and government:** Víctor Paz Estenssoro, President from 15 April 1952 to 6 August
  1956.
- **Ruling party:** Revolutionary Nationalist Movement (MNR).
- **Ideology:** `agrarian` / `agrarian_populism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [Víctor Paz Estenssoro](https://www.wikiwand.com/en/articles/Paz_Estenssoro).

### CHL · Republic of Chile · REAL
- **Borders:** as in our history.
- **Head of state and government:** Carlos Ibáñez del Campo, President, elected as an independent on
  4 September 1952 for 1952–1958.
- **Ruling party:** a shifting Ibañista coalition *(unverified)*.
- **Ideology:** `natcon` / `national_populism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [1952 Chilean presidential election](https://en.wikipedia.org/wiki/1952_Chilean_presidential_election),
  [Britannica: Ibáñez](https://www.britannica.com/print/article/280536).

### ARG · Argentine Republic · REAL
- **Borders:** as in our history.
- **Head of state and government:** Juan Perón, President; second term since June 1952.
- **Ruling party:** Peronist Party.
- **Ideology:** `natcon` / `national_populism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [GlobalSecurity: Perón](https://www.globalsecurity.org/military/world/argentina/president-peron-2.htm),
  [Time: Six Years More](https://time.com/archive/6794499/argentina-six-years-more/).

### URG · Oriental Republic of Uruguay · REAL
- **Borders:** as in our history.
- **Head of state and government:** the National Council of Government (a collegiate executive since
  1952), presided over by Andrés Martínez Trueba until 1 March 1955.
- **Ruling party:** Colorado Party *(unverified)*.
- **Ideology:** `liberal` / `social_liberalism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Sources:** [National Council of Government](https://en.wikipedia.org/wiki/National_Council_of_Government_(Uruguay)),
  [Andrés Martínez Trueba](https://en.wikipedia.org/wiki/Andr%C3%A9s_Mart%C3%ADnez_Trueba).

### PAR · Republic of Paraguay · REAL
- **Borders:** as in our history.
- **Head of state and government:** Federico Chaves, President since 10 September 1949.
- **Ruling party:** Colorado Party.
- **Ideology:** `natcon` / `paternal_conservatism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Later in 1954:** the army deposes Chaves on 4 May (some sources: 5 May); Alfredo Stroessner is the
  only candidate in the election of 11 July.
- **Sources:** [1954 Paraguayan coup](https://en.wikipedia.org/wiki/1954_Paraguayan_coup_d%27%C3%A9tat),
  [FRUS 1952–54 IV, doc. 668](https://history.state.gov/historicaldocuments/frus1952-54v04/d668).

### BRA · United States of Brazil · REAL
- **Borders:** as in our history.
- **Head of state and government:** Getúlio Vargas, President since 31 January 1951 (elected).
- **Ruling party:** Brazilian Labour Party and allies *(unverified)*.
- **Ideology:** `natcon` / `national_populism`.
- **Alliances:** Rio Pact.
- **Conflicts:** none.
- **Later in 1954:** Vargas shoots himself in the Catete Palace on 24 August; Vice President João Café
  Filho succeeds him.
- **Sources:** [1954 in Brazil](https://en.wikipedia.org/wiki/1954_in_Brazil),
  [CIA: the Vargas suicide](https://www.cia.gov/readingroom/node/1919461).
  Checked 5 December 2026: [worldstatesmen: Brazil](https://www.worldstatesmen.org/Brazil.html).

### 5.11 Oceania

### AST · Commonwealth of Australia · REAL
- **Borders:** as in our history; administers Papua and the trust territory of New Guinea.
- **Head of state:** Queen Elizabeth II, represented by the Governor-General, Field Marshal Sir William
  Slim (since 8 May 1953).
- **Head of government:** Robert Menzies, Prime Minister since December 1949.
- **Ruling party:** Liberal Party in coalition with the Country Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** ANZUS.
- **Conflicts:** none; Australian forces serve in Malaya *(unverified)*.
- **Later in 1954:** the coalition wins the election of 29 May.
- **Sources:** [National Archives of Australia: Menzies](https://www.naa.gov.au/explore-collection/australias-prime-ministers/robert-menzies/during-office),
  [Museum of Australian Democracy: 1954](https://www.moadoph.gov.au/explore/democracy/election-speeches/robert-menzies-1954).
  Checked 5 December 2026: [William Slim](https://en.wikipedia.org/wiki/William_Slim,_1st_Viscount_Slim).

### NZL · New Zealand · REAL
- **Borders:** as in our history.
- **Head of state:** Queen Elizabeth II, represented by the Governor-General, Lieutenant-General Sir
  Willoughby Norrie (since 2 December 1952).
- **Head of government:** Sidney Holland, Prime Minister from 13 December 1949 to 20 September 1957.
- **Ruling party:** National Party.
- **Ideology:** `liberal` / `conservative_liberalism`.
- **Alliances:** ANZUS.
- **Conflicts:** none.
- **Sources:** [Sidney Holland](https://en.wikipedia.org/wiki/Sidney_Holland).
  Checked 5 December 2026: [Willoughby Norrie](https://en.wikipedia.org/wiki/Willoughby_Norrie,_1st_Baron_Norrie).

### 5.12 Colonial empires

All REAL. In the game, colonies are owned states of their colonial power (`docs/design/world_1954.md`
§2). This list comes from the design spec and general knowledge and was **not re-checked item by
item** in this pass (§6).

| Power | Holdings on 1 January 1954 |
|---|---|
| United Kingdom | Gold Coast, Nigeria, Sierra Leone, the Gambia; Kenya, Uganda, Tanganyika (trust territory), Zanzibar; the Federation of Rhodesia and Nyasaland; Bechuanaland, Basutoland, Swaziland; British Somaliland; Aden and its protectorates; the Gulf protectorates; Cyprus, Malta, Gibraltar; Malaya, Singapore, North Borneo, Sarawak, Brunei; Hong Kong; British Guiana, British Honduras and the West Indies; Pacific islands. Co-ruler of Sudan (§5.13) |
| France | Algeria; the protectorates of Morocco and Tunisia; French West Africa; French Equatorial Africa; Cameroon and Togo (trust territories); Madagascar; French Somaliland; the Indian establishments (Pondicherry and others, until November 1954); New Caledonia and French Polynesia; the Associated States of Indochina within the French Union |
| Belgium | Belgian Congo; Ruanda-Urundi (trust territory) |
| Portugal | Angola, Mozambique, Portuguese Guinea, Cape Verde, São Tomé and Príncipe, Portuguese India, Macau, Timor |
| Spain | Spanish Morocco (protectorate), Ifni, Spanish Sahara, Spanish Guinea |
| Netherlands | Suriname, the Netherlands Antilles, Netherlands New Guinea |
| Italy | Somalia (UN trust territory until 1960) |
| United States | Puerto Rico, Guam, the Trust Territory of the Pacific Islands, the Panama Canal Zone, Okinawa and the Ryukyus |
| Australia, New Zealand, South Africa | Papua and New Guinea; New Zealand's Pacific territories; South West Africa |

### 5.13 Territories, leases and microstates without their own game tag

| Territory | Situation on 1 January 1954 | Label | Sources |
|---|---|---|---|
| Saar | French protectorate. Minister-President Johannes Hoffmann (Christian People's Party) since 20 December 1947, in coalition with the Social Democrats; French High Commissioner Gilbert Grandval. Saar Statute in the Paris Agreements of 23 October 1954 | REAL | [Johannes Hoffmann](https://en.wikipedia.org/wiki/Johannes_Hoffmann_(CVP_politician)), [Gilbert Grandval](https://en.wikipedia.org/wiki/Gilbert_Grandval), [CVCE](https://www.cvce.eu/en/unit-content/-/unit/5cc6b004-33b7-4e44-b6db-f5f9e6c01023/6ab611e4-b37f-4d33-a1e0-ba8869997c9e) |
| Free Territory of Trieste | Zone A (the city) under Anglo-American military government, last commander Major-General John Winterton (1951–1954); Zone B under Yugoslav military administration. London Memorandum initialled 5 October 1954: Zone A to Italian, Zone B to Yugoslav civil administration | REAL | [Free Territory of Trieste](https://en.wikipedia.org/wiki/Free_Territory_of_Trieste), [FRUS 1952–54 VIII](https://history.state.gov/historicaldocuments/frus1952-54v08/ch2), [UN S/3301](https://digitallibrary.un.org/record/593466/files/S_3301-EN.pdf) |
| Anglo-Egyptian Sudan | Condominium under a British Governor-General, Sir Robert Howe (8 April 1947 – 29 March 1954). Elections of 2 and 25 November 1953: the National Unionist Party wins 51 of 97 seats. Ismail al-Azhari becomes Chief Minister in January 1954 (6 or 9 January), so not yet on 1 January. Independence 1 January 1956 | REAL | [1953 Sudanese election](https://en.wikipedia.org/wiki/1953_Sudanese_parliamentary_election), [Ismail al-Azhari](https://en.wikipedia.org/wiki/Ismail_al-Azhari), [UCA: Sudan](https://uca.edu/politicalscience/dadm-project/middle-eastnorth-africapersian-gulf-region/anglo-egyptian-sudan-1922-1956) |
| Varna Naval District | Bulgarian land leased to the USSR until 14 March 1972: the bay, the port, Euxinograd palace, the Galata headland. Soviet naval headquarters at Euxinograd | **DIVERGED** (D-07) | `docs/lore/timeline.md` |
| Rhodope demilitarised zone | A Bulgarian strip along the Greek frontier, watched by Commission observers | **DIVERGED** (D-09) | `docs/lore/timeline.md` |
| Porkkala | Finnish land leased to the USSR (returned January 1956) | REAL | [Wikipedia](https://en.wikipedia.org/wiki/Porkkala_Naval_Base) |
| Port Arthur | Soviet naval base in China (Soviet troops leave in 1955) | REAL | [Wikipedia](https://en.wikipedia.org/wiki/L%C3%BCshunkou_District) |
| Berlin | West Berlin under the United States, Britain and France; East Berlin the capital of the GDR | REAL | — |
| San Marino | Captains Regent Giordano Giacomini and Giuseppe Renzi (1 October 1953 – 1 April 1954) | REAL | [List of captains regent](https://en.wikipedia.org/wiki/List_of_captains_regent_of_San_Marino) |
| Liechtenstein | Prince Franz Joseph II; Prime Minister Alexander Frick (3 September 1945 – 16 July 1962) | REAL | [Alexander Frick](https://en.wikipedia.org/wiki/Alexander_Frick), [Government of Liechtenstein](https://www.regierung.li/files/attachments/20250502-liste-alt-regierungsmitglieder-en.pdf) |
| Monaco | Prince Rainier III (since 9 May 1949); Minister of State Henry Soum (since 15 November 1953) | REAL | [Henry Soum](https://en.wikipedia.org/wiki/Henry_Soum), [Government of Monaco](https://en.gouv.mc/Government-Institutions/History-and-Heritage/Personalities/Rainier-III) |
| Vatican City | Pope Pius XII (1939–1958) | REAL | [List of state leaders in 1955](https://www.liquisearch.com/list_of_state_leaders_in_1955/europe) |
| Andorra | Co-principality of the President of France and the Bishop of Urgell *(unverified)* | REAL | — |

---

## 6. What could not be verified

Each item below is either unconfirmed by any source found, or confirmed only by a source that is not
authoritative. None of them is used as a fact in the game until it is checked. Items resolved on 5
December 2026, once Wikipedia and worldstatesmen.org could be read directly, are listed at the end.

**Offices and titles**
- The exact form of Bolesław Bierut's party title on 1 January 1954 (Chairman of the Central Committee
  or General Secretary). Either way he leads the party and the government.
- Walter Ulbricht's title: English Wikipedia (two articles) says General Secretary was renamed First
  Secretary in 1953; a German source summarised by search places the change at the IV Party Congress
  (March–April 1954). This file follows the two Wikipedia articles.
- Haiti, Honduras and the smaller Latin American cabinets: the heads of government are checked, the
  ministers are not.

**Parties, coalitions and conflicts** (each marked *unverified* in place): the parties of Laniel's
coalition (France); Iceland's coalition partner; the name of Matrika Prasad Koirala's party (Nepal);
the status of the old parties in Egypt; party alignments in Iraq's cabinet; Spain's National
Movement as the only legal party; the governing parties of the DRV, Guatemala, Nicaragua, Costa
Rica, the Dominican Republic, Ecuador, Chile, Uruguay and Brazil; the state on 1 January 1954 of the
Hukbalahap insurgency, the Burmese and Indonesian rebellions and *La Violencia* in Colombia;
Australian forces in Malaya; Finland's later government changes in 1954; Andorra's co-princes.
These are well known and unlikely to be wrong; they were not checked against a source in this pass.

**Treaties and dates**
- Oman's treaty relations with Britain; Bhutan's relations with India.
- The colonial holdings in §5.12, item by item.

**Sources that disagree** (both dates kept in the entry): Tito's election (13 or 14 January 1953);
Mendès France's appointment (18 or 19 June 1954); Chaves's overthrow (4 or 5 May 1954); Shishakli's
fall (23–26 February 1954); al-Azhari's appointment (6 or 9 January 1954; worldstatesmen gives 9
January); Strijdom's accession (30 November or 3 December 1954); Pérez Jiménez's election (17 or 19
April 1953); Katay Don Sasorith's appointment (20 or 25 October 1954); Jigme Dorji Wangchuck's
accession (24 or 30 March 1952; worldstatesmen gives 30 March).

**Resolved on 5 December 2026** (now stated in the entries, with links): the accession dates of King
Paul (1 April 1947), Elizabeth II (6 February 1952), Hirohito (25 December 1926), Haile Selassie (2
April 1930) and King Hussein (11 August 1952; crowned 2 May 1953); the Governors-General of Australia
(Sir William Slim, from 8 May 1953), New Zealand (Sir Willoughby Norrie, from 2 December 1952), South
Africa (E. G. Jansen, from 1 January 1951), Ceylon (Lord Soulbury, from 6 July 1949) and the Sudan
(Sir Robert Howe, from 8 April 1947); Ethiopia's Prime Minister (Makonnen Endalkachew, from 14 May
1942); Cuba's Prime Minister (office vacant from 4 April 1952 to 24 February 1955); Petru Groza as
head of state from 12 June 1952; Chan Nak from 23 November 1953; Vargas from 31 January 1951; the
US–Japan treaty (8 September 1951), the US–Korea treaty (1 October 1953), the Pacts of Madrid (23
September 1953), the US–Philippines treaty (30 August 1951), the Finno-Soviet treaty (6 April 1948);
the Kenyan emergency (20 October 1952); Libya in the Arab League (1953); Porkkala returned in January
1956 and Port Arthur evacuated in 1955; the Swiss Federal Council; the parties of El Salvador,
Panama, South Korea and Cuba; and the deaths of Prince Kiril (1 February 1945), Nikola Petkov (23
September 1947) and Traicho Kostov (16 December 1949) in our history.

## 7. Questions decided by the owner

Each question was a place where our history and this timeline touch and the lore did not say what
happened. The owner approved all seven recommendations on 5 December 2026; each is now canon and
written into the files named.

| ID | Question | What really happened | Decision |
|---|---|---|---|
| Q-01 | How does Romania hold Southern Dobruja when its Paris treaty of 10 February 1947 fixed its frontiers "as they existed on 1 January 1941", which leaves Southern Dobruja Bulgarian? | The Treaty of Craiova (7 September 1940) gave Southern Dobruja to Bulgaria, and the 1947 treaties confirmed it | In this timeline Bulgaria is still at war with both blocs in February 1947 (D-03), so the Romanian treaty leaves the Romanian–Bulgarian frontier "to be fixed in the settlement with Bulgaria". Article 3 of the Rila Armistice fixes it five weeks later. Add one line to `docs/lore/timeline.md` |
| Q-02 | Did Bulgaria's Jews emigrate to Israel in 1948–1949? | More than 35,000 had left for Palestine and Israel by 1948 (USHMM); other sources say 40,000–45,000 of about 50,000 within two years | Keep real history: the royal government let them go. There is no cause to change it. Add one line to the timeline; the 1943 record (`CLAUDE.md` §4) is unchanged |
| Q-03 | Is the Bulgarian Communist Party in the Cominform? | The Bulgarian party was one of the nine founders in September 1947 | Yes. In September 1947 the party was legal in Bulgaria under Article 9 and its leaders took direction from Moscow, so it joins as a founder. After the ban of February 1951 it keeps its seat in exile, represented by Chervenkov (D-09, D-13) |
| Q-04 | Do Greece and Bulgaria have diplomatic relations on 1 January 1954? | No relations until a joint declaration on 22 May 1954 | No. The reasons of our history (the war of 1945 and reparations) apply even more strongly here (D-03, D-11). Contact runs through the Commission; restoring relations becomes an event or decision |
| Q-05 | How large is Bulgaria's Turkish minority? `docs/lore/world.md` says about 650,000 | About 154,000 Turks were expelled in 1950–51, which does not happen here (D-14); but Southern Dobruja, which had a Turkish population, is Romanian (D-06) | **About 560,000 Turks in a population of about 6.6 million (8.5 per cent).** Derivation: the 1934 census counted 591,193 Turks inside the 1934 borders, which are this timeline's borders plus Pirin, where few Turks lived. The 1946 census counted 675,500 Turks in 7,029,349 people, Southern Dobruja included; the Romanian census of 1930 had found 129,025 Turks there. That leaves about 550,000 inside the 1954 borders in 1946, and about 595,000 by 1954 at the natural increase of the time (about 1 per cent a year). The war in the Eastern Rhodopes and the north-east and the emigration through Edirne in 1946 cost about 35,000. Total population: 7,029,349 less Southern Dobruja (about 360,000) and Pirin (about 290,000), grown to 1954, less 250,000 war dead (D-03) and a wartime birth deficit. Written into `timeline.md` and `world.md`. Sources: [Turks in Bulgaria](https://en.wikipedia.org/wiki/Turks_in_Bulgaria), [Southern Dobruja](https://en.wikipedia.org/wiki/Southern_Dobruja), [Demographics of Bulgaria](https://en.wikipedia.org/wiki/Demographics_of_Bulgaria) |
| Q-06 | Who is the Dominican Republic's country leader in the game? | Héctor Trujillo was President; his brother Rafael held power as Generalissimo | Rafael Trujillo is the in-game leader (he made the decisions); his description names Héctor as President. Implemented with the Step 4 leader descriptions |
| Q-07 | Queen Giovanna is the second signatory of the Rila Fund until Simeon's majority (`docs/lore/secrets.md` §3), and the Fund has paid politicians. Does this break the real-person rule? | — (this timeline only) | Keep it, with a firm rule for scripts: she signs without knowing what the account is (as the lore already says), never knowingly authorises a payment, and no event blames her for one. If you prefer no risk at all, move the second signature to a fictional court official, the Marshal of the Court |

---

## 8. Corrections to `docs/design/world_1954.md`

Made in the same commit as this file, because they are errors of fact rather than design choices.

| Where | Was | Now | Why |
|---|---|---|---|
| ISR leader | David Ben-Gurion (Prime Minister) | Moshe Sharett (acting Prime Minister) | Ben-Gurion resigned on 6 or 7 December 1953 |
| PAR leader | Federico Chávez | Federico Chaves | Spelling in every source checked |
| EGY leader | Mohammed Naguib | Mohamed Naguib | The spelling of the sources linked in the EGY entry |
| DDR leader title | First Secretary | First Secretary of the SED (unchanged after a check) | A search summary placed the renaming at the IV Congress of 1954; English Wikipedia (two articles) dates it to 1953; see §6 |
| §5, Italy | Pella falls 18 January | Pella resigns 5 January; Fanfani 19 January (sworn in); Scelba 10 February | FRUS and the Pella government sources |
| §5, additions | — | France 16 January (Coty), Poland 18 March, Egypt 18 April, Romania 19 April, Albania 20 July, Republic of China 7 June, Mongolia 7 July, Cuba 14 August, Honduras 16 November, and the prime-ministerial changes in Lebanon, Jordan, Iraq, Libya and Finland | Office changes the history files must allow for |

---

## 9. Canon for automated checks

`tools/tests/test_world_bible.py` reads the two tables below and checks every Markdown file under
`docs/` and every localisation file against them. A clause (text between full stops or semicolons)
that names the event and gives a day-and-month date must give the canonical date. Where sources
disagree, either date is accepted. In a table, each cell is read sentence by sentence, together with
the row's date column. The start date, 1 January 1954, is a frame of reference and is not compared.
A phrase names the *event*, not the thing: "Ruse Government" alone would also match its dissolution
in 1947, so the phrase is "proclaims … Ruse Government". In-world falsehoods (the palace bulletin
that puts Boris's death "in the early hours" of 8 January) are written so that they do not match.

### 9.1 Canon dates

| Event | Phrase (regular expression) | Date |
|---|---|---|
| Point of divergence | `Boris survives\|Tsar who did not die\|point of divergence` | 28 August 1943 |
| Plan Iron Rose ordered | `Plan Iron Rose` | 7 September 1944 |
| Ruse Government proclaimed | `proclaims .{0,80}Ruse Government\|Ruse Government\)? (is\|was) (proclaimed\|formed)` | 26 October 1944 |
| Operation Hesperus | `Operation Hesperus` | 28 January 1945 |
| Rila Armistice signed | `Rila Armistice\|Armistice of Rila` | 14 March 1947 |
| Plovdiv shootings | `Plovdiv shootings\|shootings in Plovdiv` | 11 November 1949 |
| Greece and Turkey join NATO | `(Greece and Turkey\|Turkey and Greece) (join\|joined\|acceded)` | 18 February 1952 |
| Assembly election | `[Ss]econd post-war election\|elected 12 October\|Assembly elected` | 12 October 1952 |
| Treaty of Ankara (Balkan Pact) | `Treaty of Ankara\|Balkan Pact \(\d\|Balkan Pact (is )?signed\|Balkan Pact of \d` | 28 February 1953 |
| Stalin's death | `Stalin (dies\|died)\|death of Stalin\|Stalin's death` | 5 March 1953 |
| Korean armistice | `Korean armistice\|armistice in Korea\|Korean War ends` | 27 July 1953 |
| Beria executed | `Beria is executed\|Beria executed` | 23 December 1953 |
| Lomov arrives in Sofia | `Lomov arrive[sd]\|Soviet emissary shows\|first shown him` | 28 December 1953 |
| Death of Boris III | `Boris( III)? (dies\|died)\|death of (Tsar )?Boris\|Boris's death\|Tsar's death\|Tsar (dies\|died)` | 7 January 1954 |
| Coty takes office | `Coty` | 16 January 1954 |
| Sharett Prime Minister | `Sharett (becomes\|takes office\|is confirmed)\|Prime Minister in full\|formally Prime Minister` | 26 January 1954 |
| Scelba government | `Scelba` | 10 February 1954 |
| Shishakli overthrown | `Shishakli` | 25 February 1954 \| 23 February 1954 \| 26 February 1954 |
| Dien Bien Phu falls | `Dien Bien Phu` | 7 May 1954 |
| Stroessner's coup | `Stroessner('s)? (coup\|seizes\|takes power)\|Chaves (is )?(overthrown\|deposed)\|overthrows Chaves` | 4 May 1954 \| 5 May 1954 |
| Mendès France invested | `Mendès France('s appointment\| (becomes\|became\|is invested\|was invested\|takes office\|took office))\|invested Mendès France` | 18 June 1954 \| 19 June 1954 |
| Geneva Accords | `Geneva Accords\|Geneva event` | 21 July 1954 |
| Bled military alliance | `Bled` | 9 August 1954 |
| Vargas's death | `Vargas (dies\|died\|shoots\|kills\|takes his)\|death of Vargas\|Vargas's (death\|suicide)\|suicide of Vargas` | 24 August 1954 |
| SEATO | `SEATO` | 8 September 1954 |
| London Memorandum on Trieste | `London Memorandum` | 5 October 1954 |
| Algerian War begins | `Algerian [Ww]ar (begins\|began\|starts\|started)\|Algerian [Ww]ar \(from\|Algeria from` | 1 November 1954 |
| Nasser removes Naguib | `removes Naguib\|Naguib removed` | 14 November 1954 |
| Strijdom | `Strijdom` | 30 November 1954 \| 3 December 1954 |
| Hatoyama | `Hatoyama` | 10 December 1954 |
| Churchill retires | `Churchill retires\|Churchill \(until\|Eden succeeds` | 5 April 1955 |
| Warsaw Pact founded | `Warsaw Pact` | 14 May 1955 |
| Austrian State Treaty | `State Treaty` | 15 May 1955 |
| Simeon comes of age | `comes of age\|majority on` | 16 June 1955 |
| Pirin plebiscite deadline | `plebiscite` | 14 March 1957 |
| Varna lease ends | `\b[Ll]ease\b` | 14 March 1972 |

### 9.2 Canon spellings

The left column is the spelling used everywhere. Any form in the right column is an error. (Code
identifiers in backticks and localisation keys are exempt, because IDs are ASCII.)

| Canonical | Wrong forms |
|---|---|
| Kantardzhiev | Kantardjiev, Kantardziev |
| Hadzhiev | Hadjiev, Hadziev |
| Tsonchev | Tzonchev, Tsontchev |
| Ekström | Ekstrom |
| Gichev | Gitchev |
| Zhivkov | Jivkov, Zhivkoff |
| Chervenkov | Tchervenkov, Červenkov |
| Danailov | Danaylov |
| Gorna Dzhumaya | Gorna Djumaya, Gorna Džumaja |
| Tsarska Bistritsa | Tsarska Bistrica |
| Euxinograd | Evksinograd |
| Gheorghiu-Dej | Gheorghiu Dej |
| Khrushchev | Khruschev, Krushchev |
| Ranković | Rankovic |
| Mendès France | Mendes France |
| Mohamed Naguib | Mohammed Naguib |
| Federico Chaves | Federico Chávez |
| Kiril | Kyril |
