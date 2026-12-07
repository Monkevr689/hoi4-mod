# Map

The brief's order is binding: **border and state changes first** (Phase 1, using vanilla provinces);
**only then `provinces.bmp`** (Phase 5), always after a backup and always followed by the map
validators. All vanilla province and state IDs referenced here are to be confirmed against the
installed version at the start of Phase 1.

## 1. 1954 world borders (Phase 1)

The world is set to its historical January 1954 shape except where the divergence changes it.

**Divergences from historical 1954:**
- Southern Dobruja is Romanian.
- The Free Territory of Pirin exists (new tag).
- The Varna Naval District is held by the USSR on lease (see §3).
- The Rhodope frontier strip is a Bulgarian demilitarised zone.
- Bulgaria is neutral and in no bloc; there is no Bulgarian People's Republic.

**Historical 1954 features to represent** (tags checked against vanilla; new ones created only where
vanilla lacks them): West and East Germany; Austria (four-power occupation until 1955, as a modifier);
Trieste (Zone A Italian, Zone B Yugoslav, settled by event on 5 October 1954; no separate tag, see
`docs/design/world_1954.md` §2); Israel; India and
Pakistan; the two Koreas; Indochina at war (Viet Minh), with Geneva partition by event in July 1954;
the People's Republic of China and the Republic of China on Taiwan; Indonesia; Libya; colonial Africa
under the colonial powers (independence by event across the campaign); Egypt as a republic; Sudan under
the condominium until 1956; Morocco and Tunisia as protectorates until 1956.

## 2. Tags

| Tag | Country | Status |
|---|---|---|
| `BUL` | Bulgaria | Vanilla |
| `YUG`, `GRE`, `TUR`, `ROM`, `ALB`, `SOV`, `USA`, `ENG`, `FRA`, `ITA` | Neighbours and powers | Vanilla |
| `PIR` (provisional) | Free Territory of Pirin | **New**; collision check in Phase 1 |
| `DDR`, `SPR`, `ICE`, `ISR`, `SYR`, `LEB`, `JOR`, `LBA`, `RAJ`, `PAK`, `SRL` (Ceylon), `BRM`, `KOR`, `INS`, `CAM`, `LAO`, `VIN` | 1954 states believed to exist in vanilla | **Verify** in 1.1 |
| `NKR` (provisional) | Democratic People's Republic of Korea | **New** unless 1.1 finds a vanilla tag |
| `DRV` (provisional) | Democratic Republic of Vietnam | **New** unless 1.1 finds a vanilla tag |

Every new tag gets: country file, colour, history file, ideology-aware names, flags (placeholders),
and a line in this table. Who governs each country on 1 January 1954 is in `docs/design/world_1954.md`;
the validator checks that every `new` tag there is registered here.

## 3. Special territories

| Territory | Owner / controller | Mechanics |
|---|---|---|
| **Varna Naval District** | Owned by `SOV`, Bulgarian core | State modifier "Leased Territory (until 14 March 1972)"; Soviet naval base; returned by event or treaty. (Alternative to test in Phase 1: owner `BUL`, controller `SOV`; chosen by engine behaviour) |
| **Rhodope Demilitarised Zone** | `BUL` | `set_demilitarized_zone`; Commission observers; Armistice Exposure if violated |
| **Free Territory of Pirin** | `PIR` | Commission administration; gendarmerie only; plebiscite chain |
| **Southern Dobruja** | `ROM` | Bulgarian cores; Bulgarian majority (Dobruja Committee events) |
| **Western Outlands** | `YUG` | Bulgarian claims |

## 4. Bulgaria's states

Target: about 38 states for 1954 Bulgaria (plus the Varna district), against a handful in vanilla.
Phase 1 cuts as many as vanilla provinces allow; Phase 5 adds provinces where a state needs more than
one province or where a pass, gorge or city needs its own.

| # | State | Region | Victory point(s) | Features |
|---|---|---|---|---|
| 1 | Sofia | Sofia basin | Sofia (capital, large VP) | Capital, rail hub, Vrana Palace |
| 2 | Sofia Field | Sofia basin | Buhovo | Uranium (Buhovo), airfield |
| 3 | Pernik | West | Pernik | Coal, steel |
| 4 | Samokov | Rila (north) | Samokov | Tsarska Bistritsa |
| 5 | Kyustendil | West | Kyustendil | Border with Yugoslavia, rail to Gyueshevo |
| 6 | Dupnitsa | Rila (west) | Dupnitsa, Rila Monastery (small VP) | Approach to Kresna and Pirin |
| 7 | Tran–Breznik | West | Tran | Border, Western Outlands approach |
| 8 | Botevgrad | Balkan range | Botevgrad | Iskar gorge, Vratsa pass |
| 9 | Ferdinand | North-west | Ferdinand | Petrohan pass (north side) |
| 10 | Vidin | North-west | Vidin | Danube port |
| 11 | Lom | North-west | Lom | Danube port |
| 12 | Vratsa | North-west | Vratsa | Iskar gorge (north) |
| 13 | Pleven | North | Pleven | Supply hub, 1877 battlefield |
| 14 | Lovech–Troyan | Balkan foothills | Lovech | Troyan pass (north) |
| 15 | Svishtov | North | Svishtov | Danube port |
| 16 | Tarnovo | North | Tarnovo | Historic capital |
| 17 | Gabrovo | Balkan range | Gabrovo, Shipka (symbolic VP) | Shipka pass (north) |
| 18 | Ruse | North | Ruse | Main Danube port, rail to Romania |
| 19 | Razgrad | North-east | Razgrad | Turkish minority |
| 20 | Shumen | North-east | Shumen | Rail junction |
| 21 | Targovishte | North-east | Targovishte | — |
| 22 | Provadia | North-east | Provadia | Hinterland of the Varna district |
| — | Varna Naval District | Coast | Varna | Leased to the USSR |
| 23 | Kazanlak | Rose Valley | Kazanlak | The Arsenal, Shipka pass (south) |
| 24 | Karlovo | Rose Valley | Karlovo | Troyan pass (south) |
| 25 | Pirdop–Zlatitsa | Sredna Gora | Zlatitsa | Copper, Sredna Gora passes |
| 26 | Stara Zagora | Thrace | Stara Zagora | Rail hub, lignite (Maritsa basin) |
| 27 | Sliven | Balkan foothills | Sliven | Textiles, Kotel pass |
| 28 | Yambol | Thrace | Yambol | — |
| 29 | Burgas | Coast | Burgas | Main Bulgarian port, refinery site |
| 30 | Strandzha | South-east | Malko Tarnovo | Turkish border hills |
| 31 | Plovdiv | Thrace | Plovdiv (large VP) | Second city, tobacco, supply hub |
| 32 | Pazardzhik | Thrace | Pazardzhik | — |
| 33 | Chepino | Western Rhodopes | Chepino | Zhelezen Dol |
| 34 | Haskovo | Thrace | Haskovo | Tobacco |
| 35 | Svilengrad | South-east | Svilengrad | Tripoint, Edirne rail |
| 36 | Smolyan | Central Rhodopes | Smolyan | Pomak villages, lead-zinc |
| 37 | Kardzhali | Eastern Rhodopes | Kardzhali | Turkish majority, Makaza pass |
| 38 | Rhodope Frontier | Southern Rhodopes | — | Demilitarised zone |

Neighbouring states to cut or refine (Phase 1 where possible, Phase 5 otherwise):
- **Pirin (PIR):** Gorna Dzhumaya; Razlog–Bansko; Nevrokop; Petrich–Sveti Vrach (with Melnik and Kresna).
- **Southern Dobruja (ROM):** Bazargic; Silistra–Tutrakan; Balcic–Kavarna.
- **Western Outlands (YUG):** Tsaribrod; Bosilegrad; Strumica.
- **Vardar Macedonia (YUG):** Skopje; Kumanovo; Kriva Palanka; Štip; Veles; Prilep; Bitola; Ohrid;
  Tetovo; Gevgelija.
- **Eastern Serbia (YUG):** Pirot; Niš; Vranje; Zaječar.
- **Aegean Macedonia (GRE):** Thessaloniki; Serres; Drama; Kavala; Kilkis; Edessa; Florina–Kastoria.
- **Western Thrace (GRE):** Xanthi; Komotini; Alexandroupolis.
- **Eastern Thrace (TUR):** Edirne; Kırklareli; Tekirdağ.
- **Northern Dobruja (ROM):** Constanța; Tulcea.

## 5. Passes, terrain and infrastructure

- **Passes** are narrow mountain provinces with land forts, so that the engine's terrain and fort rules
  carry their meaning: Petrohan, Iskar gorge, Troyan, Shipka, Republic, Kotel, Kresna gorge, Rupel,
  Makaza, the Mesta valley. Adjacency rules are considered only if testing shows provinces alone do not
  express the chokepoint.
- **Railways** (from `lore/geography.md`): Sofia–Plovdiv–Svilengrad–Edirne; Sofia–Tsaribrod–Niš;
  Sofia–Mezdra–Pleven–Ruse; Plovdiv–Stara Zagora–Yambol–Burgas; Sofia–Kazanlak–Tulovo;
  Gorna Dzhumaya–Kulata; Ruse–Shumen–Varna; Pleven–Tarnovo–Shumen.
- **Supply hubs:** Sofia, Plovdiv, Pleven, Stara Zagora, Ruse, Burgas, Shumen, Kyustendil.
- **Ports:** Burgas (naval base), Varna (Soviet), Ruse, Lom, Vidin, Svishtov.
- **Airfields:** Sofia (Vrazhdebna), Plovdiv, Burgas, Gorna Oryahovitsa, Kazanlak (hidden).

## 6. Province work (Phase 5)

**Method**
1. `tools/map_backup.py` copies every map file to be touched into `backups/map/<timestamp>/`.
2. New provinces receive new IDs appended after the last vanilla ID; vanilla IDs are never renumbered
   (so every vanilla reference outside the Balkans stays valid).
3. New colours are generated by tool, guaranteed unique against `definition.csv`.
4. `provinces.bmp` is edited (by tool where shapes can be derived, otherwise by hand in an image editor
   following a written plan), then `definition.csv`, state files, strategic regions, adjacencies,
   railways, supply nodes and victory point localisation are updated.
5. Validators run (§7). Then the owner runs the game; positions of unit stacks and buildings for new
   provinces are generated with the in-game map tools (the owner runs the "nudge" step and sends the
   resulting files back).

**Files touched:** `map/provinces.bmp`, `map/definition.csv`, `map/adjacencies.csv`,
`map/adjacency_rules.txt` (if used), `map/strategicregions/*`, `map/railways.txt`,
`map/supply_nodes.txt`, `map/buildings.txt`, `map/unitstacks.txt`, `map/weatherpositions.txt`,
`map/airports.txt`, `map/rocketsites.txt`, `history/states/*`, victory point localisation. The exact
set is confirmed against the installed version.

## 7. Map validators

| Check | Detail |
|---|---|
| Unique colours | Every colour in `provinces.bmp` appears exactly once in `definition.csv` and vice versa |
| Province shape | Each province is one contiguous region; flags provinces below a minimum pixel size and very elongated shapes |
| States | Every land province in exactly one state; no state references a missing province |
| Strategic regions | Every province in exactly one strategic region |
| Adjacencies | Endpoints exist; through-provinces exist; types valid |
| Railways and supply | Railway paths pass through adjacent provinces; supply nodes on land provinces |
| Coastal and terrain | Coastal flag matches the bitmap (sea neighbours); terrain values valid |
| Victory points | Each VP province belongs to its intended state; each has localisation |
| Backup present | A backup newer than the last change to any map file |
