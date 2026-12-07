# The World on 1 January 1954 (Phase 1.5 specification)

Who governs every country when the game starts, how each government maps onto the fourteen
ideologies, which blocs exist, and how the map differs from vanilla 1936. This file is the single
source for the country history files: once the game version is verified (milestone 1.1), a generator
writes `history/countries/*.txt` from the tables below. `python3 tools/validate.py` checks the
tables (codes `SPEC_*`): tags, ideology and sub-ideology keys, and that every popularity split adds
up to 100.

Lore context is in `docs/lore/world.md`. The rule there applies here: **the divergence is strong in
the Balkans and fades with distance.** Outside the Balkans every government is the historical one of
1 January 1954.

## 1. How to read the tables

| Column | Meaning |
|---|---|
| Tag | Country tag. Tags are checked against the installed game in 1.1 |
| Tag status | `vanilla`: certain to exist in vanilla. `verify`: believed to exist in vanilla (often as a releasable), to confirm. `new`: we create it (registered in `docs/design/map.md` §2) |
| Country | Official 1954 name (the country's display name for its starting government) |
| Leader | The country leader at game start, in the office they really held on 1 January 1954 (fictional characters are marked) |
| Ruling | Ruling ideology, short key (`liberal` = `BUR_liberal`) |
| Sub-ideology | The leader's sub-ideology, short key; must belong to the ruling ideology |
| Popularity | Ideology popularity, short keys, adding up to 100 |
| Elections | `yes` if the country holds competitive or semi-competitive national elections |
| Bloc | `NATO`, `NATO leader`, `Soviet bloc`, `Soviet bloc leader` or `none` (see §2) |
| Notes | Anything the history file or Phase 2–3 content must know |

Short ideology keys: `royalist`, `constitutionalist`, `liberal`, `socdem`, `agrarian`, `marxist`,
`natcom`, `libsoc`, `chrdem`, `junta`, `natcon`, `fascist`, `technocrat`, `federalist`.

**Mapping notes.** The fourteen ideologies are global (decision D-008), so their names must fit
abroad. Two consequences:
- Sub-ideologies with Bulgarian names (Tsarist Autocracy, Tarnovo Constitutionalism, Orthodox
  Democracy, Legionarism, Ratnik Ultranationalism) are never given to foreign leaders.
- Religious parties outside the Christian world (Muslim, Jewish) are counted under National
  Conservatism (or Federalism for pan-Arab currents), never under "Christian Democracy". Vietnamese Catholic
  personalists are Christian Democrats.

**Real people** in these tables hold their historical offices. Their descriptions (Phase 2) follow
the real-people rules in `CLAUDE.md` §4: public roles and decisions only, no invented quotations.

## 2. Global setup

| Topic | Decision | Why |
|---|---|---|
| NATO | An engine faction led by `USA` from game start: USA, ENG, FRA, CAN, ITA, BEL, HOL, LUX, DEN, NOR, ICE, POR, GRE, TUR. West Germany joins by event on 9 May 1955 | Historical; the AI needs it for cohesion |
| Soviet bloc | **No engine faction until the Warsaw Pact event (14 May 1955).** Until then: Soviet guarantees of the satellites, military access, and our national spirit "Soviet Satellite" (`BUR_soviet_satellite`, Phase 2) | Historical (bilateral treaties); avoids dragging the bloc into scripted conflicts |
| Warsaw Pact (from 14 May 1955) | SOV, POL, CZE, HUN, ROM, ALB, DDR. Never Bulgaria unless the player brings it in. Albania leaves by event (1961–68) | `docs/lore/world.md` |
| Balkan Pact | **Scripted, not a faction**: Greece and Turkey are in NATO, and a country can be in one faction only. Represented by guarantees, opinion modifiers and our variable `BUR_balkan_pact_strength`. Becomes military at Bled (9 August 1954) | Lets it be stronger than in our history and still die of Cyprus |
| Other pacts | ANZUS, the Rio Pact, SEATO (8 September 1954), the Baghdad Pact (1955), the US–Japan and US–ROC treaties: guarantees and opinion modifiers only | One-faction limit; supporting actors |
| Satellites and subjects | No engine subjects at start (autonomy levels are DLC-dependent; decision D-013). Former dominions (CAN, AST, NZL, SAF) are independent | No DLC dependency |
| Wars at start | **None in the engine.** The Indochina War is a scripted conflict: `FRA` gets "War in Indochina", the Democratic Republic of Vietnam holds the northern highlands, and the Geneva event (21 July 1954) sets the 17th parallel. Malaya, Kenya and (from 1 November 1954) Algeria are national spirits | An engine war between France and a communist state could pull in both blocs |
| Elections | Countries marked `yes` hold elections, but the election on-action is ours (Phase 2): a foreign government changes only through a scripted historical change or through drift the player has caused, never at random | Keeps the world historical unless Bulgaria disturbs it |
| Leases and occupations | Varna Naval District (Soviet lease to 1972, our divergence; `docs/design/map.md` §3). Porkkala (Finland, Soviet lease to January 1956), Port Arthur (China, Soviet base to May 1955) and Okinawa (US administration to 1972) are the historical parallels: state modifiers, and Okinawa is owned by `USA` with a Japanese core | The parallels make the Varna lease part of a pattern the player can cite |
| Austria | Owned by `AUS` with the modifier "Four-Power Occupation" until the State Treaty event (15 May 1955) and neutrality (26 October 1955) | Historical; Austria is Bulgaria's mirror |
| Trieste | No separate tag (decided in 1.5; `docs/design/map.md` §1 updated). Zone A is Italian-owned with the modifier "Allied Military Government" until the London Memorandum (5 October 1954); Zone B is Yugoslav | A tag for nine months is not worth its cost; the Trieste settlement still happens by event as an omen for Pirin |
| Saar | Owned by `FRA` with the modifier "Saar Protectorate"; returns to `GER` by event on 1 January 1957 (after the 1955 referendum) | Historical |
| Colonies | Owned states of the colonial powers, with independence by event across the campaign (e.g. Sudan 1 January 1956, Morocco and Tunisia March 1956, Ghana 6 March 1957). Morocco and Tunisia are French-owned protectorates until then | Supporting actors; Phase 6 polishes the decolonisation chain |

## 3. The map: changes from vanilla 1936

Border work uses vanilla provinces only (Phase 1); `provinces.bmp` is not touched before Phase 5.

**Bulgaria and the Balkans (our divergence; details in `docs/design/map.md` §3–4):**
Southern Dobruja is Romanian; Pirin is the Free Territory (`PIR`); the Varna Naval District is a
Soviet lease with a Bulgarian core; the Rhodope frontier strip is a Bulgarian demilitarised zone; the
Western Outlands (Tsaribrod, Bosilegrad) are Yugoslav as since 1919; the Bulgarian-occupied
territories of 1941–44 (Vardar Macedonia, Western Thrace, eastern Serbia) are Yugoslav and Greek.

**Europe (historical 1954):**
- Germany is divided: `GER` (Federal Republic) in the west, `DDR` in the east along the zone border;
  the Oder–Neisse line to Poland; Königsberg and northern East Prussia to the USSR. Berlin is
  divided: if the vanilla Berlin state has two or more provinces, split it into West and East Berlin
  in 1.6; otherwise it goes to `DDR` with a "Divided City" modifier and West Berlin exists in events.
- Poland moved west: the eastern lands to the Soviet Union, Silesia, Pomerania and southern East
  Prussia to Poland.
- The Soviet Union holds the Baltic states, eastern Poland, Bessarabia, Northern Bukovina, Carpathian
  Ruthenia, the Finnish territories ceded in 1940 and 1944 (Karelian Isthmus, Ladoga Karelia, Salla,
  Petsamo), Tuva, southern Sakhalin and the Kuril Islands.
- Romania holds Northern Transylvania (from Hungary) and, in this timeline, Southern Dobruja.
- Czechoslovakia is restored without Carpathian Ruthenia; Austria is restored; Hungary has its
  Trianon borders less the three villages near Bratislava ceded to Czechoslovakia in 1947.
- Italy loses Istria, Fiume, Zara and the Dalmatian islands to Yugoslavia, the Dodecanese to Greece,
  and its colonies; it administers Somalia as a UN trust territory (until 1960); Trieste as in §2.
- Albania is independent in its 1939 borders.
- Iceland is independent; the Faroes and Greenland are Danish.
- Spain, Portugal, Switzerland, Sweden and Ireland keep their 1936 borders.

**Middle East and Africa (historical 1954):** Israel within the 1949 armistice lines; the West Bank
Jordanian; Gaza Egyptian-administered; Syria, Lebanon, Jordan, Libya independent; Eritrea federated
with Ethiopia; Sudan Anglo-Egyptian (British-owned in game) until 1956; South West Africa administered
by South Africa; Aden, the Gulf protectorates, Cyprus and Malta British.

**Asia and the Pacific (historical 1954):** India and Pakistan (West and East) partitioned, Kashmir
divided along the ceasefire line; Goa Portuguese, Pondicherry French until November 1954; Ceylon and
Burma independent; Malaya, Singapore and British Borneo British; Indonesia without West New Guinea
(Dutch); the Philippines independent; Indochina as in §2 with Laos and Cambodia under their kings;
China under `PRC` including Manchuria, Inner Mongolia, Xinjiang and Tibet; Taiwan, the Pescadores,
Kinmen and Matsu under `CHI`; Korea divided at the armistice line; Japan reduced to the home islands
without Okinawa (US-administered).

## 4. Country tables

### 4.1 Bulgaria and its neighbours

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| BUL | vanilla | Kingdom of Bulgaria | Boris III (Tsar) | royalist | partyless_regime | agrarian 29, royalist 12, constitutionalist 11, liberal 10, socdem 9, natcon 8, marxist 7, chrdem 4, natcom 3, technocrat 2, federalist 2, libsoc 1, fascist 1, junta 1 | yes | none | Permanent neutrality (Rila Armistice). Assembly elected 12 October 1952; full setup in `docs/design/parliament.md`. Boris dies 7 January (event) |
| PIR | new | Free Territory of Pirin | Gustaf Ekström (Neutral Administrator; fictional) | liberal | social_liberalism | federalist 25, natcon 25, liberal 20, agrarian 15, marxist 8, socdem 7 | no | none | Tripartite Commission; gendarmerie only; plebiscite due by 14 March 1957 |
| YUG | vanilla | Federal People's Republic of Yugoslavia | Josip Broz Tito | natcom | independent_socialism | natcom 75, marxist 6, natcon 5, liberal 5, agrarian 5, chrdem 4 | no | none | Balkan Pact with Greece and Turkey (scripted). Holds the Western Outlands and Trieste Zone B |
| GRE | vanilla | Kingdom of Greece | Alexandros Papagos (Prime Minister) | natcon | paternal_conservatism | natcon 45, liberal 30, marxist 10, constitutionalist 8, socdem 4, agrarian 3 | yes | NATO | Balkan Pact. Holds the Dodecanese. Papagos dies October 1955 (event: Karamanlis) |
| TUR | vanilla | Republic of Turkey | Adnan Menderes (Prime Minister) | liberal | conservative_liberalism | liberal 55, natcon 35, socdem 4, agrarian 3, fascist 2, marxist 1 | yes | NATO | Balkan Pact. The Republican People's Party (Kemalist statism) is counted under National Conservatism |
| ROM | vanilla | Romanian People's Republic | Gheorghe Gheorghiu-Dej | marxist | stalinism | marxist 70, natcom 10, agrarian 8, liberal 5, constitutionalist 5, fascist 2 | no | Soviet bloc | Holds Southern Dobruja (divergence). Soviet troops present until 1958 |
| ALB | vanilla | People's Republic of Albania | Enver Hoxha | marxist | stalinism | marxist 80, natcon 8, natcom 5, royalist 5, liberal 2 | no | Soviet bloc | Turns to China after 1961 (sub-ideology anti_revisionism by event) |

### 4.2 The great powers

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| SOV | vanilla | Union of Soviet Socialist Republics | Georgy Malenkov (Chairman of the Council of Ministers) | marxist | thaw_leninism | marxist 85, natcom 5, socdem 3, federalist 3, liberal 2, natcon 2 | no | Soviet bloc leader | Collective leadership; Khrushchev (First Secretary) wins by event, 1955–57. Varna Naval District, Porkkala and Port Arthur |
| USA | vanilla | United States of America | Dwight D. Eisenhower | liberal | conservative_liberalism | liberal 92, socdem 3, natcon 3, marxist 1, libsoc 1 | yes | NATO leader | Okinawa owned with a Japanese core until 1972. Project THORN (`docs/lore/factions.md`) |
| ENG | vanilla | United Kingdom | Winston Churchill (Prime Minister) | liberal | conservative_liberalism | liberal 51, socdem 47, marxist 1, fascist 1 | yes | NATO | Churchill retires 5 April 1955 (event: Eden). Malaya and Kenya emergencies as spirits |
| FRA | vanilla | French Republic | Joseph Laniel (President of the Council) | liberal | conservative_liberalism | liberal 28, marxist 25, natcon 17, socdem 15, chrdem 12, fascist 1, libsoc 1, agrarian 1 | yes | NATO | "War in Indochina" spirit; Algeria from 1 November 1954. Gaullists counted under National Conservatism. Saar Protectorate |
| PRC | vanilla | People's Republic of China | Mao Zedong | marxist | stalinism | marxist 90, natcon 5, liberal 3, federalist 2 | no | none | Allied to the USSR by the 1950 treaty, not in the bloc's engine structures. Sub-ideology anti_revisionism after the split (event, 1960–61) |

### 4.3 Western Europe

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| GER | vanilla | Federal Republic of Germany | Konrad Adenauer (Chancellor) | chrdem | conservative_chrdem | chrdem 46, socdem 29, liberal 10, natcon 9, marxist 2, fascist 2, federalist 2 | yes | none | Joins NATO by event 9 May 1955. Needs the cosmetic name "Federal Republic of Germany" |
| ITA | vanilla | Italian Republic | Giuseppe Pella (President of the Council) | chrdem | conservative_chrdem | chrdem 40, marxist 23, socdem 17, constitutionalist 7, fascist 6, liberal 5, federalist 2 | yes | NATO | Pella falls in January 1954 (events: Fanfani, then Scelba). Monarchists counted under Constitutional Monarchism; the MSI under Fascism. Queen Giovanna's family ties (Savoy) |
| AUS | vanilla | Republic of Austria | Julius Raab (Chancellor) | chrdem | conservative_chrdem | socdem 42, chrdem 41, natcon 11, marxist 5, liberal 1 | yes | none | Four-Power Occupation until 15 May 1955; neutrality 26 October 1955 |
| SWI | vanilla | Swiss Confederation | Rodolphe Rubattel (President of the Confederation) | liberal | classical_liberalism | liberal 35, socdem 26, chrdem 23, agrarian 12, marxist 3, natcon 1 | yes | none | Swiss banks hold the Rila Fund (`docs/lore/secrets.md`) |
| BEL | vanilla | Kingdom of Belgium | Jean Van Houtte (Prime Minister) | chrdem | christian_social | chrdem 47, socdem 35, liberal 12, marxist 4, federalist 2 | yes | NATO | April 1954 election (event: Van Acker, Social Democracy). Owns the Belgian Congo |
| HOL | vanilla | Kingdom of the Netherlands | Willem Drees (Prime Minister) | socdem | reformist_socdem | chrdem 51, socdem 29, liberal 9, marxist 6, natcon 3, agrarian 2 | yes | NATO | Owns West New Guinea and Suriname |
| LUX | vanilla | Grand Duchy of Luxembourg | Joseph Bech (Prime Minister) | chrdem | christian_social | chrdem 42, socdem 35, liberal 13, marxist 10 | yes | NATO | Bech took office 29 December 1953 |
| DEN | vanilla | Kingdom of Denmark | Hans Hedtoft (Prime Minister) | socdem | reformist_socdem | socdem 41, liberal 25, agrarian 23, marxist 5, natcon 3, federalist 3 | yes | NATO | Venstre (the farmers' liberals) counted under Agrarianism |
| NOR | vanilla | Kingdom of Norway | Oscar Torp (Prime Minister) | socdem | reformist_socdem | socdem 47, liberal 30, chrdem 10, agrarian 9, marxist 4 | yes | NATO | |
| SWE | vanilla | Kingdom of Sweden | Tage Erlander (Prime Minister) | socdem | reformist_socdem | socdem 46, liberal 38, agrarian 11, marxist 4, chrdem 1 | yes | none | Supplies Pirin's administrator; a model for the neutral paths |
| FIN | vanilla | Republic of Finland | J. K. Paasikivi (President) | liberal | conservative_liberalism | liberal 28, socdem 26, agrarian 24, marxist 22 | yes | none | 1948 treaty with the USSR; Porkkala leased to the USSR until January 1956 |
| ICE | verify | Republic of Iceland | Ólafur Thors (Prime Minister) | liberal | conservative_liberalism | liberal 37, agrarian 22, socdem 16, marxist 16, natcon 9 | yes | NATO | US base at Keflavík |
| IRE | vanilla | Ireland | Éamon de Valera (Taoiseach) | liberal | liberal_republicanism | liberal 46, chrdem 32, socdem 12, agrarian 4, natcon 4, marxist 1, libsoc 1 | yes | none | May 1954 election (event: Costello, Christian Democracy) |
| SPR | verify | Spanish State | Francisco Franco (Caudillo) | natcon | authoritarian_nationalism | natcon 55, fascist 12, constitutionalist 10, socdem 6, chrdem 5, marxist 5, libsoc 4, liberal 3 | no | none | Pact of Madrid with the USA (September 1953): guarantee and US bases. Confirm which vanilla tag is Spain |
| POR | vanilla | Portuguese Republic | António de Oliveira Salazar (President of the Council) | natcon | paternal_conservatism | natcon 65, liberal 10, socdem 8, marxist 7, constitutionalist 5, chrdem 5 | no | NATO | Owns Angola, Mozambique, Guinea, Goa, Macau, Timor |

### 4.4 Eastern Europe

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| DDR | verify | German Democratic Republic | Walter Ulbricht (First Secretary of the SED) | marxist | stalinism | marxist 80, socdem 8, chrdem 5, liberal 5, natcon 2 | no | Soviet bloc | The June 1953 uprising is recent history |
| POL | vanilla | Polish People's Republic | Bolesław Bierut (Chairman of the Central Committee and Prime Minister) | marxist | stalinism | marxist 75, chrdem 10, agrarian 8, natcon 5, socdem 2 | no | Soviet bloc | Bierut dies March 1956 (event); October 1956 (Gomułka) |
| CZE | vanilla | Czechoslovak Republic | Antonín Novotný (First Secretary) | marxist | stalinism | marxist 80, socdem 6, chrdem 5, liberal 5, agrarian 4 | no | Soviet bloc | Prague Spring 1968 (event chain) |
| HUN | vanilla | Hungarian People's Republic | Mátyás Rákosi (First Secretary) | marxist | stalinism | marxist 70, agrarian 12, chrdem 8, socdem 6, natcon 4 | no | Soviet bloc | Imre Nagy is Prime Minister (New Course since July 1953); the 1956 revolution is an event chain |

### 4.5 Middle East and North Africa

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| ISR | verify | State of Israel | Moshe Sharett (acting Prime Minister) | socdem | reformist_socdem | socdem 52, liberal 29, natcon 15, marxist 4 | yes | none | Ben-Gurion resigned on 6–7 December 1953; Sharett becomes Prime Minister in full on 26 January 1954 (event). The religious parties are counted under National Conservatism (not Christian Democracy) |
| EGY | vanilla | Republic of Egypt | Mohamed Naguib (President) | junta | caretaker_junta | junta 45, federalist 15, liberal 15, natcon 15, marxist 5, royalist 5 | no | none | Nasser removes Naguib 14 November 1954 (event; modernising_junta), then Federalism (Pan-Arabism) from 1956. Administers Gaza |
| PER | vanilla | Imperial State of Iran | Mohammad Reza Pahlavi (Shah) | royalist | partyless_regime | royalist 40, liberal 20, natcon 20, marxist 15, junta 5 | yes | none | Fazlollah Zahedi is Prime Minister after the August 1953 coup. Baghdad Pact 1955 |
| IRQ | vanilla | Kingdom of Iraq | Faisal II (King) | constitutionalist | conservative_monarchism | constitutionalist 45, federalist 20, marxist 10, liberal 10, natcon 10, junta 5 | yes | none | A young king who came of age in 1953: a quiet mirror of Simeon. Revolution of 14 July 1958 (event) |
| SYR | verify | Syrian Republic | Adib Shishakli (President) | junta | praetorianism | junta 35, federalist 25, liberal 20, marxist 10, natcon 10 | no | none | Overthrown 25 February 1954 (event: civilian rule restored, Liberal Democracy). United Arab Republic 1958 |
| LEB | verify | Lebanese Republic | Camille Chamoun (President) | liberal | conservative_liberalism | liberal 45, natcon 25, federalist 15, socdem 10, marxist 5 | yes | none | 1958 crisis (event) |
| JOR | verify | Hashemite Kingdom of Jordan | Hussein (King) | royalist | paternal_monarchy | royalist 45, federalist 25, liberal 10, natcon 10, marxist 10 | yes | none | Holds the West Bank. Glubb Pasha commands the Arab Legion until 1956 |
| SAU | vanilla | Kingdom of Saudi Arabia | Saud (King) | royalist | paternal_monarchy | royalist 85, natcon 10, federalist 5 | no | none | |
| YEM | vanilla | Mutawakkilite Kingdom of Yemen | Ahmad bin Yahya (Imam) | royalist | paternal_monarchy | royalist 80, natcon 10, federalist 10 | no | none | |
| OMA | vanilla | Sultanate of Muscat and Oman | Said bin Taimur (Sultan) | royalist | paternal_monarchy | royalist 85, natcon 15 | no | none | |
| AFG | vanilla | Kingdom of Afghanistan | Mohammad Daoud Khan (Prime Minister) | royalist | partyless_regime | royalist 70, natcon 15, liberal 10, marxist 5 | no | none | Zahir Shah reigns; Daoud governs |
| LBA | verify | United Kingdom of Libya | Idris (King) | royalist | paternal_monarchy | royalist 65, federalist 15, natcon 15, liberal 5 | yes | none | British and US bases |

### 4.6 Sub-Saharan Africa

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| ETH | vanilla | Ethiopian Empire | Haile Selassie (Emperor) | royalist | paternal_monarchy | royalist 80, natcon 10, liberal 5, federalist 5 | no | none | Eritrea federated (1952) |
| LIB | vanilla | Republic of Liberia | William Tubman (President) | natcon | paternal_conservatism | natcon 85, liberal 15 | yes | none | One-party dominance (True Whig Party) |
| SAF | vanilla | Union of South Africa | D. F. Malan (Prime Minister) | natcon | authoritarian_nationalism | natcon 55, liberal 40, socdem 4, marxist 1 | yes | none | Written critically: the franchise excludes the majority, so these numbers describe the white electorate only, and the descriptions must say so. Strijdom from 30 November 1954 (event). Administers South West Africa |

### 4.7 South Asia

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| RAJ | verify | Republic of India | Jawaharlal Nehru (Prime Minister) | socdem | democratic_socialism | socdem 55, liberal 15, natcon 10, marxist 8, federalist 7, agrarian 5 | yes | none | Confirm whether vanilla's India is `RAJ` with a cosmetic name or a separate tag. Non-aligned; Bandung 1955 |
| PAK | verify | Dominion of Pakistan | Mohammad Ali Bogra (Prime Minister) | liberal | conservative_liberalism | liberal 40, natcon 25, socdem 15, federalist 15, marxist 5 | yes | none | Governor-General Ghulam Muhammad holds real power. East Bengal autonomists counted under Federalism. SEATO 1954, Baghdad Pact 1955 |
| SRL | verify | Dominion of Ceylon | John Kotelawala (Prime Minister) | liberal | conservative_liberalism | liberal 50, socdem 20, marxist 20, federalist 10 | yes | none | Vanilla tag SRL ("Sri Lanka") per the public tag lists in tools/data/vanilla_tags.txt |
| BRM | verify | Union of Burma | U Nu (Prime Minister) | socdem | democratic_socialism | socdem 60, marxist 20, federalist 15, natcon 5 | yes | none | Communist and ethnic insurgencies as spirits |
| NEP | vanilla | Kingdom of Nepal | Tribhuvan (King) | constitutionalist | conservative_monarchism | constitutionalist 40, socdem 30, royalist 20, marxist 10 | no | none | Matrika Prasad Koirala is Prime Minister |
| BHU | vanilla | Kingdom of Bhutan | Jigme Dorji Wangchuck (King) | royalist | paternal_monarchy | royalist 95, constitutionalist 5 | no | none | |

### 4.8 East and South-East Asia

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| JAP | vanilla | Japan | Shigeru Yoshida (Prime Minister) | liberal | conservative_liberalism | liberal 60, socdem 30, natcon 5, marxist 3, fascist 1, libsoc 1 | yes | none | US–Japan security treaty. Hatoyama from 10 December 1954 (event) |
| CHI | vanilla | Republic of China | Chiang Kai-shek (President) | natcon | authoritarian_nationalism | natcon 80, liberal 10, federalist 5, socdem 5 | no | none | Taiwan, the Pescadores, Kinmen and Matsu. Cosmetic name for "China (Taiwan)" not used: the 1954 name is the Republic of China |
| KOR | verify | Republic of Korea | Syngman Rhee (President) | natcon | authoritarian_nationalism | natcon 50, liberal 35, socdem 10, marxist 5 | yes | none | Armistice of July 1953 |
| NKR | new | Democratic People's Republic of Korea | Kim Il-sung | marxist | stalinism | marxist 90, natcom 5, agrarian 5 | no | none | New tag unless 1.1 finds a vanilla one |
| MON | vanilla | Mongolian People's Republic | Yumjaagiin Tsedenbal (Chairman of the Council of Ministers) | marxist | stalinism | marxist 90, natcom 5, royalist 5 | no | none | Not in the Warsaw Pact |
| SIA | vanilla | Kingdom of Thailand | Plaek Phibunsongkhram (Prime Minister) | junta | praetorianism | junta 50, royalist 20, liberal 15, natcon 10, marxist 5 | no | none | SEATO 1954. Cosmetic name "Thailand" |
| INS | verify | Republic of Indonesia | Ali Sastroamidjojo (Prime Minister) | liberal | liberal_republicanism | natcon 39, liberal 25, marxist 16, federalist 10, socdem 5, junta 5 | yes | none | Sukarno is President. Masyumi and Nahdlatul Ulama counted under National Conservatism. Bandung host 1955 |
| PHI | vanilla | Republic of the Philippines | Ramon Magsaysay (President) | liberal | conservative_liberalism | liberal 85, marxist 5, socdem 5, natcon 5 | yes | none | Inaugurated 30 December 1953. SEATO 1954 |
| CAM | verify | Kingdom of Cambodia | Norodom Sihanouk (King) | royalist | partyless_regime | royalist 55, liberal 20, marxist 15, natcon 10 | yes | none | Independent since November 1953 |
| LAO | verify | Kingdom of Laos | Sisavang Vong (King) | constitutionalist | conservative_monarchism | constitutionalist 55, marxist 25, liberal 10, natcon 10 | yes | none | Souvanna Phouma is Prime Minister. Pathet Lao in the north |
| VIN | verify | State of Vietnam | Bảo Đại (Chief of State) | royalist | partyless_regime | royalist 30, natcon 30, marxist 25, liberal 10, chrdem 5 | no | none | French Union associate state. Ngô Đình Diệm becomes Prime Minister by event (June 1954); Catholic personalists counted under Christian Democracy |
| DRV | new | Democratic Republic of Vietnam | Hồ Chí Minh (President) | marxist | vanguardism | marxist 80, natcom 15, socdem 5 | no | none | Holds the northern highlands; Geneva partition by event (21 July 1954) |

### 4.9 The Americas

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| CAN | vanilla | Canada | Louis St. Laurent (Prime Minister) | liberal | social_liberalism | liberal 80, socdem 11, natcon 5, federalist 3, marxist 1 | yes | NATO | Independent (no subject relation) |
| MEX | vanilla | United Mexican States | Adolfo Ruiz Cortines (President) | liberal | liberal_republicanism | liberal 70, chrdem 10, socdem 10, marxist 5, natcon 5 | yes | none | PRI dominance |
| GUA | vanilla | Republic of Guatemala | Jacobo Árbenz (President) | socdem | democratic_socialism | socdem 45, natcon 20, liberal 15, marxist 10, junta 10 | yes | none | Overthrown June 1954 (event: Castillo Armas, Military Junta) |
| HON | vanilla | Republic of Honduras | Juan Manuel Gálvez (President) | natcon | paternal_conservatism | natcon 45, liberal 45, junta 10 | yes | none | |
| ELS | vanilla | Republic of El Salvador | Óscar Osorio (President) | junta | modernising_junta | junta 55, liberal 20, natcon 15, marxist 5, socdem 5 | yes | none | |
| NIC | vanilla | Republic of Nicaragua | Anastasio Somoza García (President) | junta | praetorianism | junta 60, natcon 25, liberal 10, marxist 5 | yes | none | |
| COS | vanilla | Republic of Costa Rica | José Figueres Ferrer (President) | socdem | reformist_socdem | socdem 60, liberal 30, marxist 5, natcon 5 | yes | none | No army since 1948 |
| PAN | vanilla | Republic of Panama | José Antonio Remón Cantera (President) | junta | praetorianism | junta 50, liberal 35, natcon 10, socdem 5 | yes | none | Canal Zone under US control |
| CUB | vanilla | Republic of Cuba | Fulgencio Batista (President) | junta | praetorianism | junta 40, liberal 35, marxist 10, socdem 10, natcon 5 | yes | none | Revolution by event chain (1956–59) |
| HAI | vanilla | Republic of Haiti | Paul Magloire (President) | junta | praetorianism | junta 55, liberal 20, natcon 15, marxist 5, socdem 5 | yes | none | |
| DOM | vanilla | Dominican Republic | Rafael Trujillo (Generalissimo) | junta | colonels_regime | junta 85, liberal 10, marxist 5 | no | none | His brother Héctor is the nominal President |
| COL | vanilla | Republic of Colombia | Gustavo Rojas Pinilla (President) | junta | caretaker_junta | junta 40, liberal 30, natcon 25, marxist 5 | no | none | Came to power in the June 1953 coup |
| VEN | vanilla | Republic of Venezuela | Marcos Pérez Jiménez (President) | junta | colonels_regime | junta 50, socdem 25, chrdem 10, marxist 10, liberal 5 | no | none | |
| ECU | vanilla | Republic of Ecuador | José María Velasco Ibarra (President) | natcon | national_populism | natcon 40, liberal 30, chrdem 20, socdem 5, marxist 5 | yes | none | |
| PRU | vanilla | Republic of Peru | Manuel Odría (President) | junta | praetorianism | junta 50, socdem 25, liberal 15, marxist 5, natcon 5 | yes | none | APRA (banned) counted under Social Democracy |
| BOL | vanilla | Republic of Bolivia | Víctor Paz Estenssoro (President) | agrarian | agrarian_populism | agrarian 55, marxist 15, fascist 10, liberal 10, junta 10 | yes | none | The 1952 revolution and the 1953 land reform; the Bolivian Socialist Falange counted under Fascism |
| CHL | vanilla | Republic of Chile | Carlos Ibáñez del Campo (President) | natcon | national_populism | natcon 30, liberal 30, socdem 15, chrdem 10, marxist 10, agrarian 5 | yes | none | |
| ARG | vanilla | Argentine Republic | Juan Perón (President) | natcon | national_populism | natcon 60, liberal 25, socdem 5, chrdem 5, marxist 5 | yes | none | Overthrown September 1955 (event) |
| URG | vanilla | Oriental Republic of Uruguay | Andrés Martínez Trueba (President of the National Council of Government) | liberal | social_liberalism | liberal 55, natcon 30, socdem 8, marxist 4, chrdem 3 | yes | none | Collegiate executive |
| PAR | vanilla | Republic of Paraguay | Federico Chaves (President) | natcon | paternal_conservatism | natcon 60, junta 20, liberal 15, marxist 5 | no | none | Stroessner's coup, 4 May 1954 (event: Military Junta) |
| BRA | vanilla | United States of Brazil | Getúlio Vargas (President) | natcon | national_populism | natcon 35, liberal 35, socdem 20, marxist 5, fascist 5 | yes | none | Vargas dies 24 August 1954 (event: Café Filho, Liberal Democracy) |

### 4.10 Oceania

| Tag | Tag status | Country | Leader | Ruling | Sub-ideology | Popularity | Elections | Bloc | Notes |
|---|---|---|---|---|---|---|---|---|---|
| AST | vanilla | Commonwealth of Australia | Robert Menzies (Prime Minister) | liberal | conservative_liberalism | liberal 47, socdem 42, agrarian 9, marxist 2 | yes | none | The Country Party counted under Agrarianism. ANZUS |
| NZL | vanilla | New Zealand | Sidney Holland (Prime Minister) | liberal | conservative_liberalism | liberal 54, socdem 44, marxist 1, natcon 1 | yes | none | ANZUS |

## 5. Government changes in 1954 the history files must allow for

These are historical changes inside the first year. Each is a news or country event in Phase 3
(the Era I world timeline in `docs/design/eras.md` lists the news events). The history files set the
1 January 1954 situation only.

| Date | Country | Change |
|---|---|---|
| 5 January – 10 February | Italy | Pella resigns 5 January; Fanfani from 19 January (sworn in); Scelba from 10 February (Christian Democracy throughout) |
| 7 January | Bulgaria | Boris III dies (the game's opening) |
| 16 January | France | René Coty becomes President of the Republic (Laniel stays President of the Council) |
| 26 January | Israel | Moshe Sharett, acting since 7 December 1953, becomes Prime Minister in full |
| 15 February – 12 April | Libya | Al-Muntasir resigns; Sakizli Prime Minister from 18 February, Ben Halim from 12 April |
| 25 February | Syria | Shishakli overthrown; civilian rule (Liberal Democracy) |
| 18 March | Poland | Józef Cyrankiewicz Prime Minister; Bierut keeps the party |
| 18 April | Egypt | Nasser Prime Minister; Naguib stays President |
| 19 April | Romania | Gheorghe Apostol First Secretary; Gheorghiu-Dej stays Prime Minister |
| 23 April | Belgium | Achille Van Acker (Social Democracy) after the April election |
| 29 April | Iraq | Arshad al-Umari Prime Minister |
| 4 May | Jordan | Tawfiq Abu al-Huda Prime Minister |
| 4 May | Paraguay | Stroessner's coup (Military Junta) |
| 5 May | Finland | Ralf Törngren Prime Minister (Tuomioja's caretaker government ends) |
| 2 June | Ireland | John A. Costello (Christian Democracy) |
| 7 June | Republic of China | O. K. Yui Premier; Chen Cheng Vice President from 20 May |
| 18 June | France | Pierre Mendès France (Liberal Democracy, social_liberalism) |
| 27 June | Guatemala | Árbenz resigns; Castillo Armas (Military Junta) |
| 7 July | Mongolia | Jamsrangiin Sambuu head of state |
| 20 July | Albania | Mehmet Shehu Prime Minister; Hoxha keeps the party |
| 21 July | Vietnam, Laos, Cambodia | Geneva Accords; partition at the 17th parallel |
| 14 August | Cuba | Batista steps aside to stand for election; Andrés Domingo y Morales del Castillo acting President |
| 16 August | Saudi Arabia | Crown Prince Faisal Prime Minister |
| 24 August | Brazil | Vargas dies; Café Filho (Liberal Democracy) |
| 16 September | Lebanon | Sami Solh Prime Minister |
| 5 October | Italy, Yugoslavia | Trieste London Memorandum |
| 20–25 October | Laos | Katay Don Sasorith Prime Minister |
| 14 November | Egypt | Nasser removes Naguib |
| 16 November | Honduras | Julio Lozano Díaz takes over from Gálvez |
| 30 November | South Africa | J. G. Strijdom |
| 10 December | Japan | Ichirō Hatoyama |

## 6. Open items for 1.1

- Every tag marked `verify` or `new` (SPR, DDR, ICE, ISR, SYR, LEB, JOR, LBA, RAJ, PAK, SRL, BRM, KOR,
  INS, CAM, LAO, VIN, and the new PIR, NKR, DRV) is checked against `common/country_tags`; new tags
  are checked for collisions and registered in `docs/design/map.md` §2.
- Countries that exist in vanilla 1936 but not in 1954 (Manchukuo, Mengkukuo, the Chinese warlord
  states, Tannu Tuva, the Baltic states, Tibet, Sinkiang and others) get no history file and own no
  state; the 1.1 tag list decides exactly which.
- Which vanilla states make up each border change in §3 is decided in 1.5–1.6 from the vanilla state
  files, using vanilla provinces only.
